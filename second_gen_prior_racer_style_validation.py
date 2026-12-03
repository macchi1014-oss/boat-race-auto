#!/usr/bin/env python3
"""Research-only chronological test of prior-date racer-style signals.

For each target race, racer tendencies are calculated only from races on
strictly earlier calendar dates. Current-race results are used only for scoring.
No live prediction code is changed.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from itertools import permutations
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PICKS = Path("data/second_gen_hierarchical_st_combo.csv")
CSV_OUT = Path("data/second_gen_prior_racer_style_validation.csv")
JSON_OUT = Path("data/second_gen_prior_racer_style_validation.json")
VARIANTS = (
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
)
WEIGHTS = (0.0, 0.25, 0.5, 1.0, 2.0)


def num(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def read_csv(path):
    if not path.exists():
        raise SystemExit(f"Missing input: {path}")
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def race_key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def rank_points(values, higher=True):
    ordered = sorted(values, key=lambda lane: (
        -(values[lane]) if higher else values[lane], int(lane)
    ))
    return {lane: len(ordered) - i for i, lane in enumerate(ordered)}


def profile_score(prior_rows, racer, target_course):
    own = [r for r in prior_rows if str(r.get("racer_number", "")) == racer]
    if not own:
        return None, 0
    valid = []
    for row in own:
        place = num(row.get("place_number"))
        if place is not None and 1 <= place <= 6:
            valid.append((row, int(place)))
    if not valid:
        return None, 0

    starts = len(valid)
    wins = sum(place == 1 for _, place in valid)
    top2 = sum(place <= 2 for _, place in valid)
    finish_sum = sum(place for _, place in valid)
    sts = [num(row.get("result_start_timing")) for row, _ in valid]
    sts = [x for x in sts if x is not None and 0 < x <= 1]

    # Match historical starts by the course recorded in the strictly pre-deadline
    # snapshot. Entry number is only a fallback when that snapshot course is absent.
    lane_rows = []
    for row, place in valid:
        historical_course = str(row.get("snapshot_course_number", "")).strip()
        if historical_course not in {"1", "2", "3", "4", "5", "6"}:
            historical_course = str(row.get("entry_number", "")).strip()
        if historical_course == target_course:
            lane_rows.append((row, place))
    lane_n = len(lane_rows)
    lane_wins = sum(place == 1 for _, place in lane_rows)

    # Bayesian shrinkage prevents one- or two-start records from dominating.
    overall_win = (wins + 3.0) / (starts + 18.0)
    lane_win = (lane_wins + 2.0) / (lane_n + 12.0)
    top2_rate = (top2 + 6.0) / (starts + 18.0)
    avg_finish = (finish_sum + 18.0 * 3.5) / (starts + 18.0)
    st_mean = (sum(sts) + 20.0 * 0.17) / (len(sts) + 20.0)

    # A six-boat relative rank is more robust than mixing unlike raw units.
    return {
        "overall_win": overall_win,
        "entry_win": lane_win,
        "top2": top2_rate,
        "avg_finish": avg_finish,
        "st_mean": st_mean,
        "starts": starts,
        "course_starts": lane_n,
    }, starts


def make_profile_points(records):
    # Missing history is neutral rather than being treated as poor performance.
    lanes = list(records)
    if not lanes:
        return {}
    metrics = {
        "overall_win": (0.30, True),
        "entry_win": (0.25, True),
        "top2": (0.20, True),
        "avg_finish": (0.15, False),
        "st_mean": (0.10, False),
    }
    scores = {lane: 0.0 for lane in lanes}
    for metric, (weight, higher) in metrics.items():
        observed = {lane: records[lane][metric] for lane in lanes
                    if records[lane] is not None}
        if not observed:
            continue
        points = rank_points(observed, higher=higher)
        neutral = (len(lanes) + 1) / 2
        for lane in lanes:
            scores[lane] += weight * points.get(lane, neutral)
    return scores


def make_tickets(order):
    # Generate six distinct ordered combinations from the profile-ranked top four.
    top4 = order[:4]
    candidates = sorted(
        permutations(top4, 3),
        key=lambda p: (3 * top4.index(p[0]) + 2 * top4.index(p[1]) +
                       top4.index(p[2]), tuple(int(x) for x in p))
    )
    return ["-".join(p) for p in candidates[:6]]


def metrics(rows):
    n = len(rows)
    if not n:
        return {"races": 0}
    hits = sum(r["combo_hit"] for r in rows)
    top1 = sum(r["winner_top1"] for r in rows)
    top4 = sum(r["winner_in_top4"] for r in rows)
    returned = sum(r["payout_yen"] for r in rows if r["combo_hit"])
    stake = n * 600
    return {
        "races": n,
        "top1_percent": round(top1 / n * 100, 2),
        "top4_percent": round(top4 / n * 100, 2),
        "six_ticket_hit_percent": round(hits / n * 100, 2),
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(returned / stake * 100, 2),
        "races_with_prior_history_percent": round(
            sum(r["prior_history_boats"] > 0 for r in rows) / n * 100, 2
        ),
    }


def main():
    history = read_csv(HISTORY)
    picks = read_csv(PICKS)
    history_by_date = defaultdict(list)
    for row in history:
        if row.get("date"):
            history_by_date[row["date"]].append(row)

    grouped = defaultdict(dict)
    for row in picks:
        if row.get("variant") in VARIANTS:
            key = race_key(row)
            if row["variant"] in grouped[key]:
                raise SystemExit(f"Duplicate race/variant source row: {key}, {row['variant']}")
            grouped[key][row["variant"]] = row

    race_records = []
    for key in sorted(grouped):
        models = grouped[key]
        if set(models) != set(VARIANTS):
            continue
        base = models["base_only"]
        participants = history_by_date.get(key[0], [])
        field = [r for r in participants
                 if str(r.get("stadium_number", "")) == key[1]
                 and str(r.get("race_number", "")) == key[2]]
        if len(field) != 6:
            continue
        prior_rows = [r for date, rows in history_by_date.items()
                      if date < key[0] for r in rows]
        records = {}
        racer_ids = set()
        prior_history_boats = 0
        for boat in field:
            lane = str(boat.get("entry_number", "")).strip()
            target_course = str(boat.get("snapshot_course_number", "")).strip()
            if target_course not in {"1", "2", "3", "4", "5", "6"}:
                target_course = lane
            racer = str(boat.get("racer_number", "")).strip()
            if lane not in {"1", "2", "3", "4", "5", "6"} or not racer:
                records = {}
                break
            if lane in records or racer in racer_ids:
                raise SystemExit(f"Duplicate lane or racer in target field: {key}")
            racer_ids.add(racer)
            record, _ = profile_score(prior_rows, racer, target_course)
            records[lane] = record
            prior_history_boats += int(record is not None)
        if set(records) != {"1", "2", "3", "4", "5", "6"} or len(racer_ids) != 6:
            continue

        profile_points = make_profile_points(records)
        base_top4 = split(base.get("top4_candidates"))
        if len(base_top4) != 4:
            continue
        base_points = {lane: 4 - i for i, lane in enumerate(base_top4)}
        actual = base.get("winning_combination", "")
        payout = num(base.get("payout_yen"))
        if not actual or payout is None:
            continue
        winner = actual.split("-")[0]
        for weight in WEIGHTS:
            lanes = sorted(records, key=lambda lane: (
                -(base_points.get(lane, 0) + weight * profile_points.get(lane, 0)),
                int(lane)
            ))
            top4 = lanes[:4]
            tickets = make_tickets(lanes)
            race_records.append({
                "date": key[0], "stadium_number": key[1], "race_number": key[2],
                "weight": weight,
                "winning_combination": actual, "payout_yen": int(payout),
                "winner_top1": int(winner == lanes[0]),
                "winner_in_top4": int(winner in top4),
                "combo_hit": int(actual in set(tickets)),
                "prior_history_boats": prior_history_boats,
                "average_prior_starts": round(
                    statistics.mean([records[x]["starts"] for x in records if records[x]]) , 2
                ) if any(records.values()) else 0,
                "top4_candidates": ";".join(top4),
                "six_tickets": ";".join(tickets),
                "all_six_tickets_unique": int(len(set(tickets)) == 6),
            })

    if not race_records:
        raise SystemExit("No complete chronological race records were generated.")
    by_weight = {}
    for weight in WEIGHTS:
        subset = [r for r in race_records if r["weight"] == weight]
        by_weight[str(weight)] = metrics(subset)

    by_date = {}
    for date in sorted({r["date"] for r in race_records}):
        by_date[date] = {
            str(weight): metrics([r for r in race_records
                                  if r["date"] == date and r["weight"] == weight])
            for weight in WEIGHTS
        }

    # Score baseline only on the exact race keys used by profile-weight tests.
    evaluated_keys = {
        (r["date"], r["stadium_number"], r["race_number"])
        for r in race_records if r["weight"] == WEIGHTS[0]
    }
    baseline_rows = []
    for key in sorted(evaluated_keys):
        row = grouped[key]["base_only"]
        actual = row.get("winning_combination", "")
        payout = num(row.get("payout_yen"))
        main = split(row.get("main_candidates"))
        backup = split(row.get("backup_candidates"))
        if (not actual or payout is None or len(main) != 3 or len(backup) != 3):
            raise SystemExit(f"Baseline comparison sample changed unexpectedly: {key}")
        winning_ticket_multiplicity = (main + backup).count(actual)
        baseline_rows.append({
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "combo_hit": int(winning_ticket_multiplicity > 0),
            "winner_top1": int(actual.split("-")[0] == str(row.get("top1_candidate", ""))),
            "winner_in_top4": int(actual.split("-")[0] in split(row.get("top4_candidates"))),
            # Repeated main/backup combinations represent repeated 100-yen tickets.
            # Count every winning slot's payout, not just one occurrence.
            "payout_yen": int(payout) * winning_ticket_multiplicity,
            "winning_ticket_multiplicity": winning_ticket_multiplicity,
            "prior_history_boats": 0,
        })
    if len(baseline_rows) != len(evaluated_keys):
        raise SystemExit("Baseline/profile comparison sample counts do not match")
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_chronological_prior_date_features": True,
        "prior_course_assignment_from_pre_deadline_snapshot": True,
        "same_day_results_excluded_from_features": True,
        "current_race_results_used_only_for_evaluation": True,
        "paired_races": len(evaluated_keys),
        "baseline_uses_identical_race_keys": True,
        "baseline_has_six_ticket_slots": True,
        "six_distinct_entry_lanes_required": True,
        "weights": list(WEIGHTS),
        "baseline_live_ticket_reference": metrics(baseline_rows),
        "by_profile_weight": by_weight,
        "by_date": by_date,
        "feature_definitions": {
            "overall_win": "Prior-date racer win rate with beta-style shrinkage toward 1/6.",
            "entry_win": "Prior-date win rate from the same pre-deadline snapshot course, with entry number fallback, shrunk toward 1/6.",
            "top2": "Prior-date top-two rate with shrinkage toward 1/3.",
            "avg_finish": "Prior-date average finish with shrinkage toward 3.5.",
            "st_mean": "Prior-date result ST mean with shrinkage toward 0.17.",
            "profile_rank": "Weighted relative rank across the six racers: overall win 0.30, snapshot-course win 0.25, top-two 0.20, average finish 0.15, ST mean 0.10.",
        },
        "caveats": [
            "Every racer feature uses records strictly earlier than the target race date; same-day history is excluded. Historical course matching uses the pre-deadline snapshot course, with entry number only as a fallback.",
            "Historical sample spans only the currently collected dates and may be sparse.",
            "The six-ticket profile model is a controlled research construction, not the production ticket generator.",
            "Baseline repeated main/backup combinations are counted as repeated 100-yen tickets, including repeated payouts, while the six-slot stake remains 600 yen.",
            "ROI is hypothetical at six tickets x 100 yen per race; no actual betting records.",
            "No live prediction logic or main.py is modified.",
        ],
    }
    fields = list(race_records[0])
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(race_records)
    JSON_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
