#!/usr/bin/env python3
"""Research-only role-specific trifecta ranking using strictly prior-date racer history.

The baseline first-four entrants are kept fixed. Historical racer features are
shrunk toward neutral, then applied separately to 1st, 2nd and 3rd positions.
No live prediction code is imported or modified.
"""
import csv
import itertools
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PICKS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_CSV = Path("data/second_gen_pair_direction_shadow.csv")
OUT_JSON = Path("data/second_gen_pair_direction_shadow_evaluation.json")
BASE_VARIANT = "base_only"
WEIGHTS = (0.25, 0.5, 0.75, 1.0)
POSITION_WEIGHTS = (0.0,)


def number(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def read_csv(path):
    if not path.exists():
        raise SystemExit(f"Missing input: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def historical_course(row):
    course = str(row.get("snapshot_course_number", "")).strip()
    if course not in {"1", "2", "3", "4", "5", "6"}:
        course = str(row.get("entry_number", "")).strip()
    return course


def profile_for(prior_rows, racer_id, target_course):
    own = [r for r in prior_rows
           if str(r.get("racer_number", "")).strip() == racer_id]
    valid = []
    for r in own:
        place = number(r.get("place_number"))
        if place is not None and 1 <= place <= 6:
            valid.append((r, int(place)))
    if not valid:
        return None
    n = len(valid)
    wins = sum(p == 1 for _, p in valid)
    top2 = sum(p <= 2 for _, p in valid)
    top3 = sum(p <= 3 for _, p in valid)
    finish_sum = sum(p for _, p in valid)
    sts = [number(r.get("result_start_timing")) for r, _ in valid]
    sts = [x for x in sts if x is not None and 0 < x <= 1]
    same_course = [(r, p) for r, p in valid
                   if historical_course(r) == target_course]
    cn = len(same_course)
    cw = sum(p == 1 for _, p in same_course)
    c2 = sum(p <= 2 for _, p in same_course)
    c3 = sum(p <= 3 for _, p in same_course)
    # Shrink small samples to conservative population priors.
    return {
        "win": (wins + 3.0) / (n + 18.0),
        "course_win": (cw + 2.0) / (cn + 12.0),
        "top2": (top2 + 6.0) / (n + 18.0),
        "course_top2": (c2 + 4.0) / (cn + 12.0),
        "top3": (top3 + 9.0) / (n + 18.0),
        "course_top3": (c3 + 6.0) / (cn + 12.0),
        "avg_finish": (finish_sum + 18.0 * 3.5) / (n + 18.0),
        "st": (sum(sts) + 20.0 * 0.17) / (len(sts) + 20.0),
        "starts": n,
        "course_starts": cn,
    }


def rank_points(records, metrics):
    lanes = list(records)
    result = {m: {} for m in metrics}
    for metric, higher in metrics.items():
        observed = {lane: records[lane][metric] for lane in lanes
                    if records[lane] is not None}
        ordered = sorted(observed, key=lambda lane: (
            -observed[lane] if higher else observed[lane], int(lane)))
        points = {lane: len(ordered) - i for i, lane in enumerate(ordered)}
        neutral = (len(lanes) + 1) / 2
        result[metric] = {lane: points.get(lane, neutral) for lane in lanes}
    return result


def make_role_tickets(top4, points, w1, w2, w3, base_main, base_backup):
    # Preserve the exact multiset of first-lane + unordered second/third pairs.
    base_tickets = base_main + base_backup
    def signature(items):
        return sorted((t.split("-")[0],
                       tuple(sorted(t.split("-")[1:])))
                      for t in items)
    if len(base_tickets) != 6 or len(set(base_tickets)) != 6:
        raise ValueError("Baseline portfolio must contain six unique tickets")
    groups = {}
    for ticket in base_tickets:
        first, second, third = ticket.split("-")
        key = (first, tuple(sorted((second, third))))
        groups[key] = groups.get(key, 0) + 1

    selected = []
    for (first, pair), count in sorted(groups.items()):
        orientations = [(first, pair[0], pair[1]), (first, pair[1], pair[0])]
        def score(ticket):
            _, second, third = ticket
            return (2.0 * (points["base"].get(second, 0) + w2 * points["second"].get(second, 0))
                    + (points["base"].get(third, 0) + w3 * points["third"].get(third, 0)))
        orientations.sort(key=lambda t: (-score(t), tuple(int(x) for x in t)))
        # If the baseline contains both orientations, retain both; otherwise select the better one.
        baseline_orientations = [t for t in base_tickets
                                 if t.split("-")[0] == first
                                 and tuple(sorted(t.split("-")[1:])) == pair]
        if count >= 2:
            selected.extend(orientations)
        else:
            selected.append(orientations[0])
    result = ["-".join(t) for t in selected]
    if signature(result) != signature(base_tickets):
        raise AssertionError("First-lane/unordered-pair multiset changed")
    if len(result) != 6 or len(set(result)) != 6:
        raise AssertionError("Pair-direction portfolio is not six unique tickets")
    return result

def evaluate(rows):
    n = len(rows)
    if not n:
        return {"races": 0}
    hits = sum(r["hit"] for r in rows)
    payout = sum(r.get("return_yen", 0) for r in rows)
    stake = n * 600
    return {
        "races": n,
        "hit_races": hits,
        "hit_percent": round(100 * hits / n, 2),
        "first_position_coverage_percent": round(
            100 * sum(r["first_covered"] for r in rows) / n, 2),
        "second_position_coverage_percent": round(
            100 * sum(r["second_covered"] for r in rows) / n, 2),
        "third_position_coverage_percent": round(
            100 * sum(r["third_covered"] for r in rows) / n, 2),
        "assumed_stake_yen": stake,
        "assumed_return_yen": payout,
        "assumed_profit_yen": payout - stake,
        "assumed_roi_percent": round(100 * payout / stake, 2),
    }


def main():
    history = read_csv(HISTORY)
    picks = read_csv(PICKS)
    history_by_date = defaultdict(list)
    history_by_race = defaultdict(list)
    for r in history:
        if r.get("date"):
            history_by_date[r["date"]].append(r)
            if all(key(r)):
                history_by_race[key(r)].append(r)

    predictions = {}
    for r in picks:
        if r.get("variant") == BASE_VARIANT:
            k = key(r)
            if k in predictions:
                raise SystemExit(f"Duplicate baseline prediction row: {k}")
            predictions[k] = r

    out = []
    for k in sorted(predictions):
        pred = predictions[k]
        field = history_by_race.get(k, [])
        if len(field) != 6:
            continue
        lanes = [str(r.get("entry_number", "")).strip() for r in field]
        racers = [str(r.get("racer_number", "")).strip() for r in field]
        if set(lanes) != {"1", "2", "3", "4", "5", "6"} or len(set(racers)) != 6:
            continue
        actual = str(pred.get("winning_combination", "")).strip()
        actual_parts = actual.split("-")
        payout = number(pred.get("payout_yen"))
        top4 = split(pred.get("top4_candidates"))
        base_main, base_backup = split(pred.get("main_candidates")), split(pred.get("backup_candidates"))
        if len(actual_parts) != 3 or payout is None or len(top4) != 4:
            continue
        if len(base_main) != 3 or len(base_backup) != 3:
            continue
        # Exclude malformed legacy portfolios rather than letting their
        # duplicate slots invalidate the six-distinct-ticket comparison.
        if len(set(base_main + base_backup)) != 6:
            continue

        # Strictly prior calendar dates only; same-day race outcomes never enter features.
        prior = [r for date, rows in history_by_date.items() if date < k[0] for r in rows]
        records = {}
        for boat in field:
            lane = str(boat["entry_number"]).strip()
            racer = str(boat["racer_number"]).strip()
            course = str(boat.get("snapshot_course_number", "")).strip()
            if course not in {"1", "2", "3", "4", "5", "6"}:
                course = lane
            records[lane] = profile_for(prior, racer, course)

        role_points = rank_points(records, {
            "win": True, "course_win": True,
            "top2": True, "course_top2": True,
            "top3": True, "course_top3": True,
            "avg_finish": False, "st": False,
        })
        # Role scores deliberately use distinct outcome targets.
        profile = {
            "first": {lane: 0.55 * role_points["win"][lane] + 0.45 * role_points["course_win"][lane]
                      for lane in records},
            "second": {lane: 0.45 * role_points["top2"][lane] + 0.35 * role_points["course_top2"][lane]
                       + 0.20 * role_points["avg_finish"][lane] for lane in records},
            "third": {lane: 0.40 * role_points["top3"][lane] + 0.30 * role_points["course_top3"][lane]
                      + 0.20 * role_points["avg_finish"][lane] + 0.10 * role_points["st"][lane]
                      for lane in records},
            "base": {lane: 4 - i for i, lane in enumerate(top4)},
        }
        for w1 in POSITION_WEIGHTS:
            for w2 in WEIGHTS:
                for w3 in WEIGHTS:
                    tickets = make_role_tickets(top4, profile, w1, w2, w3, base_main, base_backup)
                    # make_role_tickets asserts exact pair-multiset preservation
                    # and six distinct tickets; malformed baselines were excluded above.
                    hit = int(actual in tickets)
                    out.append({
                        "date": k[0], "stadium_number": k[1], "race_number": k[2],
                        "w1": w1, "w2": w2, "w3": w3,
                        "actual": actual, "payout_yen": int(payout),
                        "return_yen": int(payout) if hit else 0,
                        "tickets": ";".join(tickets),
                        "hit": hit,
                        "first_covered": int(any(t.split("-")[0] == actual_parts[0] for t in tickets)),
                        "second_covered": int(any(t.split("-")[1] == actual_parts[1] for t in tickets)),
                        "third_covered": int(any(t.split("-")[2] == actual_parts[2] for t in tickets)),
                        "prior_history_boats": sum(x is not None for x in records.values()),
                        "prior_history_starts": sum(x["starts"] for x in records.values() if x),
                    })

    if not out:
        raise SystemExit("No eligible settled races for role-specific shadow validation.")

    combos = sorted({(r["w1"], r["w2"], r["w3"]) for r in out})
    by_combo = {}
    for combo in combos:
        subset = [r for r in out if (r["w1"], r["w2"], r["w3"]) == combo]
        by_combo[f"{combo[0]}|{combo[1]}|{combo[2]}"] = evaluate(subset)

    # Baseline tickets are scored on the exact paired race set, with repeated slots retained.
    paired_keys = sorted({(r["date"], r["stadium_number"], r["race_number"]) for r in out})
    baseline_by_key = {}
    for k in paired_keys:
        pred = predictions[k]
        actual = str(pred["winning_combination"]).strip()
        a = actual.split("-")
        tickets = split(pred["main_candidates"]) + split(pred["backup_candidates"])
        baseline_by_key[k] = {
            "date": k[0],
            "hit": int(actual in tickets),
            "payout_yen": int(number(pred["payout_yen"]) or 0),
            "return_yen": (int(number(pred["payout_yen"]) or 0) * tickets.count(actual)
                           if actual in tickets else 0),
            "first_covered": int(any(t.split("-")[0] == a[0] for t in tickets)),
            "second_covered": int(any(t.split("-")[1] == a[1] for t in tickets)),
            "third_covered": int(any(t.split("-")[2] == a[2] for t in tickets)),
        }

    date_keys = sorted({(r["date"], r["stadium_number"], r["race_number"]) for r in out})
    split_dates = sorted({k[0] for k in date_keys})
    if len(split_dates) < 2:
        raise SystemExit("At least two distinct dates are required for chronological holdout.")
    split_at = max(1, min(len(split_dates) - 1, int(len(split_dates) * 0.70)))
    train_dates, test_dates = set(split_dates[:split_at]), set(split_dates[split_at:])
    train_grid, holdout_grid = {}, {}
    for combo in combos:
        label = f"{combo[0]}|{combo[1]}|{combo[2]}"
        train_grid[label] = evaluate([
            r for r in out if (r["w1"], r["w2"], r["w3"]) == combo
            and r["date"] in train_dates])
        holdout_grid[label] = evaluate([
            r for r in out if (r["w1"], r["w2"], r["w3"]) == combo
            and r["date"] in test_dates])

    # Select weights on earlier dates only; evaluate that frozen choice on later dates.
    selected = max(train_grid, key=lambda label: (
        train_grid[label]["hit_percent"],
        train_grid[label]["assumed_roi_percent"],
        train_grid[label]["second_position_coverage_percent"],
        train_grid[label]["third_position_coverage_percent"]))
    selected_holdout = holdout_grid[selected]
    baseline = evaluate(list(baseline_by_key.values()))
    baseline_holdout = evaluate([v for v in baseline_by_key.values()
                                 if v["date"] in test_dates])
    best = max(by_combo, key=lambda k: (
        by_combo[k]["hit_percent"], by_combo[k]["assumed_roi_percent"],
        by_combo[k]["second_position_coverage_percent"],
        by_combo[k]["third_position_coverage_percent"]))

    # Daily paired comparison for the training-selected configuration.
    selected_parts = tuple(float(x) for x in selected.split("|"))
    selected_rows = [r for r in out
                     if (r["w1"], r["w2"], r["w3"]) == selected_parts]
    daily_comparison = {}
    for date in split_dates:
        model_day = [r for r in selected_rows if r["date"] == date]
        base_day = [v for v in baseline_by_key.values() if v["date"] == date]
        daily_comparison[date] = {
            "role_specific": evaluate(model_day),
            "baseline": evaluate(base_day),
            "payout_10000_or_more": {
                "role_specific": evaluate([r for r in model_day if r["payout_yen"] >= 10000]),
                "baseline": evaluate([r for r in base_day if r["payout_yen"] >= 10000]),
            },
            "payout_under_10000": {
                "role_specific": evaluate([r for r in model_day if r["payout_yen"] < 10000]),
                "baseline": evaluate([r for r in base_day if r["payout_yen"] < 10000]),
            },
        }
    holdout_daily = {date: daily_comparison[date] for date in sorted(test_dates)}

    fields = list(out[0])
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(out)
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_prior_calendar_dates_only": True,
        "same_day_results_excluded_from_features": True,
        "baseline_fixed_top_four_pool": True,
        "baseline_first_lane_allocation_preserved_exactly": True,
        "baseline_unordered_second_third_pair_multiset_preserved_exactly": True,
        "role_specific_features": {
            "first": "Prior win rate and same-course win rate",
            "second": "Prior top-two rate, same-course top-two rate, average finish",
            "third": "Prior top-three rate, same-course top-three rate, average finish, ST",
        },
        "paired_races": len(paired_keys),
        "date_count": len(split_dates),
        "train_dates": sorted(train_dates),
        "holdout_dates": sorted(test_dates),
        "baseline_live_ticket_reference": baseline,
        "all_date_grid": by_combo,
        "training_grid": train_grid,
        "holdout_grid_for_diagnostics": holdout_grid,
        "selected_on_training_only": selected,
        "selected_configuration_holdout": selected_holdout,
        "baseline_holdout_reference": baseline_holdout,
        "daily_paired_comparison": daily_comparison,
        "holdout_daily_paired_comparison": holdout_daily,
        "best_all_date_configuration_descriptive_only": best,
        "selection_rule": "Training hit percent, then hypothetical ROI, then second/third position coverage; frozen weights evaluated on later whole dates.",
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
