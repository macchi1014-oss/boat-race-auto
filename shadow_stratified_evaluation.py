#!/usr/bin/env python3
"""Research-only paired outcome and payout-concentration analysis."""
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import median

DATA = Path("data")
MIN_RELIABLE_N = 20


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def is_hit(value):
    return str(value).strip().lower() in {"1", "true", "yes"}


def payout(row, hit_field):
    return int(row["payout_yen"]) if is_hit(row[hit_field]) else 0


def metric(rows, hit_field):
    n = len(rows)
    hits = sum(is_hit(r[hit_field]) for r in rows)
    returned = sum(payout(r, hit_field) for r in rows)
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


def paired_outcomes(rows, baseline_field, shadow_field):
    baseline_only = shadow_only = both = neither = 0
    deltas = []
    baseline_returns = []
    shadow_returns = []
    for row in rows:
        base_hit = is_hit(row[baseline_field])
        shadow_hit = is_hit(row[shadow_field])
        baseline_only += base_hit and not shadow_hit
        shadow_only += shadow_hit and not base_hit
        both += base_hit and shadow_hit
        neither += not base_hit and not shadow_hit
        base_return = payout(row, baseline_field)
        shadow_return = payout(row, shadow_field)
        baseline_returns.append(base_return)
        shadow_returns.append(shadow_return)
        deltas.append(shadow_return - base_return)

    positive = [d for d in deltas if d > 0]
    negative = [d for d in deltas if d < 0]
    total_positive = sum(positive)
    total_negative = sum(negative)
    net_delta = sum(deltas)
    max_positive = max(positive, default=0)
    max_negative = min(negative, default=0)
    return {
        "baseline_only_hits": int(baseline_only),
        "shadow_only_hits": int(shadow_only),
        "both_hit": int(both),
        "neither_hit": int(neither),
        "changed_hit_outcome_races": int(baseline_only + shadow_only),
        "baseline_return_yen": sum(baseline_returns),
        "shadow_return_yen": sum(shadow_returns),
        "net_return_delta_yen": net_delta,
        "positive_delta_races": len(positive),
        "negative_delta_races": len(negative),
        "unchanged_return_races": len(deltas) - len(positive) - len(negative),
        "median_per_race_return_delta_yen": median(deltas) if deltas else 0,
        "largest_positive_race_delta_yen": max_positive,
        "largest_negative_race_delta_yen": max_negative,
        "largest_positive_share_of_positive_delta_percent": round(
            max_positive * 100 / total_positive, 2
        ) if total_positive > 0 else 0,
        "largest_negative_share_of_negative_delta_percent": round(
            abs(max_negative) * 100 / abs(total_negative), 2
        ) if total_negative < 0 else 0,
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
            "paired_outcomes": paired_outcomes(subset, baseline_field, shadow_field),
            "sample_reliable": len(subset) >= MIN_RELIABLE_N,
        })
    return output


