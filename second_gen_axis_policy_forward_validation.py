#!/usr/bin/env python3
"""Research-only chronological holdout for main-axis backup allocation policies.

Policies are selected using training dates only. Test dates are held out and
never influence policy selection. This does not change live predictions.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_axis_condition_grid.csv")
OUT = Path("data/second_gen_axis_policy_forward_validation.json")
CSV_OUT = Path("data/second_gen_axis_policy_forward_validation.csv")
VARIANT = "base_only"
STAKE = 600
MIN_TRAIN_RACES = 100
POLICIES = (
    "baseline", "fixed_2_axes", "fixed_3_axes",
    "conc3_to2_else3", "conc3_to3_else2",
    "conc2_to2_else3", "conc2_to3_else2",
    "conc1_to2_else3", "conc1_to3_else2",
)


def summarize(rows, policy):
    n = len(rows)
    hits = [r for r in rows if r[policy + "_hit"] == "1"]
    returned = sum(int(r["payout_yen"] or 0) for r in hits)
    stake = n * STAKE
    return {
        "races": n,
        "six_ticket_hits": len(hits),
        "six_ticket_hit_percent": round(100 * len(hits) / n, 2) if n else None,
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(100 * returned / stake, 2) if stake else None,
        "high_payout_hits_10000_plus": sum(int(r["payout_yen"] or 0) >= 10000 for r in hits),
    }


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Missing input: {SOURCE}")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        source = list(csv.DictReader(f))
    required = {"date", "variant", "payout_yen", *[p + "_hit" for p in POLICIES]}
    if not source or not required.issubset(source[0]):
        raise SystemExit("Axis grid CSV is empty or missing required policy fields")

    rows, seen = [], set()
    for row in source:
        if row.get("variant") != VARIANT:
            continue
        key = (row["date"], row["stadium_number"], row["race_number"])
        if key in seen:
            raise SystemExit(f"Duplicate race row: {key}")
        seen.add(key)
        if row.get("payout_yen", "") == "":
            continue
        if any(row.get(p + "_hit") not in {"0", "1"} for p in POLICIES):
            raise SystemExit(f"Invalid policy hit flag: {key}")
        rows.append(row)

    dates = sorted({r["date"] for r in rows})
    if len(dates) < 4:
        raise SystemExit("At least four distinct dates are required")
    split_at = max(1, int(len(dates) * 0.7))
    train_dates, test_dates = set(dates[:split_at]), set(dates[split_at:])
    if not train_dates or not test_dates or max(train_dates) >= min(test_dates):
        raise SystemExit("Invalid chronological split")
    train = [r for r in rows if r["date"] in train_dates]
    test = [r for r in rows if r["date"] in test_dates]
    if len(train) < MIN_TRAIN_RACES or not test:
        raise SystemExit("Insufficient train/test races for policy holdout")

    train_metrics = {p: summarize(train, p) for p in POLICIES}
    eligible = [p for p in POLICIES if train_metrics[p]["races"] >= MIN_TRAIN_RACES]
    selected = sorted(eligible, key=lambda p: (
        train_metrics[p]["assumed_roi_percent"],
        train_metrics[p]["six_ticket_hit_percent"],
        p == "baseline",
    ), reverse=True)[0]
    test_metrics = {p: summarize(test, p) for p in POLICIES}
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_split": True,
        "whole_calendar_dates_only": True,
        "policy_selection_uses_training_only": True,
        "test_outcomes_not_used_for_policy_selection": True,
        "same_race_set_for_all_policies": True,
        "variant": VARIANT,
        "assumed_stake_per_race_yen": STAKE,
        "minimum_training_races": MIN_TRAIN_RACES,
        "train_dates": [min(train_dates), max(train_dates)],
        "test_dates": [min(test_dates), max(test_dates)],
        "train_races": len(train),
        "test_races": len(test),
        "selected_policy_on_training": selected,
        "training_metrics": train_metrics,
        "test_metrics": test_metrics,
        "test_selected_policy": test_metrics[selected],
        "test_baseline": test_metrics["baseline"],
        "test_roi_difference_vs_baseline_percentage_points":
            round(test_metrics[selected]["assumed_roi_percent"] -
                  test_metrics["baseline"]["assumed_roi_percent"], 2),
        "caveats": [
            "The holdout is short and based on the current historical sample.",
            "Policy search across nine predeclared variants can overfit training data.",
            "A single chronological holdout is not proof of future profitability.",
            "All returns are hypothetical at six tickets of 100 yen each.",
        ],
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as f:
        fields = ["split", "policy", "races", "six_ticket_hits", "six_ticket_hit_percent",
                  "assumed_stake_yen", "assumed_return_yen", "assumed_profit_yen",
                  "assumed_roi_percent", "high_payout_hits_10000_plus"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for split, metrics in (("train", train_metrics), ("test", test_metrics)):
            for policy, values in metrics.items():
                writer.writerow({"split": split, "policy": policy, **values})
    print(f"Axis policy holdout complete: train={len(train)} test={len(test)} selected={selected}")
    print(f"Test selected ROI={test_metrics[selected]['assumed_roi_percent']}% "
          f"baseline ROI={test_metrics['baseline']['assumed_roi_percent']}%")


if __name__ == "__main__":
    main()
