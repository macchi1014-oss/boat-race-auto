#!/usr/bin/env python3
"""Leakage-safe forward test of pre-race high-payout signals.

Uses only pre-race racer-history features as predictors. Payout is used only
as the binary outcome label. One feature and its direction/threshold are
selected on earlier calendar dates, then frozen for the later holdout.
Research only; never changes live predictions.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PREDICTIONS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_high_payout_forward_validation.json")
OUT_CSV = Path("data/second_gen_high_payout_forward_validation.csv")
VARIANT = "base_only"
PAYOUT_THRESHOLD = 10000
TOP_FRACTION = 0.25


def num(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def key(r):
    return (r.get("date", ""), str(r.get("stadium_number", "")),
            str(r.get("race_number", "")))


def avg(xs):
    return statistics.mean(xs) if xs else None


def percentile_cut(values, fraction):
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil((1 - fraction) * len(ordered)) - 1))
    return ordered[idx]


def auc(rows, feature, direction):
    valid = [(r[feature], r["high_payout"]) for r in rows if r.get(feature) is not None]
    positives = [x for x, y in valid if y == 1]
    negatives = [x for x, y in valid if y == 0]
    if len(positives) < 5 or len(negatives) < 5:
        return None, len(valid)
    wins = ties = 0
    for p in positives:
        for n in negatives:
            if p > n:
                wins += 1
            elif p == n:
                ties += 1
    score = (wins + 0.5 * ties) / (len(positives) * len(negatives))
    return (score if direction == "higher" else 1 - score), len(valid)


def summarize(rows, feature=None, threshold=None, direction="higher"):
    n = len(rows)
    positives = sum(r["high_payout"] for r in rows)
    selected = [r for r in rows if feature is not None and r.get(feature) is not None
                and ((r[feature] >= threshold) if direction == "higher" else (r[feature] <= threshold))]
    sn = len(selected)
    hits = sum(r["high_payout"] for r in selected)
    return {
        "races": n,
        "high_payout_races": positives,
        "high_payout_rate_percent": round(100 * positives / n, 2) if n else None,
        "selected_races": sn,
        "selected_high_payout_races": hits,
        "selected_high_payout_rate_percent": round(100 * hits / sn, 2) if sn else None,
        "selected_coverage_percent": round(100 * sn / n, 2) if n else None,
        "high_payout_recall_percent": round(100 * hits / positives, 2) if positives else None,
        "lift_vs_base": round((hits / sn) / (positives / n), 3) if sn and positives and n else None,
    }


def main():
    for p in (HISTORY, PREDICTIONS):
        if not p.exists():
            raise SystemExit(f"Missing input: {p}")
    with HISTORY.open(newline="", encoding="utf-8-sig") as f:
        history_rows = list(csv.DictReader(f))
    with PREDICTIONS.open(newline="", encoding="utf-8-sig") as f:
        prediction_rows = list(csv.DictReader(f))
    history = defaultdict(list)
    for r in history_rows:
        if all(key(r)):
            history[key(r)].append(r)

    races, seen = [], set()
    for pred in prediction_rows:
        if pred.get("variant") != VARIANT:
            continue
        k = key(pred)
        if k in seen:
            continue
        seen.add(k)
        participants = history.get(k, [])
        payout = num(pred.get("payout_yen"))
        if len(participants) < 3 or payout is None:
            continue
        try:
            axis_lane = str(int(float(pred.get("top1_candidate", ""))))
        except (TypeError, ValueError):
            axis_lane = ""
        valid = [r for r in participants if num(r.get("entry_number")) is not None]
        by_lane = {str(int(float(r["entry_number"]))): r for r in valid}
        features = {}
        for name in ("national_win_rate", "local_win_rate", "motor_top_2_percent", "average_start_timing"):
            vals = [num(r.get(name)) for r in valid]
            vals = [x for x in vals if x is not None]
            features[name + "_mean"] = avg(vals)
            features[name + "_range"] = max(vals) - min(vals) if len(vals) >= 2 else None
            features[name + "_axis"] = num(by_lane.get(axis_lane, {}).get(name))
        st_vals, ex_vals = [], []
        changes = []
        for r in valid:
            st = num(r.get("snapshot_start_timing"))
            if st is None:
                st = num(r.get("race_preview_start_timing"))
            if st is not None:
                st_vals.append(st)
            ex = num(r.get("snapshot_exhibition_time"))
            if ex is None:
                ex = num(r.get("race_preview_exhibition_time"))
            if ex is not None:
                ex_vals.append(ex)
            entry = num(r.get("entry_number"))
            course = num(r.get("snapshot_course_number"))
            if course is None:
                course = num(r.get("race_preview_course_number"))
            if entry is not None and course is not None and 1 <= course <= 6:
                changes.append(int(entry != course))
        axis = by_lane.get(axis_lane, {})
        axis_st = num(axis.get("snapshot_start_timing"))
        if axis_st is None:
            axis_st = num(axis.get("race_preview_start_timing"))
        axis_ex = num(axis.get("snapshot_exhibition_time"))
        if axis_ex is None:
            axis_ex = num(axis.get("race_preview_exhibition_time"))
        features.update({
            "pre_race_start_timing_field_mean": avg(st_vals),
            "pre_race_start_timing_axis": axis_st,
            "exhibition_time_field_mean": avg(ex_vals),
            "exhibition_time_axis": axis_ex,
            "pre_race_course_change_count": sum(changes) if changes else None,
        })
        races.append({"date": k[0], "stadium_number": k[1], "race_number": k[2],
                      "high_payout": int(payout >= PAYOUT_THRESHOLD), **features})

    dates = sorted({r["date"] for r in races})
    if len(dates) < 4:
        raise SystemExit(f"Need at least 4 distinct dates; found {len(dates)}")
    split = max(1, min(len(dates) - 1, math.floor(len(dates) * 0.7)))
    train_dates, test_dates = dates[:split], dates[split:]
    train = [r for r in races if r["date"] in set(train_dates)]
    test = [r for r in races if r["date"] in set(test_dates)]
    feature_names = sorted(k for k in races[0] if k not in {"date", "stadium_number", "race_number", "high_payout"})
    candidates = []
    for feature in feature_names:
        for direction in ("higher", "lower"):
            score, count = auc(train, feature, direction)
            if score is not None:
                candidates.append({"feature": feature, "direction": direction,
                                   "train_auc": score, "train_valid_n": count})
    if not candidates:
        raise SystemExit("No pre-race feature had enough valid train observations")
    chosen = max(candidates, key=lambda x: (x["train_auc"], x["train_valid_n"], x["feature"]))
    f, direction = chosen["feature"], chosen["direction"]
    train_values = [r[f] for r in train if r.get(f) is not None]
    threshold = percentile_cut(train_values, TOP_FRACTION) if direction == "higher" else percentile_cut(sorted(train_values), 1 - TOP_FRACTION)
    # For lower-is-riskier, the cutoff is the lower quartile.
    if direction == "lower":
        ordered = sorted(train_values)
        threshold = ordered[max(0, min(len(ordered)-1, math.floor(TOP_FRACTION * len(ordered))))]
    train_summary = summarize(train, f, threshold, direction)
    test_summary = summarize(test, f, threshold, direction)
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_split": True,
        "whole_calendar_dates_only": True,
        "pre_race_features_only": True,
        "outcomes_used_only_as_labels": True,
        "feature_and_direction_selected_on_train_only": True,
        "threshold_selected_on_train_only": True,
        "variant": VARIANT,
        "payout_threshold_yen": PAYOUT_THRESHOLD,
        "top_fraction_target": TOP_FRACTION,
        "paired_races": len(races),
        "train_dates": train_dates,
        "test_dates": test_dates,
        "train_races": len(train),
        "test_races": len(test),
        "selected_signal": {**chosen, "threshold": round(threshold, 6)},
        "train": train_summary,
        "test": test_summary,
        "candidate_count": len(candidates),
        "caveats": [
            "Only one univariate signal is selected from the training period; no multi-feature model is inferred.",
            "A small number of calendar dates limits generalization confidence.",
            "High payout is not the same as positive expected value; odds and stake profitability are not predicted.",
            "The holdout is evaluated once after freezing the training-selected feature and threshold.",
            "No live picks, ticket construction, or main.py logic is changed."
        ]
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as fobj:
        w = csv.DictWriter(fobj, fieldnames=["split", "races", "high_payout_races",
            "high_payout_rate_percent", "selected_races", "selected_high_payout_races",
            "selected_high_payout_rate_percent", "selected_coverage_percent",
            "high_payout_recall_percent", "lift_vs_base"])
        w.writeheader()
        for label, summary in (("train", train_summary), ("test", test_summary)):
            w.writerow({"split": label, **summary})
    print(json.dumps({"paired_races": len(races), "train_races": len(train),
        "test_races": len(test), "selected_signal": result["selected_signal"],
        "test": test_summary}, ensure_ascii=False))


if __name__ == "__main__":
    main()
