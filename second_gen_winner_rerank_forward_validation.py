#!/usr/bin/env python3
"""Research-only, chronological validation of alternate winner-ranking signals."""
import csv
import itertools
import json
import math
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PREDICTIONS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_winner_rerank_forward_validation.json")
OUT_CSV = Path("data/second_gen_winner_rerank_forward_validation.csv")
VARIANT = "base_only"
HIGH_PAYOUT = 10000
MIN_TRAIN_RACES = 50

# Each feature is ranked within the six entrants; lower rank is better.
FEATURES = {
    "national_win_rate": ("national_win_rate", "higher"),
    "local_win_rate": ("local_win_rate", "higher"),
    "motor_top_2_percent": ("motor_top_2_percent", "higher"),
    "boat_top_2_percent": ("boat_top_2_percent", "higher"),
    "average_start_timing": ("average_start_timing", "lower"),
    "pre_race_start_timing": ("snapshot_start_timing", "lower"),
    "exhibition_time": ("snapshot_exhibition_time", "lower"),
    "pre_race_course": ("snapshot_course_number", "lower"),
}


def number(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def race_key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def feature_value(row, name):
    source, _ = FEATURES[name]
    if name == "pre_race_start_timing":
        x = number(row.get("snapshot_start_timing"))
        return x if x is not None else number(row.get("race_preview_start_timing"))
    if name == "exhibition_time":
        x = number(row.get("snapshot_exhibition_time"))
        return x if x is not None else number(row.get("race_preview_exhibition_time"))
    if name == "pre_race_course":
        x = number(row.get("snapshot_course_number"))
        return x if x is not None else number(row.get("race_preview_course_number"))
    return number(row.get(source))


def rank_values(values, direction):
    ordered = sorted(values, reverse=(direction == "higher"))
    ranks = {}
    for value in set(ordered):
        positions = [i + 1 for i, v in enumerate(ordered) if v == value]
        ranks[value] = statistics.mean(positions)
    return [ranks[v] for v in values]


def build_races():
    history_rows = read_csv(HISTORY)
    prediction_rows = read_csv(PREDICTIONS)
    by_race = defaultdict(list)
    for row in history_rows:
        if all(race_key(row)):
            by_race[race_key(row)].append(row)
    predictions = {}
    for row in prediction_rows:
        if row.get("variant") == VARIANT:
            predictions[race_key(row)] = row

    races = []
    for key, entrants in by_race.items():
        if len(entrants) != 6 or key not in predictions:
            continue
        pred = predictions[key]
        winners = [r for r in entrants if number(r.get("place_number")) == 1]
        if len(winners) != 1:
            continue
        payout = number(pred.get("payout_yen"))
        if payout is None:
            continue
        lanes = [str(int(number(r["entry_number"]))) for r in entrants]
        winner_lane = str(int(number(winners[0]["entry_number"])))
        top4 = [x.strip() for x in (pred.get("top4_candidates") or "").split(";") if x.strip()]
        if not top4:
            continue
        row = {
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "payout_yen": int(payout), "high_payout": int(payout >= HIGH_PAYOUT),
            "winner_lane": winner_lane, "current_top4": ";".join(top4),
            "current_top4_hit": int(winner_lane in top4),
            "current_axis": str(pred.get("top1_candidate", "")),
            "current_axis_hit": int(winner_lane == str(pred.get("top1_candidate", ""))),
            "features": {}, "winner_row": winners[0],
        }
        for name in FEATURES:
            vals = [feature_value(r, name) for r in entrants]
            if all(v is not None for v in vals):
                direction = FEATURES[name][1]
                ranks = rank_values(vals, direction)
                row["features"][name] = {
                    lane: rank for lane, rank in zip(lanes, ranks)
                }
            else:
                row["features"][name] = None
        races.append(row)
    return sorted(races, key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))


def score_race(race, features):
    rank_maps = [race["features"].get(name) for name in features]
    if any(x is None for x in rank_maps):
        return None
    lanes = list(rank_maps[0])
    scores = {lane: statistics.mean(m[lane] for m in rank_maps) for lane in lanes}
    ordered = sorted(scores, key=lambda lane: (scores[lane], int(lane)))
    winner = race["winner_lane"]
    rank = ordered.index(winner) + 1
    return {"winner_rank": rank, "top1": int(rank == 1),
            "top2": int(rank <= 2), "top4": int(rank <= 4),
            "ordered_lanes": ";".join(ordered)}


