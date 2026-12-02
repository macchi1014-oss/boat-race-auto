#!/usr/bin/env python3
"""Chronological holdout for adaptive racer-history reliability parameters.

Selects weight/shrink parameters on earlier whole dates, freezes them, and
compares against the base-only six-ticket reference on later whole dates.
Research only; no production prediction logic is changed.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_adaptive_racer_reliability.csv")
PICKS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_adaptive_reliability_forward_validation.json")
OUT_CSV = Path("data/second_gen_adaptive_reliability_forward_validation.csv")
VARIANT = "base_only"


def metric(rows):
    n = len(rows)
    hits = sum(int(r["hit"]) for r in rows)
    returned = sum(int(float(r["payout_yen"])) for r in rows if int(r["hit"]))
    stake = n * 600
    return {
        "races": n, "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2) if n else None,
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def main():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        adaptive = list(csv.DictReader(f))
    by_date = defaultdict(list)
    for row in adaptive:
        by_date[row["date"]].append(row)
    dates = sorted(by_date)
    if len(dates) < 4:
        raise SystemExit("Not enough whole dates for chronological holdout")
    split_at = max(1, min(len(dates) - 1, int(len(dates) * 0.7)))
    train_dates, test_dates = dates[:split_at], dates[split_at:]
    train_set, test_set = set(train_dates), set(test_dates)

    policies = sorted({(r["weight"], r["shrink_k"]) for r in adaptive},
                      key=lambda x: (float(x[0]), int(x[1])))
    summaries = []
    for weight, shrink in policies:
        rows = [r for r in adaptive
                if r["weight"] == weight and r["shrink_k"] == shrink]
        train = [r for r in rows if r["date"] in train_set]
        test = [r for r in rows if r["date"] in test_set]
        summaries.append({
            "weight": float(weight), "shrink_k": int(shrink),
            "train": metric(train), "test": metric(test),
        })
    selected = max(summaries, key=lambda x: (
        x["train"]["roi_percent"] if x["train"]["roi_percent"] is not None else -1,
        x["train"]["hit_rate_percent"] if x["train"]["hit_rate_percent"] is not None else -1,
        -x["weight"], -x["shrink_k"]))
    selected_test = selected["test"]

    with PICKS.open(newline="", encoding="utf-8-sig") as f:
        picks = list(csv.DictReader(f))
    base_rows = {}
    for row in picks:
        if row.get("variant") != VARIANT:
            continue
        key = (row["date"], row["stadium_number"], row["race_number"])
        if key in base_rows:
            raise SystemExit(f"Duplicate base-only reference race: {key}")
        if row.get("payout_yen") in ("", None) or not row.get("winning_combination"):
            continue
        main = [x for x in row.get("main_candidates", "").split(";") if x]
        backup = [x for x in row.get("backup_candidates", "").split(";") if x]
        if len(main) != 3 or len(backup) != 3 or len(set(main + backup)) != 6:
            continue
        base_rows[key] = row
    baseline_test = []
    for (date, _, _), row in base_rows.items():
        if date not in test_set:
            continue
        baseline_test.append({
            "hit": int(row["winning_combination"] in
                       set(row["main_candidates"].split(";") + row["backup_candidates"].split(";"))),
            "payout_yen": int(float(row["payout_yen"])),
        })
    baseline_metric = metric(baseline_test)

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_split": True,
        "whole_calendar_dates_only": True,
        "parameters_selected_on_train_only": True,
        "selected_parameters_frozen_before_test": True,
        "outcomes_used_only_for_policy_selection_and_evaluation": True,
        "train_dates": [train_dates[0], train_dates[-1]],
        "test_dates": [test_dates[0], test_dates[-1]],
        "train_date_count": len(train_dates),
        "test_date_count": len(test_dates),
        "selected_policy": {
            "weight": selected["weight"], "shrink_k": selected["shrink_k"],
            "train": selected["train"], "test": selected_test,
        },
        "baseline_test": baseline_metric,
        "test_roi_delta_vs_baseline_points": round(
            selected_test["roi_percent"] - baseline_metric["roi_percent"], 2),
        "policy_grid": summaries,
        "caveats": [
            "Uses hypothetical six tickets at 100 yen each, not actual purchase records.",
            "Short date range; the frozen holdout is not evidence of durable profitability.",
            "The adaptive profile ranking is research-only and differs from the production ticket generator.",
        ],
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "weight", "shrink_k", "train_races", "train_roi_percent",
            "test_races", "test_hits", "test_roi_percent", "test_profit_yen",
            "selected_on_train",
        ])
        writer.writeheader()
        for row in summaries:
            writer.writerow({
                "weight": row["weight"], "shrink_k": row["shrink_k"],
                "train_races": row["train"]["races"],
                "train_roi_percent": row["train"]["roi_percent"],
                "test_races": row["test"]["races"], "test_hits": row["test"]["hits"],
                "test_roi_percent": row["test"]["roi_percent"],
                "test_profit_yen": row["test"]["profit_yen"],
                "selected_on_train": int(row["weight"] == selected["weight"]
                                         and row["shrink_k"] == selected["shrink_k"]),
            })
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
