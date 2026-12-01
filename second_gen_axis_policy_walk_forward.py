#!/usr/bin/env python3
"""Research-only expanding-window walk-forward validation of axis allocation policies."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_axis_condition_grid.csv")
OUT = Path("data/second_gen_axis_policy_walk_forward.json")
CSV_OUT = Path("data/second_gen_axis_policy_walk_forward.csv")
VARIANT = "base_only"
STAKE = 600
MIN_TRAIN_RACES = 100
MIN_TRAIN_DATES = 3
POLICIES = (
    "baseline", "fixed_2_axes", "fixed_3_axes",
    "conc3_to2_else3", "conc3_to3_else2",
    "conc2_to2_else3", "conc2_to3_else2",
    "conc1_to2_else3", "conc1_to3_else2",
)


def summarize(rows, policy):
    n = len(rows)
    hits = [r for r in rows if r[policy + "_hit"] == "1"]
    returned = sum(int(float(r["payout_yen"] or 0)) for r in hits)
    stake = n * STAKE
    return {
        "races": n, "hits": len(hits),
        "hit_percent": round(100 * len(hits) / n, 2) if n else None,
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if stake else None,
        "high_payout_hits_10000_plus": sum(int(float(r["payout_yen"] or 0)) >= 10000 for r in hits),
    }


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Missing input: {SOURCE}")
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        source = list(csv.DictReader(handle))
    required = {"date", "stadium_number", "race_number", "variant", "payout_yen",
                *[p + "_hit" for p in POLICIES]}
    if not source or not required.issubset(source[0]):
        raise SystemExit("Axis allocation source lacks required fields")

    rows, seen = [], set()
    for row in source:
        if row.get("variant") != VARIANT or not row.get("payout_yen"):
            continue
        key = (row["date"], row["stadium_number"], row["race_number"])
        if key in seen:
            raise SystemExit(f"Duplicate race: {key}")
        seen.add(key)
        if any(row.get(p + "_hit") not in {"0", "1"} for p in POLICIES):
            raise SystemExit(f"Invalid policy hit value: {key}")
        rows.append(row)

    dates = sorted({r["date"] for r in rows})
    folds, oos_rows = [], []
    for i in range(MIN_TRAIN_DATES, len(dates)):
        train_dates, test_date = set(dates[:i]), dates[i]
        train = [r for r in rows if r["date"] in train_dates]
        test = [r for r in rows if r["date"] == test_date]
        if len(train) < MIN_TRAIN_RACES or not test:
            continue
        train_metrics = {p: summarize(train, p) for p in POLICIES}
        selected = sorted(POLICIES, key=lambda p: (
            train_metrics[p]["roi_percent"],
            train_metrics[p]["hit_percent"],
            p == "baseline",
        ), reverse=True)[0]
        test_metrics = {p: summarize(test, p) for p in POLICIES}
        folds.append({
            "train_dates": [dates[0], dates[i - 1]],
            "test_date": test_date,
            "train_races": len(train), "test_races": len(test),
            "selected_policy": selected,
            "selected_test": test_metrics[selected],
            "baseline_test": test_metrics["baseline"],
            "test_metrics": test_metrics,
        })
        oos_rows.extend(test)

    if not folds:
        raise SystemExit("No eligible expanding-window folds")
    aggregate = {p: summarize(oos_rows, p) for p in POLICIES}
    selected_rows = []
    for fold in folds:
        test_date = fold["test_date"]
        fold_rows = [r for r in oos_rows if r["date"] == test_date]
        selected_rows.extend((r, fold["selected_policy"]) for r in fold_rows)
    selected_hits = sum(r[policy + "_hit"] == "1" for r, policy in selected_rows)
    selected_return = sum(
        int(float(r["payout_yen"] or 0)) for r, policy in selected_rows
        if r[policy + "_hit"] == "1"
    )
    selected_n = len(selected_rows)
    selected_stake = selected_n * STAKE
    selected_summary = {
        "races": selected_n, "hits": selected_hits,
        "hit_percent": round(100 * selected_hits / selected_n, 2),
        "stake_yen": selected_stake, "return_yen": selected_return,
        "profit_yen": selected_return - selected_stake,
        "roi_percent": round(100 * selected_return / selected_stake, 2),
    }
    baseline = aggregate["baseline"]
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "expanding_window_walk_forward": True,
        "whole_calendar_dates_only": True,
        "policy_selected_from_prior_dates_only": True,
        "test_date_never_used_for_its_policy_selection": True,
        "same_test_races_for_all_policies": True,
        "variant": VARIANT, "assumed_stake_per_race_yen": STAKE,
        "minimum_training_dates": MIN_TRAIN_DATES,
        "minimum_training_races": MIN_TRAIN_RACES,
        "all_dates": dates,
        "out_of_sample_dates": [f["test_date"] for f in folds],
        "fold_count": len(folds),
        "out_of_sample_races": len(oos_rows),
        "folds": folds,
        "aggregate_policy_metrics": aggregate,
        "daily_selected_policy_strategy": selected_summary,
        "baseline_same_dates": baseline,
        "selected_strategy_roi_difference_vs_baseline_pp":
            round(selected_summary["roi_percent"] - baseline["roi_percent"], 2),
        "caveats": [
            "The number of available calendar dates is small; results are exploratory.",
            "Each daily policy is selected using earlier dates only, but repeated policy comparison can still overfit.",
            "All returns are hypothetical: six tickets with a total stake of 600 yen per race.",
            "No live prediction, ticket, or main.py logic is changed.",
        ],
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        fields = ["test_date", "train_start", "train_end", "selected_policy",
                  "selected_test_roi", "baseline_test_roi", "selected_test_hits",
                  "baseline_test_hits", "test_races"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for f in folds:
            writer.writerow({
                "test_date": f["test_date"], "train_start": f["train_dates"][0],
                "train_end": f["train_dates"][1], "selected_policy": f["selected_policy"],
                "selected_test_roi": f["selected_test"]["roi_percent"],
                "baseline_test_roi": f["baseline_test"]["roi_percent"],
                "selected_test_hits": f["selected_test"]["hits"],
                "baseline_test_hits": f["baseline_test"]["hits"],
                "test_races": f["test_races"],
            })
    print(f"Axis walk-forward complete: folds={len(folds)} OOS races={len(oos_rows)}")
    print(f"Daily-selected ROI={selected_summary['roi_percent']}%; baseline ROI={baseline['roi_percent']}%")


if __name__ == "__main__":
    main()
