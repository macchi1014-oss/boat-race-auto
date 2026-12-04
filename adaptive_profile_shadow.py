#!/usr/bin/env python3
"""Research-only adaptive racer-profile shadow model.

Replays stored races using only racer-history rows from earlier calendar dates.
It compares the production six tickets with a profile-adjusted six-ticket set.
No production predictions, settlement records, or live logic are modified.
"""
import csv
import json
import statistics
from collections import defaultdict
from itertools import permutations
from pathlib import Path

DATA = Path("data")
HISTORY = DATA / "racer_history.csv"
PREDICTIONS = DATA / "predictions.csv"
RESULTS = DATA / "race_results.csv"
OUT_CSV = DATA / "adaptive_profile_shadow_backtest.csv"
OUT_JSON = DATA / "adaptive_profile_shadow_backtest.json"
PROFILE_WEIGHTS = {"w025": 0.25, "w050": 0.5, "w075": 0.75, "w100": 1.0}
SHRINK_K = 2.0


def read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def num(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        x = float(value)
        return x if x == x and abs(x) != float("inf") else None
    except (TypeError, ValueError):
        return None


def key(date, venue, race):
    return (str(date), str(venue), str(race))


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def parse_races(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    stadiums = data.get("programs", {}).get("stadiums", {}) or {}
    out = []
    for venue, stadium in stadiums.items():
        for race_no, race in (stadium.get("races") or {}).items():
            out.append((str(race.get("date", path.stem)), str(venue), str(race_no), race))
    return out


def average_rank_points(values, higher):
    observed = [(lane, value) for lane, value in values.items() if value is not None]
    if not observed:
        return {}
    ordered = sorted(observed, key=lambda x: x[1], reverse=higher)
    points = {}
    i = 0
    while i < len(ordered):
        j = i + 1
        while j < len(ordered) and ordered[j][1] == ordered[i][1]:
            j += 1
        # Average of the occupied rank points, avoiding lane-number tie bias.
        average = sum(len(ordered) - rank for rank in range(i, j)) / (j - i)
        for lane, _ in ordered[i:j]:
            points[lane] = average
        i = j
    return points


def profile_for(prior_rows, racer, target_course):
    own = [r for r in prior_rows if str(r.get("racer_number", "")).strip() == racer]
    valid = []
    for row in own:
        place = num(row.get("place_number"))
        if place is not None and 1 <= place <= 6:
            valid.append((row, int(place)))
    if not valid:
        return None
    starts = len(valid)
    wins = sum(place == 1 for _, place in valid)
    top2 = sum(place <= 2 for _, place in valid)
    finish_sum = sum(place for _, place in valid)
    sts = [num(row.get("result_start_timing")) for row, _ in valid]
    sts = [x for x in sts if x is not None and 0 < x <= 1]
    course_rows = []
    for row, place in valid:
        # Use the course actually raced in historical results first.
        # Snapshot course is only a fallback for older/incomplete history rows.
        course = str(row.get("course_number", "")).strip()
        if course not in {"1", "2", "3", "4", "5", "6"}:
            course = str(row.get("snapshot_course_number", "")).strip()
        if course not in {"1", "2", "3", "4", "5", "6"}:
            course = str(row.get("entry_number", "")).strip()
        if course == target_course:
            course_rows.append(place)
    return {
        "overall_win": (wins + 3.0) / (starts + 18.0),
        "entry_win": (sum(x == 1 for x in course_rows) + 2.0) / (len(course_rows) + 12.0),
        "top2": (top2 + 6.0) / (starts + 18.0),
        "avg_finish": (finish_sum + 18.0 * 3.5) / (starts + 18.0),
        "st_mean": (sum(sts) + 20.0 * 0.17) / (len(sts) + 20.0),
        "starts": starts,
        "course_starts": len(course_rows),
    }


def profile_points(records):
    metric_config = {
        "overall_win": (0.30, True),
        "entry_win": (0.25, True),
        "top2": (0.20, True),
        "avg_finish": (0.15, False),
        "st_mean": (0.10, False),
    }
    lanes = list(records)
    neutral = (len(lanes) + 1) / 2
    scores = {lane: 0.0 for lane in lanes}
    for field, (weight, higher) in metric_config.items():
        observed = {lane: (record.get(field) if record else None)
                    for lane, record in records.items()}
        points = average_rank_points(observed, higher)
        for lane in lanes:
            scores[lane] += weight * points.get(lane, neutral)
    return scores


def tie_aware_base_scores(prediction):
    """Rebuild production metrics with average ranks for exact ties."""
    try:
        details = json.loads(prediction.get("evaluation_details") or "{}")
    except json.JSONDecodeError:
        details = {}
    scores = {str(lane): 0.0 for lane in range(1, 7)}
    for detail in details.values():
        values = detail.get("values") or {}
        weight = num(detail.get("weight")) or 0.0
        higher = bool(detail.get("higher_is_better", True))
        points = average_rank_points(
            {str(lane): num(value) for lane, value in values.items()},
            higher
        )
        for lane, value in points.items():
            scores[lane] += value * weight
    return scores


def current_base_scores(prediction):
    try:
        details = json.loads(prediction.get("evaluation_details") or "{}")
    except json.JSONDecodeError:
        details = {}
    scores = {str(lane): 0.0 for lane in range(1, 7)}
    for detail in details.values():
        for lane, points in (detail.get("points") or {}).items():
            if lane in scores:
                scores[lane] += num(points) or 0.0
    return scores


def make_six_tickets(scores):
    # Reproduce main.py's exact top-four, weighted permutation, and backup rules.
    top4 = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    if len(top4) != 4:
        return [], []
    combos = []
    for first, second, third in permutations(top4, 3):
        total = scores[first] * 3 + scores[second] * 2 + scores[third]
        combos.append((total, first, second, third))
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    main = combos[:3]
    axis = main[0][1]
    main_set = {"-".join(x[1:]) for x in main}
    backup = [x for x in combos
              if x[1] != axis and "-".join(x[1:]) not in main_set][:3]
    return (["-".join(x[1:]) for x in main],
            ["-".join(x[1:]) for x in backup])

def summarize(rows, prefix):
    n = len(rows)
    if not n:
        return {"races": 0}
    hits = sum(int(r[prefix + "_hit"]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[prefix + "_hit"]))
    stake = n * 600
    return {
        "races": n, "hits": hits, "hit_rate_percent": round(100 * hits / n, 2),
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2),
    }


def main():
    history = read_csv(HISTORY)
    predictions = read_csv(PREDICTIONS)
    results = read_csv(RESULTS)
    if not history or not predictions or not results:
        raise SystemExit("Required history, prediction, or result CSV is missing/empty.")

    history_by_date = defaultdict(list)
    history_by_racer = defaultdict(list)
    for row in history:
        if row.get("date"):
            history_by_date[row["date"]].append(row)
            racer_id = str(row.get("racer_number", "")).strip()
            if racer_id:
                history_by_racer[racer_id].append(row)
    pred_map = {key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
                for r in predictions}
    result_map = {key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
                  for r in results}

    race_map = {}
    for path in sorted(DATA.glob("????????.json")):
        for date, venue, race_no, race in parse_races(path):
            race_map[key(date, venue, race_no)] = race

    output = []
    for race_key, prediction in sorted(pred_map.items()):
        date, venue, race_no = race_key
        actual_result = result_map.get(race_key)
        race = race_map.get(race_key)
        if not actual_result or not race:
            continue
        baseline_main = split(prediction.get("main_candidates"))
        baseline_backup = split(prediction.get("backup_candidates"))
        baseline_tickets = baseline_main + baseline_backup
        if (len(baseline_main) != 3 or len(baseline_backup) != 3
                or len(set(baseline_tickets)) != 6):
            continue

        base_scores = current_base_scores(prediction)
        if not any(base_scores.values()):
            continue
        reconstructed_main, reconstructed_backup = make_six_tickets(base_scores)
        tie_scores = tie_aware_base_scores(prediction)
        tie_main, tie_backup = make_six_tickets(tie_scores)
        # Skip legacy or incomplete rows where stored scoring details cannot
        # exactly reproduce the production six-ticket baseline.
        if reconstructed_main != baseline_main or reconstructed_backup != baseline_backup:
            continue
        racers = race.get("racers") or {}
        preview_racers = (race.get("preview") or {}).get("racers") or {}
        records = {}
        racer_ids = set()
        for lane in map(str, range(1, 7)):
            boat = racers.get(lane) or {}
            preview = preview_racers.get(lane) or {}
            racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
            if not racer_id or racer_id in racer_ids:
                records = {}
                break
            racer_ids.add(racer_id)
            course = str(preview.get("course_number", "")).strip()
            if course not in {"1", "2", "3", "4", "5", "6"}:
                course = lane
            prior_rows = [r for r in history_by_racer.get(racer_id, []) if r.get("date", "") < date]
            records[lane] = profile_for(prior_rows, racer_id, course)
        if set(records) != set(map(str, range(1, 7))):
            continue

        ppoints = profile_points(records)
        history_starts = [record["starts"] if record else 0 for record in records.values()]
        course_starts = [record["course_starts"] if record else 0 for record in records.values()]
        winning = actual_result.get("winning_combination", "")
        payout = num(actual_result.get("payout_yen"))
        if not winning or payout is None:
            continue

        variants = {}
        for tag, weight in PROFILE_WEIGHTS.items():
            adjusted = {}
            for lane, record in records.items():
                reliability = record["starts"] / (record["starts"] + SHRINK_K) if record else 0.0
                adjusted[lane] = base_scores[lane] + weight * ppoints[lane] * reliability
            variant_main, variant_backup = make_six_tickets(adjusted)
            variant_tickets = variant_main + variant_backup
            if len(variant_tickets) != 6 or len(set(variant_tickets)) != 6:
                raise SystemExit(f"Invalid {tag} ticket set: {race_key}")
            variants[tag] = {
                "main": variant_main,
                "backup": variant_backup,
                "hit": int(winning in set(variant_tickets)),
                "axis": variant_main[0].split("-")[0],
            }

        # Compare minimum-history gates using prior starts and course-specific starts.
        baseline_variant = {
            "main": baseline_main, "backup": baseline_backup,
            "hit": int(winning in set(baseline_tickets)),
        }
        gates = {}
        for threshold in (3, 5, 7, 10):
            gates[f"gate{threshold}"] = (
                variants["w075"] if min(history_starts) >= threshold
                else baseline_variant
            )
        for threshold in (1, 2, 3, 5):
            gates[f"course{threshold}"] = (
                variants["w075"] if min(course_starts) >= threshold
                else baseline_variant
            )
        output.append({
            "date": date, "stadium_number": venue, "race_number": race_no,
            "winning_combination": winning, "payout_yen": int(payout),
            "baseline_main": ";".join(baseline_main),
            "baseline_backup": ";".join(baseline_backup),
            "adaptive_main": ";".join(variants["w050"]["main"]),
            "adaptive_backup": ";".join(variants["w050"]["backup"]),
            **{f"{tag}_main": ";".join(v["main"]) for tag, v in gates.items()},
            **{f"{tag}_backup": ";".join(v["backup"]) for tag, v in gates.items()},
            **{f"{tag}_main": ";".join(v["main"]) for tag, v in variants.items()},
            **{f"{tag}_backup": ";".join(v["backup"]) for tag, v in variants.items()},
            "tie_main": ";".join(tie_main),
            "tie_backup": ";".join(tie_backup),
            "baseline_hit": int(winning in set(baseline_tickets)),
            "adaptive_hit": variants["w050"]["hit"],
            **{f"{tag}_hit": v["hit"] for tag, v in gates.items()},
            **{f"{tag}_hit": v["hit"] for tag, v in variants.items()},
            "tie_hit": int(winning in set(tie_main + tie_backup)),
            "baseline_axis": baseline_main[0].split("-")[0],
            "adaptive_axis": variants["w050"]["axis"],
            **{f"{tag}_axis": v["main"][0].split("-")[0] for tag, v in gates.items()},
            **{f"{tag}_axis": v["axis"] for tag, v in variants.items()},
            "prior_history_boats": sum(record is not None for record in records.values()),
            "average_prior_starts": round(statistics.mean(history_starts), 2),
            "minimum_prior_starts": min(history_starts),
            "average_course_starts": round(statistics.mean(course_starts), 2),
            "minimum_course_starts": min(course_starts),
            "six_unique": 1,
        })

    if not output:
        raise SystemExit("No paired historical races were available for shadow evaluation.")
    output.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    dates = sorted({r["date"] for r in output})
    baseline = summarize(output, "baseline")
    adaptive = summarize(output, "adaptive")
    gate_summaries = {tag: summarize(output, tag) for tag in (
        "gate3", "gate5", "gate7", "gate10",
        "course1", "course2", "course3", "course5",
    )}
    history_volume_bands = {}
    for label, predicate in (
        ("0-4", lambda r: r["minimum_prior_starts"] <= 4),
        ("5-9", lambda r: 5 <= r["minimum_prior_starts"] <= 9),
        ("10-19", lambda r: 10 <= r["minimum_prior_starts"] <= 19),
        ("20+", lambda r: r["minimum_prior_starts"] >= 20),
    ):
        subset = [r for r in output if predicate(r)]
        history_volume_bands[label] = {
            "races": len(subset),
            "mean_minimum_prior_starts": round(statistics.mean(
                [r["minimum_prior_starts"] for r in subset]), 2) if subset else None,
            "mean_average_prior_starts": round(statistics.mean(
                [r["average_prior_starts"] for r in subset]), 2) if subset else None,
            "baseline": summarize(subset, "baseline"),
            **{tag: summarize(subset, tag) for tag in PROFILE_WEIGHTS},
        }
    weight_sweep = {
        tag: {"weight": weight, **summarize(output, tag)}
        for tag, weight in PROFILE_WEIGHTS.items()
    }
    # Chronological threshold selection: choose a gate on the first 70% of
    # dates, then evaluate that fixed choice on the final 30%.
    split_index = max(1, min(len(dates) - 1, int(len(dates) * 0.70)))
    train_dates, test_dates = set(dates[:split_index]), set(dates[split_index:])
    train_rows = [r for r in output if r["date"] in train_dates]
    test_rows = [r for r in output if r["date"] in test_dates]
    threshold_candidates = ("gate3", "gate5", "gate7", "gate10")
    train_gate_scores = {
        tag: summarize(train_rows, tag) for tag in threshold_candidates
    }
    selected_gate = max(
        threshold_candidates,
        key=lambda tag: (train_gate_scores[tag]["roi_percent"],
                         -int(tag.removeprefix("gate")))
    )
    paired = {
        "both_hit": sum(r["baseline_hit"] == 1 and r[f"{selected_gate}_hit"] == 1 for r in test_rows),
        "baseline_only_hit": sum(r["baseline_hit"] == 1 and r[f"{selected_gate}_hit"] == 0 for r in test_rows),
        "selected_only_hit": sum(r["baseline_hit"] == 0 and r[f"{selected_gate}_hit"] == 1 for r in test_rows),
        "both_miss": sum(r["baseline_hit"] == 0 and r[f"{selected_gate}_hit"] == 0 for r in test_rows),
        "incremental_return_yen": sum(
            r["payout_yen"] * (r[f"{selected_gate}_hit"] - r["baseline_hit"])
            for r in test_rows
        ),
    }
    test_daily = {}
    for date in sorted(test_dates):
        day_rows = [r for r in test_rows if r["date"] == date]
        test_daily[date] = {
            "baseline": summarize(day_rows, "baseline"),
            "selected": summarize(day_rows, selected_gate),
            "selected_roi_delta_percentage_points": round(
                summarize(day_rows, selected_gate)["roi_percent"]
                - summarize(day_rows, "baseline")["roi_percent"], 2
            ),
        }
    chronological_gate_holdout = {
        "selection_rule": "Highest ROI among history gates on earliest 70% of dates; lower threshold wins ties.",
        "train_date_range": [dates[0], dates[split_index - 1]],
        "test_date_range": [dates[split_index], dates[-1]],
        "train_races": len(train_rows),
        "test_races": len(test_rows),
        "selected_gate": selected_gate,
        "train_baseline": summarize(train_rows, "baseline"),
        "train_selected": train_gate_scores[selected_gate],
        "test_baseline": summarize(test_rows, "baseline"),
        "test_selected": summarize(test_rows, selected_gate),
        "test_all_gates": {
            tag: summarize(test_rows, tag) for tag in threshold_candidates
        },
        "test_daily": test_daily,
        "paired_outcomes": paired,
    }
    by_date = {}
    for date in dates:
        subset = [r for r in output if r["date"] == date]
        by_date[date] = {
            "baseline": summarize(subset, "baseline"),
            "adaptive": summarize(subset, "adaptive"),
            "tie_aware": summarize(subset, "tie"),
            **{tag: summarize(subset, tag) for tag in PROFILE_WEIGHTS},
        }
    # Strict day-by-day walk-forward: choose a weight only from earlier dates.
    wf_rows = []
    wf_by_date = {}
    min_prior_races = 100
    for date in dates:
        prior = [r for r in output if r["date"] < date]
        target = [r for r in output if r["date"] == date]
        if len(prior) < min_prior_races:
            continue
        scored = [
            (summarize(prior, tag)["roi_percent"], tag, weight)
            for tag, weight in PROFILE_WEIGHTS.items()
        ]
        # Deterministic tie-break: lower profile weight wins.
        _, chosen_tag, chosen_weight = max(scored, key=lambda x: (x[0], -x[2]))
        for row in target:
            wf_rows.append({
                **row,
                "wf_hit": row[f"{chosen_tag}_hit"],
            })
        wf_by_date[date] = {
            "selected_tag": chosen_tag,
            "selected_weight": chosen_weight,
            "prior_races": len(prior),
            "prior_selected_roi_percent": round(
                summarize(prior, chosen_tag)["roi_percent"], 2
            ),
            "baseline": summarize(target, "baseline"),
            "selected": summarize(
                [{**r, "wf_hit": r[f"{chosen_tag}_hit"]} for r in target], "wf"
            ),
        }
    walk_forward = {
        "selection_rule": "Highest cumulative prior-date ROI among weights; lower weight wins ties.",
        "minimum_prior_races": min_prior_races,
        "target_dates": len(wf_rows) and len(wf_by_date) or 0,
        "selected_weight_counts": {
            tag: sum(1 for v in wf_by_date.values() if v["selected_tag"] == tag)
            for tag in PROFILE_WEIGHTS
        },
        "baseline": summarize(wf_rows, "baseline") if wf_rows else {"races": 0},
        "selected_weight": summarize(wf_rows, "wf") if wf_rows else {"races": 0},
        "by_date": wf_by_date,
    }

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_calendar_dates_only": True,
        "same_race_sample": True,
        "profile_weight_sweep": weight_sweep,
        "history_gate_comparisons_weight_075": gate_summaries,
        "chronological_history_gate_holdout": chronological_gate_holdout,
        "history_volume_bands_by_minimum_boat_starts": history_volume_bands,
        "walk_forward_weight_selection": walk_forward,
        "fixed_shrink_k": SHRINK_K,
        "profile_coverage_percent": round(100 * sum(r["prior_history_boats"] > 0 for r in output) / len(output), 2),
        "races": len(output),
        "date_range": [dates[0], dates[-1]],
        "baseline": baseline,
        "adaptive_shadow": adaptive,
        "tie_aware_shadow": summarize(output, "tie"),
        "tie_aware_roi_delta_percentage_points": round(
            summarize(output, "tie")["roi_percent"] - baseline["roi_percent"], 2
        ),
        "roi_delta_percentage_points": round(adaptive["roi_percent"] - baseline["roi_percent"], 2),
        "by_date": by_date,
        "caveats": [
            "Historical replay is research-only and does not alter main.py or live picks.",
            "Six tickets x 100 yen are assumed; no actual purchase records.",
            "The fixed adaptive parameters were informed by prior exploratory tests; this replay is not an untouched holdout.",
            "Both strategies can remain unprofitable even when the adaptive variant improves relative ROI.",
        ],
    }
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
