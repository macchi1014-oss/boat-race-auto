#!/usr/bin/env python3
"""Forward-only validation of racer course-direction profiles.

The target course is taken only from a timestamp-validated pre-deadline
snapshot (snapshot_course_number). Historical outcomes are used only when
their race date is strictly earlier than the target race date.
Research only; never changes live predictions.
"""
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/racer_history.csv")
OUTPUT = Path("data/second_gen_course_direction_forward_validation.csv")
SUMMARY = Path("data/second_gen_course_direction_forward_validation.json")
START_DATE = "2026-12-02"
MIN_DIRECTION_STARTS = 5
SHRINKAGE_PRIOR = 5
FIELDS = [
    "date", "stadium_number", "race_number", "racer_number", "name",
    "entry_course", "pre_race_course", "change_direction",
    "prior_direction_starts", "prior_racer_starts",
    "baseline_score", "direction_score", "baseline_rank", "direction_rank",
    "finish", "baseline_top1_hit", "direction_top1_hit",
    "baseline_top3_hit", "direction_top3_hit",
]

def read_rows():
    if not SOURCE.exists():
        return []
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

def direction(entry, course):
    if course == entry:
        return "unchanged"
    return "inner_shift" if course < entry else "outer_shift"

def main():
    history = read_rows()
    valid = []
    for row in history:
        date = row.get("date", "")
        entry = number(row.get("entry_number"))
        pre_course = number(row.get("snapshot_course_number"))
        finish = number(row.get("place_number"))
        if not date or entry is None or pre_course is None or finish is None:
            continue
        if not (1 <= entry <= 6 and 1 <= pre_course <= 6 and 1 <= finish <= 6):
            continue
        valid.append({
            **row,
            "_entry": int(entry),
            "_course": int(pre_course),
            "_finish": int(finish),
            "_direction": direction(int(entry), int(pre_course)),
        })

    targets = [r for r in valid if r["date"] >= START_DATE]
    by_racer = defaultdict(list)
    for row in valid:
        by_racer[row["racer_number"]].append(row)

    output = []
    race_groups = defaultdict(list)
    missing_pre_race_course = sum(
        1 for r in history
        if r.get("date", "") >= START_DATE and not r.get("snapshot_course_number", "").strip()
    )
    for target in targets:
        prior = [r for r in by_racer[target["racer_number"]] if r["date"] < target["date"]]
        if not prior:
            continue
        direction_prior = [r for r in prior if r["_direction"] == target["_direction"]]
        racer_mean = statistics.mean(r["_finish"] for r in prior)
        n_dir = len(direction_prior)
        if n_dir >= MIN_DIRECTION_STARTS:
            # Empirical-Bayes style shrinkage toward the racer's overall prior mean.
            direction_score = (
                sum(r["_finish"] for r in direction_prior) + SHRINKAGE_PRIOR * racer_mean
            ) / (n_dir + SHRINKAGE_PRIOR)
        else:
            direction_score = racer_mean
        baseline_score = racer_mean
        key = (target["date"], target["stadium_number"], target["race_number"])
        race_groups[key].append({
            "source": target,
            "baseline_score": baseline_score,
            "direction_score": direction_score,
            "prior_direction_starts": n_dir,
            "prior_racer_starts": len(prior),
        })

    for key, racers in sorted(race_groups.items()):
        if len(racers) != 6:
            continue
        # Lower historical average finish is better. Registration number breaks ties deterministically.
        baseline_order = sorted(racers, key=lambda x: (x["baseline_score"], x["source"]["racer_number"]))
        direction_order = sorted(racers, key=lambda x: (x["direction_score"], x["source"]["racer_number"]))
        baseline_rank = {x["source"]["racer_number"]: i + 1 for i, x in enumerate(baseline_order)}
        direction_rank = {x["source"]["racer_number"]: i + 1 for i, x in enumerate(direction_order)}
        for item in racers:
            row = item["source"]
            racer = row["racer_number"]
            finish = row["_finish"]
            output.append({
                "date": row["date"], "stadium_number": row["stadium_number"],
                "race_number": row["race_number"], "racer_number": racer,
                "name": row.get("name", ""), "entry_course": row["_entry"],
                "pre_race_course": row["_course"], "change_direction": row["_direction"],
                "prior_direction_starts": item["prior_direction_starts"],
                "prior_racer_starts": item["prior_racer_starts"],
                "baseline_score": round(item["baseline_score"], 4),
                "direction_score": round(item["direction_score"], 4),
                "baseline_rank": baseline_rank[racer],
                "direction_rank": direction_rank[racer],
                "finish": finish,
                "baseline_top1_hit": int(baseline_rank[racer] == 1 and finish == 1),
                "direction_top1_hit": int(direction_rank[racer] == 1 and finish == 1),
                "baseline_top3_hit": int(baseline_rank[racer] <= 3 and finish <= 3),
                "direction_top3_hit": int(direction_rank[racer] <= 3 and finish <= 3),
            })

    race_keys = sorted({(r["date"], r["stadium_number"], r["race_number"]) for r in output})
    race_count = len(race_keys)
    def summarize(method):
        rows = [r for r in output]
        rank_key = method + "_rank"
        return {
            "races": race_count,
            "racer_rows": len(rows),
            "winner_rank1_rate_percent": round(
                100 * sum(r[rank_key] == 1 and r["finish"] == 1 for r in rows) / race_count, 2
            ) if race_count else 0,
            "top3_ranked_racer_top3_rate_percent": round(
                100 * sum(r[rank_key] <= 3 and r["finish"] <= 3 for r in rows) / (race_count * 3), 2
            ) if race_count else 0,
            "mean_winner_rank": round(statistics.mean(
                next(r[rank_key] for r in rows if r["finish"] == 1 and
                     (r["date"], r["stadium_number"], r["race_number"]) == k)
                for k in race_keys
            ), 3) if race_count else None,
        }

    OUTPUT.parent.mkdir(exist_ok=True)
    output.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"]), int(r["entry_course"])))
    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(output)

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_date_only": True,
        "same_day_results_excluded_from_features": True,
        "pre_race_course_only": True,
        "validation_start_date": START_DATE,
        "minimum_prior_direction_starts_for_direction_specific_score": MIN_DIRECTION_STARTS,
        "shrinkage_prior_starts": SHRINKAGE_PRIOR,
        "target_races_with_six_racers": race_count,
        "target_racer_rows": len(output),
        "target_rows_missing_pre_race_course": missing_pre_race_course,
        "comparisons": {
            "prior_racer_overall_finish_baseline": summarize("baseline"),
            "prior_racer_course_direction_profile": summarize("direction"),
        },
        "method": "For each racer, compare prior-date overall average finish with a direction-specific prior average finish shrunk toward the racer's overall prior average. Direction is derived only from entry_number versus timestamp-validated snapshot_course_number. Six-racer fields are ranked within each race.",
        "caveat": "前向き検証。対象レース当日以降の結果は特徴量に使わない。予測力の検証用であり、回収率や実購入成績を示さない。十分な標本数が集まるまで本番予想には採用しない。",
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