def main():
    # Each model is evaluated against the same frozen race rows. Optional datasets
    # are skipped when they have not yet accumulated evaluation data.
    datasets = [
        ("motor_replacement", "motor_replacement_live_shadow_evaluation.csv", "baseline_hit", "combined_hit"),
        ("term_growth", "term_growth_live_shadow_evaluation.csv", "baseline_hit", "combined_hit"),
        ("profile_plus_course_st", "course_st_live_shadow_evaluation.csv", "baseline_hit", "profile_course_st_hit"),
        ("adaptive_profile", "adaptive_profile_live_shadow_evaluation.csv", "baseline_hit", "adaptive_hit"),
        ("racer_trend", "racer_trend_live_shadow_evaluation.csv", "baseline_hit", "trend_hit"),
        ("motor_rising", "motor_rising_live_shadow_evaluation.csv", "baseline_hit", "combined_hit"),
        ("adaptive_motor_candidate", "adaptive_motor_candidate_shadow_evaluation.csv", "baseline_hit", "combined_hit"),
    ]

    breakdown = []
    model_counts = {}
    for model_name, filename, baseline_field, shadow_field in datasets:
        path = DATA / filename
        if not path.exists():
            model_counts[model_name] = 0
            continue
        rows = [
            row for row in read_csv(path)
            if row.get(baseline_field) not in ("", None)
            and row.get(shadow_field) not in ("", None)
            and row.get("payout_yen") not in ("", None)
        ]
        model_counts[model_name] = len(rows)
        if not rows:
            continue

        dimensions = [
            ("venue", lambda r: str(int(r["stadium_number"]))),
            ("race_band", lambda r: race_band(r["race_number"])),
        ]
        if model_name in ("motor_replacement", "motor_rising", "adaptive_motor_candidate"):
            dimensions.append((
                "rising_motor_candidates",
                lambda r: candidate_band(r.get("rising_motor_candidate_count")),
            ))
        if model_name == "adaptive_profile":
            dimensions.append((
                "prior_history_band",
                lambda r: (
                    "0-1" if float(r.get("prior_history_boats") or 0) <= 1
                    else ("2-3" if float(r.get("prior_history_boats") or 0) <= 3 else "4+")
                ),
            ))
        if model_name == "racer_trend":
            dimensions.append((
                "trend_balance",
                lambda r: (
                    "improving" if int(r.get("improving_boats") or 0) > int(r.get("declining_boats") or 0)
                    else ("declining" if int(r.get("declining_boats") or 0) > int(r.get("improving_boats") or 0) else "balanced")
                ),
            ))

        for dimension, fn in dimensions:
            breakdown.extend(build_groups(
                rows, dimension, fn, baseline_field, shadow_field, model_name
            ))

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "same_frozen_race_samples_within_each_group": True,
        "ticket_stake_yen_per_race": 600,
        "minimum_sample_for_reliable_flag": MIN_RELIABLE_N,
        "evaluated_races_by_model": model_counts,
        "motor_replacement_evaluated_races": model_counts.get("motor_replacement", 0),
        "profile_plus_course_st_evaluated_races": model_counts.get("profile_plus_course_st", 0),
        "breakdowns": breakdown,
        "caveat": "Small groups are descriptive only. ROI is simulated from six tickets at 100 yen each; paired return differences can be dominated by a single high payout.",
    }
    (DATA / "shadow_stratified_evaluation.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    flat = []
    for item in breakdown:
        pair = item["paired_outcomes"]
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
            "baseline_only_hits": pair["baseline_only_hits"],
            "shadow_only_hits": pair["shadow_only_hits"],
            "both_hit": pair["both_hit"],
            "neither_hit": pair["neither_hit"],
            "net_return_delta_yen": pair["net_return_delta_yen"],
            "positive_delta_races": pair["positive_delta_races"],
            "negative_delta_races": pair["negative_delta_races"],
            "median_per_race_return_delta_yen": pair["median_per_race_return_delta_yen"],
            "largest_positive_race_delta_yen": pair["largest_positive_race_delta_yen"],
            "largest_positive_share_of_positive_delta_percent": pair["largest_positive_share_of_positive_delta_percent"],
            "sample_reliable": item["sample_reliable"],
        })
    with (DATA / "shadow_stratified_evaluation.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as f:
        fields = list(flat[0]) if flat else [
            "model", "dimension", "group", "races", "baseline_hits", "baseline_roi_percent",
            "shadow_hits", "shadow_roi_percent", "roi_delta_percentage_points",
            "baseline_only_hits", "shadow_only_hits", "both_hit", "neither_hit",
            "net_return_delta_yen", "positive_delta_races", "negative_delta_races",
            "median_per_race_return_delta_yen", "largest_positive_race_delta_yen",
            "largest_positive_share_of_positive_delta_percent", "sample_reliable",
        ]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(flat)

    print(json.dumps({
        "evaluated_races_by_model": model_counts,
        "breakdown_groups": len(breakdown),
        "reliable_groups": sum(x["sample_reliable"] for x in breakdown),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
