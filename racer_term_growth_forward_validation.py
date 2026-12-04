#!/usr/bin/env python3
"""Chronological holdout test for official racer ability + snapshot-course growth.

Research only. Every term feature is selected using its conservative effective
date; course is accepted only from a verified pre-race snapshot. No live picks
or ticket rules are changed.
"""
import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path

from racer_term_features import latest_available_development, development_features

TERM_FILE = Path("data/racer_term_development/official_racer_term_changes.csv")
RACE_FILE = Path("data/second_gen_prior_racer_features.csv")
OUT_FILE = Path("data/racer_term_growth_forward_validation.json")
CSV_FILE = Path("data/racer_term_growth_forward_validation.csv")
BOOTSTRAP_REPS = 10000
SEED = 20261205


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def number(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def ranks(values):
    ordered = sorted(values.items(), key=lambda item: (-item[1], item[0]))
    result = {}
    i = 0
    while i < len(ordered):
        j = i + 1
        while j < len(ordered) and ordered[j][1] == ordered[i][1]:
            j += 1
        rank = (i + 1 + j) / 2.0
        for racer, _ in ordered[i:j]:
            result[racer] = rank
        i = j
    return result


def expected_top_k(values, target, k):
    """Expected inclusion in top-k under uniform ordering of tied scores."""
    target_score = values[target]
    scores = list(values.values())
    better = sum(score > target_score for score in scores)
    tied = sum(score == target_score for score in scores)
    slots = max(0, min(tied, k - better))
    return slots / tied if tied else 0.0


def top_group_mean_finish(values, finishes):
    """Mean actual finish among all boats tied at the highest score."""
    best = max(values.values())
    group = [r for r, score in values.items() if score == best]
    return sum(finishes[r] for r in group) / len(group)


def summarize(records):
    n = len(records)
    if not n:
        return {"races": 0, "winner_top1_percent": None,
                "winner_top2_percent": None, "winner_top3_percent": None,
                "mean_top_ranked_finish": None}
    return {
        "races": n,
        "winner_top1_percent": round(100 * sum(x["top1"] for x in records) / n, 2),
        "winner_top2_percent": round(100 * sum(x["top2"] for x in records) / n, 2),
        "winner_top3_percent": round(100 * sum(x["top3"] for x in records) / n, 2),
        "mean_top_ranked_finish": round(
            sum(x["top_finish"] for x in records) / n, 3
        ),
    }


def bootstrap_ci(deltas, seed):
    if not deltas:
        return None
    rng = random.Random(seed)
    n = len(deltas)
    means = []
    for _ in range(BOOTSTRAP_REPS):
        means.append(sum(deltas[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    return [
        round(100 * means[int(0.025 * BOOTSTRAP_REPS)], 2),
        round(100 * means[min(BOOTSTRAP_REPS - 1, int(0.975 * BOOTSTRAP_REPS))], 2),
    ]


def main():
    terms_by_racer = defaultdict(list)
    for row in read_csv(TERM_FILE):
        racer = str(row.get("racer_number", "")).strip()
        if racer:
            terms_by_racer[racer].append(row)

    races = defaultdict(list)
    for row in read_csv(RACE_FILE):
        key = (row.get("date", ""), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        if all(key):
            races[key].append(row)

    records = []
    source_boats = 0
    eligible_boats = 0
    excluded_races = 0

    for key, boats in sorted(races.items()):
        if len(boats) != 6:
            continue
        source_boats += 6
        feature_values = {}
        finishes = {}
        for boat in boats:
            racer = str(boat.get("racer_number", "")).strip()
            source = str(boat.get("feature_course_source", "")).lower()
            course = str(boat.get("feature_course", "")).strip()
            finish = number(boat.get("actual_finish"))
            if not racer or finish is None or "snapshot" not in source:
                continue
            if course not in {"1", "2", "3", "4", "5", "6"}:
                continue
            selected = latest_available_development(
                terms_by_racer.get(racer, []), racer, key[0]
            )
            features = development_features(selected)
            ability = features.get("term_ability_change")
            course_growth = features.get(f"course{course}_top2_change")
            if ability is None or course_growth is None:
                continue
            feature_values[racer] = (ability, course_growth)
            finishes[racer] = finish

        if len(feature_values) < 4:
            excluded_races += 1
            continue

        ability_rank = ranks({r: v[0] for r, v in feature_values.items()})
        course_rank = ranks({r: v[1] for r, v in feature_values.items()})
        composite_rank = {
            r: ability_rank[r] + course_rank[r] for r in feature_values
        }
        ability_scores = {r: feature_values[r][0] for r in feature_values}
        composite_scores = {r: -rank for r, rank in composite_rank.items()}
        weight_scores = {}
        for weight in (0, 0.25, 0.5, 0.75, 1, 1.5, 2):
            weight_scores[weight] = {
                r: -(ability_rank[r] + weight * course_rank[r])
                for r in feature_values
            }
        winners = [r for r, place in finishes.items() if place == 1]
        if len(winners) != 1:
            continue
        winner = winners[0]
        record = {
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "eligible_boats": len(feature_values),
            "ability_top1": expected_top_k(ability_scores, winner, 1),
            "ability_top2": expected_top_k(ability_scores, winner, 2),
            "ability_top3": expected_top_k(ability_scores, winner, 3),
            "ability_top_finish": top_group_mean_finish(ability_scores, finishes),
            "composite_top1": expected_top_k(composite_scores, winner, 1),
            "composite_top2": expected_top_k(composite_scores, winner, 2),
            "composite_top3": expected_top_k(composite_scores, winner, 3),
            "composite_top_finish": top_group_mean_finish(composite_scores, finishes),
        }
        for weight, scores in weight_scores.items():
            key_name = str(weight).replace(".", "_")
            record[f"w{key_name}_top1"] = expected_top_k(scores, winner, 1)
            record[f"w{key_name}_top2"] = expected_top_k(scores, winner, 2)
            record[f"w{key_name}_top3"] = expected_top_k(scores, winner, 3)
            record[f"w{key_name}_top_finish"] = top_group_mean_finish(scores, finishes)
        records.append(record)
        eligible_boats += len(feature_values)

    dates = sorted({r["date"] for r in records})
    if len(dates) < 4:
        raise SystemExit(f"Not enough distinct eligible dates for chronological holdout: {len(dates)}")
    split_index = max(1, min(len(dates) - 1, int(len(dates) * 0.70)))
    train_dates = set(dates[:split_index])
    test_dates = set(dates[split_index:])
    train = [r for r in records if r["date"] in train_dates]
    test = [r for r in records if r["date"] in test_dates]

    def paired_report(sample):
        ability = [{
            "top1": r["ability_top1"], "top2": r["ability_top2"],
            "top3": r["ability_top3"], "top_finish": r["ability_top_finish"]
        } for r in sample]
        composite = [{
            "top1": r["composite_top1"], "top2": r["composite_top2"],
            "top3": r["composite_top3"], "top_finish": r["composite_top_finish"]
        } for r in sample]
        deltas = {
            metric: [c[metric] - a[metric] for a, c in zip(ability, composite)]
            for metric in ("top1", "top2", "top3")
        }
        return {
            "paired_races": len(sample),
            "ability_only": summarize(ability),
            "ability_plus_course_top2": summarize(composite),
            "composite_minus_ability_percentage_points": {
                metric: round(100 * sum(values) / len(values), 2) if values else None
                for metric, values in deltas.items()
            },
            "bootstrap_95pct_ci_percentage_points": {
                metric: bootstrap_ci(values, SEED + i)
                for i, (metric, values) in enumerate(deltas.items())
            },
        }

    daily_test = []
    for day in sorted(test_dates):
        day_rows = [r for r in test if r["date"] == day]
        report = paired_report(day_rows)
        daily_test.append({"date": day, **report})
    equal_day_delta = {}
    for metric in ("top1", "top2", "top3"):
        day_deltas = [
            day["composite_minus_ability_percentage_points"][metric]
            for day in daily_test
        ]
        equal_day_delta[metric] = (
            round(sum(day_deltas) / len(day_deltas), 2) if day_deltas else None
        )

    weight_grid = (0, 0.25, 0.5, 0.75, 1, 1.5, 2)

    def weight_report(sample):
        report = {}
        for weight in weight_grid:
            key_name = str(weight).replace(".", "_")
            vals = [{
                "top1": r[f"w{key_name}_top1"],
                "top2": r[f"w{key_name}_top2"],
                "top3": r[f"w{key_name}_top3"],
                "top_finish": r[f"w{key_name}_top_finish"],
            } for r in sample]
            report[str(weight)] = summarize(vals)
        return report

    train_weight_results = weight_report(train)
    selected_weight = max(
        weight_grid,
        key=lambda w: (
            train_weight_results[str(w)]["winner_top1_percent"],
            train_weight_results[str(w)]["winner_top2_percent"],
            -train_weight_results[str(w)]["mean_top_ranked_finish"],
            -w,
        ),
    )
    selected_test = weight_report(test)[str(selected_weight)]
    selected_key = str(selected_weight).replace(".", "_")
    selected_deltas = {
        metric: [
            r[f"w{selected_key}_{metric}"] - r[f"ability_{metric}"]
            for r in test
        ]
        for metric in ("top1", "top2", "top3")
    }
    selected_test_comparison = {
        "percentage_point_delta": {
            metric: round(100 * sum(values) / len(values), 2) if values else None
            for metric, values in selected_deltas.items()
        },
        "bootstrap_95pct_ci_percentage_points": {
            metric: bootstrap_ci(values, SEED + 20 + i)
            for i, (metric, values) in enumerate(selected_deltas.items())
        },
    }

    output = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_date_holdout": True,
        "term_features_use_effective_date_cutoff": True,
        "course_features_require_verified_pre_race_snapshot": True,
        "baseline_and_composite_use_identical_boats_and_races": True,
        "feature_construction": (
            "Within each race, rank term ability change and the current-course "
            "top-2 rate change separately; lower summed rank is better."
        ),
        "source_six_boat_races": sum(len(v) == 6 for v in races.values()),
        "source_boat_rows": source_boats,
        "eligible_boat_rows": eligible_boats,
        "excluded_races_for_insufficient_verified_features": excluded_races,
        "eligible_races": len(records),
        "eligible_date_range": [dates[0], dates[-1]],
        "train_dates": sorted(train_dates),
        "test_dates": sorted(test_dates),
        "train": paired_report(train),
        "test": paired_report(test),
        "predeclared_course_weight_grid": list(weight_grid),
        "train_weight_ablation": train_weight_results,
        "selected_course_weight_from_train_only": selected_weight,
        "selected_weight_test_result": selected_test,
        "selected_weight_test_comparison_vs_ability_only": selected_test_comparison,
        "test_daily_results": daily_test,
        "test_equal_date_weighted_delta_percentage_points": equal_day_delta,
        "caveats": [
            "Ranking diagnostic only; it is not betting ROI or proof of causality.",
            "A short holdout can be noisy; keep this research-only until more dates accumulate.",
            "The target race finish is used only as an evaluation label, never as a feature.",
            "No production prediction or ticket logic is modified."
        ]
    }
    OUT_FILE.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = list(records[0].keys()) if records else []
    with CSV_FILE.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