def metrics(races, features):
    evaluated = []
    for race in races:
        scored = score_race(race, features)
        if scored is not None:
            evaluated.append((race, scored))
    n = len(evaluated)
    return {
        "eligible_races": n,
        "coverage_percent": round(100 * n / len(races), 2) if races else None,
        "winner_top1_percent": round(100 * sum(x[1]["top1"] for x in evaluated) / n, 2) if n else None,
        "winner_top2_percent": round(100 * sum(x[1]["top2"] for x in evaluated) / n, 2) if n else None,
        "winner_top4_percent": round(100 * sum(x[1]["top4"] for x in evaluated) / n, 2) if n else None,
        "mean_winner_rank": round(statistics.mean(x[1]["winner_rank"] for x in evaluated), 3) if n else None,
        "mrr": round(statistics.mean(1 / x[1]["winner_rank"] for x in evaluated), 4) if n else None,
    }, evaluated


def main():
    races = build_races()
    dates = sorted({r["date"] for r in races})
    split = max(1, min(len(dates) - 1, int(len(dates) * 0.70)))
    train_dates, test_dates = set(dates[:split]), set(dates[split:])
    train = [r for r in races if r["date"] in train_dates]
    test = [r for r in races if r["date"] in test_dates]

    candidates = [(name,) for name in FEATURES]
    candidates += list(itertools.combinations(FEATURES, 2))
    candidate_rows = []
    for feature_set in candidates:
        train_metrics, train_eval = metrics(train, feature_set)
        if train_metrics["eligible_races"] < MIN_TRAIN_RACES:
            continue
        candidate_rows.append({
            "features": list(feature_set),
            "train": train_metrics,
            "train_evaluated": len(train_eval),
        })
    if not candidate_rows:
        raise SystemExit("No candidate feature set meets minimum training coverage")

    # Training-only selection: highest winner-top1, then MRR, then coverage.
    chosen = max(candidate_rows, key=lambda x: (
        x["train"]["winner_top1_percent"],
        x["train"]["mrr"],
        x["train"]["coverage_percent"],
    ))
    selected_features = tuple(chosen["features"])
    test_metrics, test_eval = metrics(test, selected_features)

    # High-coverage fallback: only routinely available pre-race statistics.
    # Search one-, two-, and three-feature rank averages; require >=90% train coverage.
    fallback_features = (
        "national_win_rate", "local_win_rate", "motor_top_2_percent",
        "boat_top_2_percent", "average_start_timing",
    )
    fallback_candidates = []
    for size in (1, 2, 3):
        for feature_set in itertools.combinations(fallback_features, size):
            train_result, _ = metrics(train, feature_set)
            if train_result["coverage_percent"] is not None and train_result["coverage_percent"] >= 90:
                fallback_candidates.append({
                    "features": list(feature_set),
                    "train": train_result,
                })
    if not fallback_candidates:
        raise SystemExit("No high-coverage fallback candidate met the 90% train coverage rule")
    fallback_chosen = max(fallback_candidates, key=lambda x: (
        x["train"]["winner_top1_percent"],
        x["train"]["mrr"],
        x["train"]["coverage_percent"],
    ))
    fallback_selected_features = tuple(fallback_chosen["features"])
    fallback_test_metrics, fallback_test_eval = metrics(test, fallback_selected_features)

    test_high = [r for r in test if r["high_payout"]]
    test_low = [r for r in test if not r["high_payout"]]
    high_metrics, _ = metrics(test_high, selected_features)
    low_metrics, _ = metrics(test_low, selected_features)

    def current_reference(evaluated):
        n = len(evaluated)
        return {
            "eligible_races": n,
            "current_axis_top1_percent": round(100 * sum(r["current_axis_hit"] for r, _ in evaluated) / n, 2) if n else None,
            "current_top4_hit_percent": round(100 * sum(r["current_top4_hit"] for r, _ in evaluated) / n, 2) if n else None,
        }

    high_eval = [(r, score_race(r, selected_features)) for r in test_high
                 if score_race(r, selected_features) is not None]
    fallback_high_metrics, fallback_high_eval = metrics(test_high, fallback_selected_features)
    fallback_low_metrics, fallback_low_eval = metrics(test_low, fallback_selected_features)
    low_eval = [(r, score_race(r, selected_features)) for r in test_low
                if score_race(r, selected_features) is not None]

    test_current_top4_misses = [r for r in test if not r["current_top4_hit"]]
    test_current_top4_hits = [r for r in test if r["current_top4_hit"]]
    test_high_top4_misses = [r for r in test_high if not r["current_top4_hit"]]
    omitted_winner_feature_diagnostics = {
        name: {
            "all_test_top4_misses": metrics(test_current_top4_misses, (name,))[0],
            "all_test_top4_hits": metrics(test_current_top4_hits, (name,))[0],
            "high_payout_test_top4_misses": metrics(test_high_top4_misses, (name,))[0],
        } for name in FEATURES
    }

    rows_out = []
    for race in races:
        row = {k: race[k] for k in (
            "date", "stadium_number", "race_number", "payout_yen", "high_payout",
            "winner_lane", "current_axis", "current_axis_hit", "current_top4",
            "current_top4_hit"
        )}
        scored = score_race(race, selected_features)
        row["selected_features"] = "+".join(selected_features)
        row["selected_model_winner_rank"] = scored["winner_rank"] if scored else ""
        row["selected_model_top4_hit"] = scored["top4"] if scored else ""
        row["selected_model_order"] = scored["ordered_lanes"] if scored else ""
        rows_out.append(row)

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_date_split": True,
        "whole_dates_only": True,
        "feature_set_selected_on_training_only": True,
        "pre_race_predictors_only": True,
        "outcome_used_only_as_label": True,
        "variant": VARIANT,
        "high_payout_threshold_yen": HIGH_PAYOUT,
        "matched_races": len(races),
        "dates": dates,
        "train_dates": sorted(train_dates),
        "test_dates": sorted(test_dates),
        "train_races": len(train),
        "test_races": len(test),
        "candidate_feature_sets_screened": len(candidate_rows),
        "minimum_train_coverage": MIN_TRAIN_RACES,
        "selected_features": list(selected_features),
        "selected_train_metrics": chosen["train"],
        "selected_test_metrics": test_metrics,
        "high_coverage_fallback": {
            "selection_rule": "training top1 hit rate, then MRR, then coverage",
            "minimum_training_coverage_percent": 90,
            "candidate_feature_sets_screened": len(fallback_candidates),
            "selected_features": list(fallback_selected_features),
            "selected_train_metrics": fallback_chosen["train"],
            "selected_test_metrics": fallback_test_metrics,
            "selected_test_high_payout_metrics": fallback_high_metrics,
            "selected_test_below_10000_metrics": fallback_low_metrics,
            "current_model_test_reference_same_eligible_subset": current_reference(fallback_test_eval),
            "test_top1_gain_percentage_points_same_eligible_subset": round(
                fallback_test_metrics["winner_top1_percent"] -
                current_reference(fallback_test_eval)["current_axis_top1_percent"], 2
            ) if fallback_test_eval else None,
            "test_top4_gain_percentage_points_same_eligible_subset": round(
                fallback_test_metrics["winner_top4_percent"] -
                current_reference(fallback_test_eval)["current_top4_hit_percent"], 2
            ) if fallback_test_eval else None,
            "train_candidate_leaderboard": sorted(
                fallback_candidates,
                key=lambda x: (x["train"]["winner_top1_percent"], x["train"]["mrr"]),
                reverse=True
            )[:10],
        },
        "selected_test_high_payout_metrics": high_metrics,
        "selected_test_below_10000_metrics": low_metrics,
        "current_model_test_reference_all_test_races": {
            "races": len(test),
            "axis_top1_percent": round(100 * sum(r["current_axis_hit"] for r in test) / len(test), 2) if test else None,
            "top4_hit_percent": round(100 * sum(r["current_top4_hit"] for r in test) / len(test), 2) if test else None,
        },
        "current_model_test_reference_same_eligible_subset": current_reference(test_eval),
        "current_model_test_reference_same_eligible_high_payout_subset": current_reference(high_eval),
        "current_model_test_reference_same_eligible_below_10000_subset": current_reference(low_eval),
        "test_model_top4_gain_percentage_points_same_eligible_subset": round(
            test_metrics["winner_top4_percent"] -
            current_reference(test_eval)["current_top4_hit_percent"], 2
        ) if test_eval else None,
        "candidate_train_leaderboard": sorted(candidate_rows, key=lambda x: (
            x["train"]["winner_top1_percent"], x["train"]["mrr"]
        ), reverse=True)[:15],
        "feature_coverage": {
            name: {
                "train": metrics(train, (name,))[0],
                "test": metrics(test, (name,))[0],
            } for name in FEATURES
        },
        "current_top4_omission_diagnostics_test_only": {
            "current_top4_miss_races": len(test_current_top4_misses),
            "current_top4_hit_races": len(test_current_top4_hits),
            "high_payout_current_top4_miss_races": len(test_high_top4_misses),
            "per_feature_winner_rank_metrics": omitted_winner_feature_diagnostics,
        },
        "caveats": [
            "This is a small historical chronological holdout; the test period contains only the final three dates.",
            "Feature combinations are selected using training dates only; test dates are not used for selection.",
            "All features are pre-race fields; finishing position and payout are labels only.",
            "The model is a simple within-race average-rank baseline, not a production-ready predictor.",
            "No live predictions, tickets, or main.py logic are modified.",
        ],
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows_out[0]))
        writer.writeheader()
        writer.writerows(rows_out)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
