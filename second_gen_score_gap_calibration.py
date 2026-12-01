#!/usr/bin/env python3
"""Research-only score-gap calibration report using chronological backtest rows.

Score-gap bands are fixed in advance. No test outcomes are used to choose
thresholds. This report does not change live predictions or confidence labels.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/second_gen_backtest.csv")
OUTPUT = Path("data/second_gen_score_gap_calibration.json")
CSV_OUTPUT = Path("data/second_gen_score_gap_calibration.csv")
STAKE = 600
BANDS = [
    ("0-2", 0, 2),
    ("3-5", 3, 5),
    ("6-10", 6, 10),
    ("11+", 11, None),
]
MODELS = ("baseline", "second_gen")


def as_int(value, default=None):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def summarize(rows):
    n = len(rows)
    hits_top1 = sum(r["winner_top1"] == "1" for r in rows)
    hits_top4 = sum(r["winner_in_top4"] == "1" for r in rows)
    combo_hits = sum(r["combo_hit"] == "1" for r in rows)
    returned = sum(r["payout_yen"] for r in rows if r["combo_hit"] == "1")
    stake = n * STAKE
    return {
        "races": n,
        "winner_top1_rate_percent": round(hits_top1 / n * 100, 2) if n else None,
        "winner_top4_rate_percent": round(hits_top4 / n * 100, 2) if n else None,
        "six_ticket_hit_rate_percent": round(combo_hits / n * 100, 2) if n else None,
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(returned / stake * 100, 2) if n else None,
    }


def main():
    if not INPUT.exists():
        raise SystemExit(f"Missing {INPUT}")
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        source = list(csv.DictReader(f))
    required = {"date", "stadium_number", "race_number", "model", "score_gap",
                "winner_top1", "winner_in_top4", "combo_hit", "payout_yen"}
    if not source or not required.issubset(source[0]):
        raise SystemExit("Backtest CSV is empty or missing required fields")

    rows = []
    seen = set()
    for row in source:
        model = row["model"]
        if model not in MODELS:
            continue
        gap = as_int(row["score_gap"])
        payout = as_int(row["payout_yen"])
        if gap is None or gap < 0 or payout is None:
            continue
        key = (row["date"], row["stadium_number"], row["race_number"], model)
        if key in seen:
            raise SystemExit(f"Duplicate row: {key}")
        seen.add(key)
        rows.append({
            "date": row["date"],
            "stadium_number": row["stadium_number"],
            "race_number": row["race_number"],
            "model": model,
            "score_gap": gap,
            "winner_top1": row["winner_top1"],
            "winner_in_top4": row["winner_in_top4"],
            "combo_hit": row["combo_hit"],
            "payout_yen": payout,
        })

    dates = sorted({r["date"] for r in rows})
    if len(dates) < 4:
        raise SystemExit("At least four distinct dates are required for chronological split")
    split_at = max(1, int(len(dates) * 0.7))
    train_dates = set(dates[:split_at])
    test_dates = set(dates[split_at:])
    if not train_dates or not test_dates or max(train_dates) >= min(test_dates):
        raise SystemExit("Chronological train/test split is invalid")

    groups = defaultdict(list)
    for row in rows:
        for split, date_set in (("train", train_dates), ("test", test_dates), ("all", set(dates))):
            if row["date"] in date_set:
                groups[(row["model"], split)].append(row)

    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_split": True,
        "whole_calendar_dates_only": True,
        "fixed_score_gap_bands_predeclared": True,
        "test_outcomes_not_used_to_choose_bands": True,
        "score_gap_definition": "Difference between the highest and second-highest aggregate ranking scores; not a calibrated probability.",
        "assumed_stake_per_race_yen": STAKE,
        "train_dates": [min(train_dates), max(train_dates)],
        "test_dates": [min(test_dates), max(test_dates)],
        "train_date_count": len(train_dates),
        "test_date_count": len(test_dates),
        "models": {},
        "caveats": [
            "Score gap is a ranking-margin proxy, not a probability of winning.",
            "Bands are descriptive and fixed before reading outcomes.",
            "Short test period and small band samples may produce unstable rates.",
            "The backtest baseline is not guaranteed to be identical to live main.py.",
        ],
    }

    for model in MODELS:
        report["models"][model] = {}
        for split in ("train", "test", "all"):
            model_rows = groups[(model, split)]
            band_results = {}
            for label, lower, upper in BANDS:
                band_rows = [r for r in model_rows
                             if r["score_gap"] >= lower
                             and (upper is None or r["score_gap"] <= upper)]
                band_results[label] = summarize(band_rows)
            report["models"][model][split] = {
                "overall": summarize(model_rows),
                "score_gap_bands": band_results,
            }

    # Verify paired model race identities within each chronological split.
    for split, date_set in (("train", train_dates), ("test", test_dates), ("all", set(dates))):
        identity_sets = {}
        for model in MODELS:
            identity_sets[model] = {
                (r["date"], r["stadium_number"], r["race_number"])
                for r in rows if r["model"] == model and r["date"] in date_set
            }
        if identity_sets["baseline"] != identity_sets["second_gen"]:
            raise SystemExit(f"Model race identities are not paired in {split}")

    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = ["model", "split", "score_gap_band", "races",
              "winner_top1_rate_percent", "winner_top4_rate_percent",
              "six_ticket_hit_rate_percent", "assumed_stake_yen",
              "assumed_return_yen", "assumed_profit_yen", "assumed_roi_percent"]
    with CSV_OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for model in MODELS:
            for split in ("train", "test", "all"):
                for band, metrics in report["models"][model][split]["score_gap_bands"].items():
                    writer.writerow({"model": model, "split": split,
                                     "score_gap_band": band, **metrics})
    print("Research-only chronological score-gap calibration complete.")
    for model in MODELS:
        test = report["models"][model]["test"]
        print(f"{model}: test races={test['overall']['races']} "
              f"top1={test['overall']['winner_top1_rate_percent']}% "
              f"six-hit={test['overall']['six_ticket_hit_rate_percent']}%")
        for band, item in test["score_gap_bands"].items():
            print(f"  gap {band}: n={item['races']} "
                  f"top1={item['winner_top1_rate_percent']}% "
                  f"six-hit={item['six_ticket_hit_rate_percent']}% "
                  f"ROI={item['assumed_roi_percent']}%")


if __name__ == "__main__":
    main()
