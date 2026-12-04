#!/usr/bin/env python3
"""Research-only stratified summaries for frozen shadow evaluations."""
import csv
import json
from collections import defaultdict
from pathlib import Path

DATA = Path("data")
MIN_RELIABLE_N = 20


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def metric(rows, hit_field):
    n = len(rows)
    hits = sum(int(r[hit_field]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[hit_field]))
    stake = n * 600
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(hits * 100 / n, 2) if n else 0,
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(returned * 100 / stake, 2) if n else 0,
    }


def race_band(value):
    n = int(value)
    if n <= 4:
        return "R1-4"
    if n <= 8:
        return "R5-8"
    return "R9-12"


def candidate_band(value):
    n = int(value or 0)
    return "0" if n == 0 else ("1" if n == 1 else "2+")


def build_groups(rows, group_field, value_fn, baseline_field, shadow_field, model_name):
    groups = defaultdict(list)
    for row in rows:
        groups[value_fn(row)].append(row)
    output = []
    for key, subset in sorted(groups.items(), key=lambda item: str(item[0])):
        baseline = metric(subset, baseline_field)
        shadow = metric(subset, shadow_field)
        output.append({
            "model": model_name,
            "dimension": group_field,
            "group": str(key),
            "baseline": baseline,
            "shadow": shadow,
            "roi_delta_percentage_points": round(
                shadow["roi_percent"] - baseline["roi_percent"], 2
            ),
            "sample_reliable": len(subset) >= MIN_RELIABLE_N,
        })
    return output


def main():
    motor_path = DATA / "motor_replacement_live_shadow_evaluation.csv"
    course_path = DATA / "course_st_live_shadow_evaluation.csv"
    if not motor_path.exists() or not course_path.exists():
        raise SystemExit("Required frozen evaluation CSV is missing")

    motor_rows = read_csv(motor_path)
    course_rows = read_csv(course_path)
    motor_rows = [r for r in motor_rows if r.get("baseline_hit") not in ("", None)]
    course_rows = [
        r for r in course_rows
        if r.get("baseline_hit") not in ("", None)
        and r.get("profile_course_st_hit") not in ("", None)
    ]

    breakdown = []
    for dimension, fn in (
        ("venue", lambda r: str(int(r["stadium_number"]))),
        ("race_band", lambda r: race_band(r["race_number"])),
        ("rising_motor_candidates", lambda r: candidate_band(r.get("rising_motor_candidate_count"))),
    ):
        breakdown.extend(build_groups(
            motor_rows, dimension, fn, "baseline_hit", "combined_hit", "motor_replacement"
        ))
    for dimension, fn in (
        ("venue", lambda r: str(int(r["stadium_number"]))),
        ("race_band", lambda r: race_band(r["race_number"])),
    ):
        breakdown.extend(build_groups(
            course_rows, dimension, fn, "baseline_hit", "profile_course_st_hit", "profile_plus_course_st"
        ))

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "same_frozen_race_samples_within_each_group": True,
        "ticket_stake_yen_per_race": 600,
        "minimum_sample_for_reliable_flag": MIN_RELIABLE_N,
        "motor_replacement_evaluated_races": len(motor_rows),
        "profile_plus_course_st_evaluated_races": len(course_rows),
        "breakdowns": breakdown,
        "caveat": "Small groups are descriptive only. ROI is simulated from six tickets at 100 yen each; no live picks are changed.",
    }
    (DATA / "shadow_stratified_evaluation.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    flat = []
    for item in breakdown:
        flat.append({
            "model": item["model"],
            "dimension": item["dimension"],
            "group": item["group"],
            "races": item["baseline"]["races"],
            "baseline_hits": item["baseline"]["hits"],
            "baseline_roi_percent": item["baseline"]["roi_percent"],
            "shadow_hits": item["shadow"]["hits"],
            "shadow_roi_percent": item["shadow"]["roi_percent"],
            "roi_delta_percentage_points": item["roi_delta_percentage_points"],
            "sample_reliable": item["sample_reliable"],
        })
    with (DATA / "shadow_stratified_evaluation.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as f:
        fields = [
            "model", "dimension", "group", "races", "baseline_hits",
            "baseline_roi_percent", "shadow_hits", "shadow_roi_percent",
            "roi_delta_percentage_points", "sample_reliable",
        ]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(flat)

    print(json.dumps({
        "motor_races": len(motor_rows),
        "course_st_races": len(course_rows),
        "breakdown_groups": len(breakdown),
        "reliable_groups": sum(x["sample_reliable"] for x in breakdown),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
