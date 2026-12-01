#!/usr/bin/env python3
"""Chronological holdout validation for predeclared race-selection filters.

Research only. Filters use pre-race model-consensus/ST signals. Outcomes are
used only for scoring. No live prediction or ticket-generation logic changes.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_race_selection.csv")
JSON_OUT = Path("data/second_gen_race_selection_forward_validation.json")
CSV_OUT = Path("data/second_gen_race_selection_forward_validation.csv")
TRAIN_RATIO = 0.70
STAKE_PER_RACE = 600
MIN_TRAIN_SELECTED = 100


def summarize(rows):
    n = len(rows)
    hits = [r for r in rows if str(r.get("hit", "0")) == "1"]
    returned = sum(int(float(r["payout_yen"])) for r in hits
                   if r.get("payout_yen") not in ("", None))
    stake = n * STAKE_PER_RACE
    return {
        "selected_races": n,
        "six_ticket_hits": len(hits),
        "hit_rate_percent": round(100 * len(hits) / n, 2) if n else None,
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def main():
    if not SOURCE.exists():
        raise SystemExit("Race-selection source CSV is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        source = list(csv.DictReader(handle))
    if not source:
        raise SystemExit("Race-selection source CSV is empty")

    dates = sorted({r["date"] for r in source if r.get("date")})
    if len(dates) < 2:
        raise SystemExit("At least two calendar dates are required for chronological holdout")
    train_count = max(1, min(len(dates) - 1, int(len(dates) * TRAIN_RATIO)))
    train_dates, test_dates = dates[:train_count], dates[train_count:]
    train_set, test_set = set(train_dates), set(test_dates)
    if train_dates[-1] >= test_dates[0] or train_set & test_set:
        raise SystemExit("Chronological date split failed")

    grouped = defaultdict(list)
    for row in source:
        if row.get("split") or row.get("filter") is None:
            continue
        if row.get("date") in train_set:
            grouped[(row["variant"], row["filter"], "train")].append(row)
        elif row.get("date") in test_set:
            grouped[(row["variant"], row["filter"], "test")].append(row)

    variants = sorted({r["variant"] for r in source})
    filters = sorted({r["filter"] for r in source})
    summaries, output = {}, []
    for variant in variants:
        summaries[variant] = {"filters": {}, "train_selected_filter": None}
        train_candidates = []
        for filter_name in filters:
            train_rows = [r for r in grouped[(variant, filter_name, "train")]
                          if r.get("selected_for_bet") == "1"]
            test_rows = [r for r in grouped[(variant, filter_name, "test")]
                         if r.get("selected_for_bet") == "1"]
            train_stats, test_stats = summarize(train_rows), summarize(test_rows)
            summaries[variant]["filters"][filter_name] = {
                "train": train_stats,
                "test": test_stats,
                "train_coverage_percent": round(100 * len(train_rows) / (len(train_dates) and sum(
                    1 for r in source if r.get("variant") == variant and r.get("filter") == "all_races"
                    and r.get("date") in train_set
                ) or 1), 2),
                "test_coverage_percent": round(100 * len(test_rows) / (sum(
                    1 for r in source if r.get("variant") == variant and r.get("filter") == "all_races"
                    and r.get("date") in test_set
                ) or 1), 2),
            }
            if len(train_rows) >= MIN_TRAIN_SELECTED and train_stats["assumed_roi_percent"] is not None:
                train_candidates.append((train_stats["assumed_roi_percent"], filter_name))
            for split_name, rows, stats in (
                ("train", train_rows, train_stats), ("test", test_rows, test_stats)
            ):
                output.append({
                    "variant": variant, "filter": filter_name, "split": split_name,
                    **stats,
                })

        if train_candidates:
            # Deterministic tie-break: higher training ROI, then broader filter name ordering.
            _, chosen = max(train_candidates, key=lambda x: (x[0], x[1]))
            summaries[variant]["train_selected_filter"] = chosen
            summaries[variant]["train_selected_filter_test"] = summaries[variant]["filters"][chosen]["test"]
            summaries[variant]["train_selected_filter_train"] = summaries[variant]["filters"][chosen]["train"]
        else:
            summaries[variant]["train_selected_filter"] = None
            summaries[variant]["selection_note"] = (
                f"No filter reached the minimum {MIN_TRAIN_SELECTED} training races."
            )

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_split": True,
        "whole_calendar_dates_only": True,
        "filter_thresholds_predeclared": True,
        "filter_choice_uses_training_only": True,
        "test_outcomes_excluded_from_filter_choice": True,
        "same_race_date_split_across_variants": True,
        "source_paired_races": len({(r["date"], r["stadium_number"], r["race_number"])
                                    for r in source}),
        "train_dates": len(train_dates),
        "test_dates": len(test_dates),
        "train_date_range": [train_dates[0], train_dates[-1]],
        "test_date_range": [test_dates[0], test_dates[-1]],
        "train_date_list": train_dates,
        "test_date_list": test_dates,
        "split_ratio_train": TRAIN_RATIO,
        "minimum_training_selected_races_for_filter_choice": MIN_TRAIN_SELECTED,
        "stake_assumption": "600 yen per selected race; six tickets x 100 yen; hypothetical only",
        "variants": summaries,
        "caveats": [
            "All filter definitions are fixed before holdout evaluation; no threshold is tuned on test outcomes.",
            "The best training filter is selected using training data only and then evaluated once on later dates.",
            "Small date counts make this an early diagnostic, not production evidence.",
            "A simulated ROI is not a real betting record or a future return guarantee.",
        ],
    }
    JSON_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        fields = list(output[0]) if output else ["variant", "filter", "split"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
