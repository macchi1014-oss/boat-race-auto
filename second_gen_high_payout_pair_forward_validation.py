#!/usr/bin/env python3
"""Research-only two-feature high-payout signal test with a chronological holdout.

Predictors are assembled from pre-race racer-history fields. Payout is used
only as the binary outcome. Feature pairs, directions and cutoff are selected
on earlier dates only; the later date block is untouched until evaluation.
No live prediction or ticket logic is modified.
"""
import bisect
import csv
import json
import math
import statistics
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PREDICTIONS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_high_payout_pair_forward_validation.json")
OUT_CSV = Path("data/second_gen_high_payout_pair_forward_validation.csv")
VARIANT = "base_only"
PAYOUT_THRESHOLD = 10000


def number(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def race_key(r):
    return (r.get("date", ""), str(r.get("stadium_number", "")),
            str(r.get("race_number", "")))


def mean(xs):
    return statistics.mean(xs) if xs else None


def auc(values, labels):
    pos = [v for v, y in zip(values, labels) if y == 1]
    neg = [v for v, y in zip(values, labels) if y == 0]
    if len(pos) < 5 or len(neg) < 5:
        return None
    wins = sum(1 if p > n else 0.5 if p == n else 0 for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def rank_percentiles(rows, feature, direction):
    vals = [r[feature] for r in rows]
    ordered = sorted(vals)
    n = len(ordered)
    out = []
    for v in vals:
        left = bisect.bisect_left(ordered, v)
        right = bisect.bisect_right(ordered, v)
        equal = right - left
        pct = (left + (equal - 1) / 2) / max(1, n - 1)
        out.append(pct if direction == "higher" else 1 - pct)
    return out


def summarize(rows, selected):
    n = len(rows)
    positives = sum(r["high_payout"] for r in rows)
    chosen = [r for r, yes in zip(rows, selected) if yes]
    hits = sum(r["high_payout"] for r in chosen)
    count = len(chosen)
    return {
        "races": n,
        "high_payout_races": positives,
        "base_rate_percent": round(100 * positives / n, 2) if n else None,
        "selected_races": count,
        "selected_high_payout_races": hits,
        "selected_high_payout_rate_percent": round(100 * hits / count, 2) if count else None,
        "coverage_percent": round(100 * count / n, 2) if n else None,
        "recall_percent": round(100 * hits / positives, 2) if positives else None,
        "lift_vs_base": round((hits / count) / (positives / n), 3) if count and positives and n else None,
    }


def build_rows():
    with HISTORY.open(newline="", encoding="utf-8-sig") as f:
        history_rows = list(csv.DictReader(f))
    with PREDICTIONS.open(newline="", encoding="utf-8-sig") as f:
        prediction_rows = list(csv.DictReader(f))
    history = defaultdict(list)
    for r in history_rows:
        if all(race_key(r)):
            history[race_key(r)].append(r)

    rows, seen = [], set()
    for pred in prediction_rows:
        if pred.get("variant") != VARIANT:
            continue
        k = race_key(pred)
        if k in seen:
            continue
        seen.add(k)
        people = history.get(k, [])
        payout = number(pred.get("payout_yen"))
        if len(people) < 3 or payout is None:
            continue
        valid = [r for r in people if number(r.get("entry_number")) is not None]
        try:
            lane = str(int(float(pred.get("top1_candidate", ""))))
        except (TypeError, ValueError):
            lane = ""
        by_lane = {str(int(float(r["entry_number"]))): r for r in valid}
        axis = by_lane.get(lane, {})
        fields = {}
        for name in ("national_win_rate", "local_win_rate", "motor_top_2_percent", "average_start_timing"):
            vals = [number(r.get(name)) for r in valid]
            vals = [x for x in vals if x is not None]
            fields[name + "_field_mean"] = mean(vals)
            fields[name + "_field_range"] = max(vals) - min(vals) if len(vals) >= 2 else None
            fields[name + "_axis"] = number(axis.get(name))
        sts, exs, changes = [], [], []
        for r in valid:
            st = number(r.get("snapshot_start_timing"))
            if st is None:
                st = number(r.get("race_preview_start_timing"))
            if st is not None:
                sts.append(st)
            ex = number(r.get("snapshot_exhibition_time"))
            if ex is None:
                ex = number(r.get("race_preview_exhibition_time"))
            if ex is not None:
                exs.append(ex)
            entry = number(r.get("entry_number"))
            course = number(r.get("snapshot_course_number"))
            if course is None:
                course = number(r.get("race_preview_course_number"))
            if entry is not None and course is not None and 1 <= course <= 6:
                changes.append(int(entry != course))
        axis_st = number(axis.get("snapshot_start_timing"))
        if axis_st is None:
            axis_st = number(axis.get("race_preview_start_timing"))
        axis_ex = number(axis.get("snapshot_exhibition_time"))
        if axis_ex is None:
            axis_ex = number(axis.get("race_preview_exhibition_time"))
        fields.update({
            "pre_race_st_field_mean": mean(sts),
            "pre_race_st_axis": axis_st,
            "exhibition_time_field_mean": mean(exs),
            "exhibition_time_axis": axis_ex,
            "course_change_count": sum(changes) if changes else None,
        })
        rows.append({"date": k[0], "high_payout": int(payout >= PAYOUT_THRESHOLD), **fields})
    return rows


def main():
    if not HISTORY.exists() or not PREDICTIONS.exists():
        raise SystemExit("Required input file is missing")
    rows = build_rows()
    dates = sorted({r["date"] for r in rows})
    if len(dates) < 4:
        raise SystemExit(f"Need at least 4 dates; found {len(dates)}")
    split = max(1, min(len(dates) - 1, math.floor(len(dates) * 0.7)))
    train_dates, test_dates = dates[:split], dates[split:]
    train = [r for r in rows if r["date"] in set(train_dates)]
    test = [r for r in rows if r["date"] in set(test_dates)]
    features = sorted(k for k in rows[0] if k not in {"date", "high_payout"})

    candidates = []
    for f1, f2 in combinations(features, 2):
        tr = [r for r in train if r.get(f1) is not None and r.get(f2) is not None]
        if len(tr) < 40:
            continue
        labels = [r["high_payout"] for r in tr]
        if sum(labels) < 5 or len(labels) - sum(labels) < 5:
            continue
        for d1, d2 in product(("higher", "lower"), repeat=2):
            p1 = rank_percentiles(tr, f1, d1)
            p2 = rank_percentiles(tr, f2, d2)
            scores = [(a + b) / 2 for a, b in zip(p1, p2)]
            score = auc(scores, labels)
            if score is not None:
                candidates.append({"features": [f1, f2], "directions": [d1, d2],
                                   "train_auc": score, "train_valid_n": len(tr)})
    if not candidates:
        raise SystemExit("No eligible two-feature combinations found")
    chosen = max(candidates, key=lambda x: (x["train_auc"], x["train_valid_n"], x["features"], x["directions"]))

    # Fit rank reference distributions using train only; apply frozen ranks to holdout.
    f1, f2 = chosen["features"]
    d1, d2 = chosen["directions"]
    train_pair = [r for r in train if r.get(f1) is not None and r.get(f2) is not None]
    test_pair = [r for r in test if r.get(f1) is not None and r.get(f2) is not None]
    ref1 = sorted(r[f1] for r in train_pair)
    ref2 = sorted(r[f2] for r in train_pair)

    def frozen_pct(v, ref, direction):
        left = bisect.bisect_left(ref, v)
        right = bisect.bisect_right(ref, v)
        equal = right - left
        pct = (left + equal / 2) / len(ref)
        return pct if direction == "higher" else 1 - pct

    train_scores = [(frozen_pct(r[f1], ref1, d1) + frozen_pct(r[f2], ref2, d2)) / 2 for r in train_pair]
    threshold = sorted(train_scores)[max(0, math.ceil(0.75 * len(train_scores)) - 1)]
    train_selected = [s >= threshold for s in train_scores]
    test_scores = [(frozen_pct(r[f1], ref1, d1) + frozen_pct(r[f2], ref2, d2)) / 2 for r in test_pair]
    test_selected = [s >= threshold for s in test_scores]

    train_summary = summarize(train_pair, train_selected)
    test_summary = summarize(test_pair, test_selected)
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_split": True,
        "whole_calendar_dates_only": True,
        "pre_race_features_only": True,
        "payout_used_only_as_outcome_label": True,
        "feature_pair_and_directions_selected_on_train_only": True,
        "rank_reference_and_threshold_frozen_from_train_only": True,
        "variant": VARIANT,
        "payout_threshold_yen": PAYOUT_THRESHOLD,
        "paired_races": len(rows),
        "train_dates": train_dates,
        "test_dates": test_dates,
        "train_races": len(train),
        "test_races": len(test),
        "candidate_pair_count": len(candidates),
        "selected_pair": {**chosen, "train_score_threshold": round(threshold, 6)},
        "train": train_summary,
        "test": test_summary,
        "caveats": [
            "Two-feature rank-average is a small exploratory model, not a production predictor.",
            "Many candidate pairs are screened; the holdout is essential to assess selection overfit.",
            "Only a few calendar dates are available, so uncertainty remains high.",
            "High payout is not equivalent to positive expected value or profitability.",
            "No live picks, ticket construction, or main.py logic is changed."
        ]
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["split", *train_summary.keys()])
        w.writeheader()
        w.writerow({"split": "train", **train_summary})
        w.writerow({"split": "test", **test_summary})
    print(json.dumps({"paired_races": len(rows), "selected_pair": result["selected_pair"],
                      "train": train_summary, "test": test_summary}, ensure_ascii=False))


if __name__ == "__main__":
    main()
