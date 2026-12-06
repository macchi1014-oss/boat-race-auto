#!/usr/bin/env python3
"""Frozen forward monitor for the previously selected high-payout signal.

The feature pair, directions, rank references and threshold are recovered only
from the original training dates in the frozen report. Evaluation uses dates
strictly later than the report's original holdout. No re-fitting or live edits.
"""
import bisect
import csv
import json
from pathlib import Path

import second_gen_high_payout_pair_forward_validation as source

REPORT = Path("data/second_gen_high_payout_pair_forward_validation.json")
OUT_JSON = Path("data/second_gen_high_payout_frozen_monitor.json")
OUT_CSV = Path("data/second_gen_high_payout_frozen_monitor.csv")


def pct(value, reference, direction):
    left = bisect.bisect_left(reference, value)
    right = bisect.bisect_right(reference, value)
    rank = (left + (right - left) / 2) / len(reference)
    return rank if direction == "higher" else 1 - rank


def main():
    if not REPORT.exists():
        raise SystemExit("Original frozen-selection report is missing")
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    pair = report["selected_pair"]
    f1, f2 = pair["features"]
    d1, d2 = pair["directions"]
    threshold = float(pair["train_score_threshold"])
    train_dates = set(report["train_dates"])
    cutoff_date = max(report["test_dates"])

    rows = source.build_rows()
    train_pair = [r for r in rows if r["date"] in train_dates
                  and r.get(f1) is not None and r.get(f2) is not None]
    if len(train_pair) != report["train"]["races"] and len(train_pair) < 40:
        raise SystemExit("Frozen training reference is unexpectedly small")
    ref1 = sorted(r[f1] for r in train_pair)
    ref2 = sorted(r[f2] for r in train_pair)

    future = [r for r in rows if r["date"] > cutoff_date
              and r.get(f1) is not None and r.get(f2) is not None]
    future.sort(key=lambda r: r["date"])
    scores = [(pct(r[f1], ref1, d1) + pct(r[f2], ref2, d2)) / 2 for r in future]
    selected = [s >= threshold for s in scores]
    summary = source.summarize(future, selected)

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_after_original_holdout": True,
        "feature_pair_directions_rank_reference_and_threshold_frozen": True,
        "no_refitting_on_monitor_dates": True,
        "monitor_start_date_exclusive": cutoff_date,
        "monitor_dates": sorted({r["date"] for r in future}),
        "selected_pair": pair,
        "training_reference_races": len(train_pair),
        "future": summary,
        "status": "waiting_for_new_dates" if not future else "monitoring",
        "caveat": "High-payout classification is not evidence of positive expected value or profitability."
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = ["date", "high_payout", "score", "selected"]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row, score, flag in zip(future, scores, selected):
            writer.writerow({"date": row["date"], "high_payout": row["high_payout"],
                             "score": round(score, 6), "selected": int(flag)})
    print(json.dumps({"status": result["status"], "monitor_dates": result["monitor_dates"],
                      "future": summary, "selected_pair": pair}, ensure_ascii=False))


if __name__ == "__main__":
    main()
