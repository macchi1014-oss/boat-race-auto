#!/usr/bin/env python3
"""Research-only forward evaluation of timestamp-validated pre-race context.

Uses only the archived pre-deadline snapshot fields in racer_history.csv.
The six-ticket baseline is not modified. No fitted weights: fixed, predeclared
rank adjustments are compared on later calendar dates. Result and payout fields
are labels only and are never used to rank boats.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PREDICTIONS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_CSV = Path("data/second_gen_prematch_context_forward_validation.csv")
OUT_JSON = Path("data/second_gen_prematch_context_forward_validation.json")
VARIANT = "base_only"
START_DATE = "2026-12-04"
HIGH_PAYOUT_YEN = 10000
LANES = "123456"
VARIANTS = {
    "baseline": {"st": 0.0, "exh": 0.0, "flying": 0.0},
    "st_only": {"st": 0.75, "exh": 0.0, "flying": 0.0},
    "exhibition_only": {"st": 0.0, "exh": 0.75, "flying": 0.0},
    "st_exhibition": {"st": 0.75, "exh": 0.75, "flying": 0.0},
    "st_exhibition_flying_flag": {"st": 0.75, "exh": 0.75, "flying": 1.0},
}


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def number(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def race_key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def rank_values(rows, field, lower_is_better=True):
    available = []
    for row in rows:
        value = number(row.get(field))
        if value is not None:
            available.append((value, str(row["entry_number"])))
    available.sort(key=lambda item: (item[0], item[1]), reverse=not lower_is_better)
    ranks = {}
    for index, (_, lane) in enumerate(available, 1):
        ranks[lane] = index
    return ranks


def baseline_order(prediction):
    ordered = []
    # top4_candidates is the model's explicit ranked candidate list; use it
    # first so ticket repetition cannot distort the baseline rank.
    for lane in (prediction.get("top4_candidates") or "").split(";"):
        lane = lane.strip()
        if lane in LANES and lane not in ordered:
            ordered.append(lane)
    # If the explicit list is incomplete, fill from main-ticket first axes.
    for ticket in (prediction.get("main_candidates") or "").split(";"):
        lane = ticket.split("-")[0].strip()
        if lane in LANES and lane not in ordered:
            ordered.append(lane)
    for lane in LANES:
        if lane not in ordered:
            ordered.append(lane)
    return ordered


def evaluate(rows, high_only=False):
    if high_only:
        rows = [r for r in rows if r["high_payout"]]
    result = {"races": len(rows)}
    for variant in VARIANTS:
        hits_top1 = 0
        hits_top4 = 0
        for row in rows:
            if row["winner"] == row[variant + "_ranked"][0]:
                hits_top1 += 1
            if row["winner"] in row[variant + "_ranked"][:4]:
                hits_top4 += 1
        result[variant] = {
            "top1_hits": hits_top1,
            "top1_rate_percent": round(100 * hits_top1 / len(rows), 2) if rows else None,
            "winner_in_top4": hits_top4,
            "top4_rate_percent": round(100 * hits_top4 / len(rows), 2) if rows else None,
        }
    return result


def main():
    history_rows = read(HISTORY)
    prediction_rows = [r for r in read(PREDICTIONS) if r.get("variant") == VARIANT]
    history = defaultdict(dict)
    for row in history_rows:
        if all(race_key(row)) and row.get("entry_number") in LANES:
            # One row per entry; later duplicate rows overwrite earlier rows.
            history[race_key(row)][str(row["entry_number"])] = row

    output = []
    skipped = defaultdict(int)
    for prediction in prediction_rows:
        key = race_key(prediction)
        if not key[0] or key[0] < START_DATE:
            continue
        if not prediction.get("winning_combination"):
            skipped["missing_result"] += 1
            continue
        racers = history.get(key, {})
        if len(racers) != 6 or any(lane not in racers for lane in LANES):
            skipped["not_six_timestamped_history_rows"] += 1
            continue
        # racer_history.py only admits snapshots captured strictly before
        # closed_at. Require positive minutes-left again as a defensive check.
        if any((number(racers[lane].get("snapshot_minutes_before_deadline")) or 0) <= 0
               for lane in LANES):
            skipped["not_strictly_pre_deadline"] += 1
            continue

        winner = prediction["winning_combination"].split("-")[0].strip()
        if winner not in LANES:
            skipped["invalid_winner"] += 1
            continue
        payout = number(prediction.get("payout_yen")) or 0
        base = baseline_order(prediction)
        base_rank = {lane: index + 1 for index, lane in enumerate(base)}
        st_ranks = rank_values(list(racers.values()), "snapshot_start_timing")
        exh_ranks = rank_values(list(racers.values()), "snapshot_exhibition_time")
        flying = {}
        for lane, racer in racers.items():
            source = str(racer.get("snapshot_start_timing_source") or "").strip().upper()
            flag = str(racer.get("snapshot_flying_flag") or "").strip().lower()
            flying[lane] = source.startswith("F") or flag in ("1", "true", "yes")

        row = {
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "winner": winner, "payout_yen": int(payout),
            "high_payout": payout >= HIGH_PAYOUT_YEN,
            "baseline_top4_hit": winner in base[:4],
            "st_available": len(st_ranks), "exhibition_available": len(exh_ranks),
            "flying_flag_count": sum(flying.values()),
            "course_change_count": sum(
                1 for lane, racer in racers.items()
                if number(racer.get("snapshot_course_number")) is not None
                and number(racer.get("entry_number")) is not None
                and number(racer.get("snapshot_course_number")) != number(racer.get("entry_number"))
            ),
        }
        for name, weights in VARIANTS.items():
            scored = []
            for lane in LANES:
                score = float(base_rank[lane])
                if weights["st"]:
                    score += weights["st"] * (st_ranks.get(lane, 3.5) - 3.5)
                if weights["exh"]:
                    score += weights["exh"] * (exh_ranks.get(lane, 3.5) - 3.5)
                if weights["flying"] and flying[lane]:
                    score += weights["flying"]
                scored.append((score, base_rank[lane], lane))
            row[name + "_ranked"] = [lane for _, _, lane in sorted(scored)]
        output.append(row)

    output.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    fields = [
        "date", "stadium_number", "race_number", "winner", "payout_yen",
        "high_payout", "baseline_top4_hit", "st_available",
        "exhibition_available", "flying_flag_count", "course_change_count",
    ]
    for name in VARIANTS:
        fields.extend([name + "_ranked"])
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in output:
            writer.writerow({field: ";".join(row[field]) if field.endswith("_ranked")
                             else int(row[field]) if isinstance(row[field], bool)
                             else row[field] for field in fields})

    daily = defaultdict(list)
    for row in output:
        daily[row["date"]].append(row)
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_deadline_snapshot_only": True,
        "same_day_or_future_results_not_used_as_features": True,
        "no_weights_fitted_on_evaluation_period": True,
        "fixed_rank_adjustment_weights": VARIANTS,
        "start_date": START_DATE,
        "high_payout_threshold_yen": HIGH_PAYOUT_YEN,
        "evaluated_races": len(output),
        "all_races": evaluate(output),
        "high_payout_races": evaluate(output, high_only=True),
        "coverage": {
            "races_with_all_six_st": sum(r["st_available"] == 6 for r in output),
            "races_with_all_six_exhibition": sum(r["exhibition_available"] == 6 for r in output),
            "races_with_any_flying_flag": sum(r["flying_flag_count"] > 0 for r in output),
            "races_with_any_course_change": sum(r["course_change_count"] > 0 for r in output),
        },
        "skipped": dict(skipped),
        "daily": {date: evaluate(rows) for date, rows in sorted(daily.items())},
        "caveat": "Fixed exploratory rank adjustments only. No betting ROI claim. Missing ST/exhibition values receive a neutral rank. Flying-start flags are separate from numeric ST. Course changes are audited but not scored because the prior course-direction test did not improve ranking.",
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
