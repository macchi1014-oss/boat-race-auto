#!/usr/bin/env python3
"""Research-only chronological validation of backup first-place-axis breadth.

The axis-count policy is selected using earlier calendar dates only, then frozen
for later dates. Main tickets and top-four candidates remain unchanged.
"""
import csv, json
from collections import defaultdict
from itertools import permutations
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_ticket_axis_forward_validation.json")
OUT_CSV = Path("data/second_gen_ticket_axis_forward_validation.csv")
VARIANT = "base_only"
TRAIN_END = "2026-11-29"
TEST_START = "2026-11-30"
MIN_TRAIN_RACES = 100


def split(v):
    return [x.strip() for x in (v or "").split(";") if x.strip()]


def build_backup(main, top4, target_axes):
    rank = {lane: i for i, lane in enumerate(top4)}
    ordered = sorted(
        ((3 * rank[a] + 2 * rank[b] + rank[c], a, b, c)
         for a, b, c in permutations(top4, 3)),
        key=lambda x: (x[0], int(x[1]), int(x[2]), int(x[3])))
    candidates = [x for x in ordered if "-".join(x[1:]) not in set(main)]
    backup, axes = [], set()
    for item in candidates:
        combo = "-".join(item[1:])
        if item[1] not in axes:
            backup.append(combo)
            axes.add(item[1])
            if len(axes) >= target_axes:
                break
    for item in candidates:
        combo = "-".join(item[1:])
        if combo not in backup:
            backup.append(combo)
        if len(backup) == 3:
            break
    if len(backup) != 3 or len(set(main + backup)) != 6:
        raise ValueError("Invalid six-ticket construction")
    return backup


def score(rows, policy):
    settled = [r for r in rows if r["payout_yen"] not in ("", None)]
    hits = [r for r in settled if r["winning_combination"] in r[policy]]
    returned = sum(int(r["payout_yen"]) for r in hits if r["payout_yen"] not in ("", None))
    stake = len(settled) * 600
    return {
        "races": len(rows), "settled_races": len(settled), "hits": len(hits),
        "hit_rate_percent": round(100 * len(hits) / len(rows), 2) if rows else None,
        "stake_yen": stake, "return_yen": returned, "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def main():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        source = list(csv.DictReader(f))
    grouped = defaultdict(dict)
    for row in source:
        if row.get("variant") == VARIANT:
            grouped[(row["date"], row["stadium_number"], row["race_number"])] = row

    records = []
    for key, row in sorted(grouped.items()):
        main_t = split(row.get("main_candidates"))
        base_b = split(row.get("backup_candidates"))
        top4 = split(row.get("top4_candidates"))
        if len(main_t) != 3 or len(base_b) != 3 or len(top4) != 4:
            continue
        base_b = list(dict.fromkeys(x for x in base_b if x not in main_t))
        if len(base_b) < 3:
            continue
        records.append({
            "date": row["date"], "winning_combination": row["winning_combination"],
            "payout_yen": row.get("payout_yen", ""), "baseline": set(main_t + base_b[:3]),
            "main": main_t, "top4": top4,
        })
    train = [r for r in records if r["date"] <= TRAIN_END]
    test = [r for r in records if r["date"] >= TEST_START]
    if len(train) < MIN_TRAIN_RACES or not test:
        raise SystemExit(f"Insufficient chronological data: train={len(train)}, test={len(test)}")

    for r in records:
        for axes in (1, 2, 3):
            r[f"axes_{axes}"] = set(r["main"] + build_backup(r["main"], r["top4"], axes))

    train_metrics = {f"axes_{a}": score(train, f"axes_{a}") for a in (1, 2, 3)}
    train_metrics["baseline"] = score(train, "baseline")
    # Compare the unchanged baseline against every axis-count policy.
    # Training ROI is the only selection signal; ties prefer the baseline,
    # then the two-axis policy, then one and three axes (stable conservative order).
    policy_order = ("baseline", "axes_2", "axes_1", "axes_3")
    selected_policy = max(
        policy_order,
        key=lambda policy: (
            train_metrics[policy]["roi_percent"]
            if train_metrics[policy]["roi_percent"] is not None else -1,
            -policy_order.index(policy),
        ),
    )
    test_metrics = {f"axes_{a}": score(test, f"axes_{a}") for a in (1, 2, 3)}
    test_metrics["baseline"] = score(test, "baseline")
    result = {
        "research_only": True, "does_not_change_live_predictions": True,
        "strict_chronological_split": True, "whole_calendar_dates_only": True,
        "pre_race_ticket_inputs_only": True, "payout_used_only_as_outcome_label": True,
        "policy_selected_on_train_only": True, "selected_policy_frozen_before_test": True,
        "baseline_included_in_policy_selection": True,
        "selection_candidates": list(policy_order),
        "variant": VARIANT, "train_date_range": [min(r["date"] for r in train), TRAIN_END],
        "test_date_range": [TEST_START, max(r["date"] for r in test)],
        "train_races": len(train), "test_races": len(test),
        "minimum_training_races": MIN_TRAIN_RACES,
        "train_metrics": train_metrics, "selected_policy": selected_policy,
        "selected_axis_count": int(selected_policy.replace("axes_", "")) if selected_policy.startswith("axes_") else None,
        "selected_train_metrics": train_metrics[selected_policy],
        "test_metrics": test_metrics,
        "selected_policy_test_metrics": test_metrics[selected_policy],
        "test_roi_delta_vs_baseline_points": round(
            test_metrics[selected_policy]["roi_percent"] - test_metrics["baseline"]["roi_percent"], 2)
            if test_metrics[selected_policy]["roi_percent"] is not None and test_metrics["baseline"]["roi_percent"] is not None else None,
        "caveats": [
            "Single chronological holdout with a short date window; uncertainty remains high.",
            "ROI is hypothetical at six tickets x 100 yen per settled race.",
            "No production ticket logic or prediction inputs are modified."
        ]
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["split", "policy", "axis_count", "races", "settled_races", "hits", "hit_rate_percent", "stake_yen", "return_yen", "profit_yen", "roi_percent"])
        w.writeheader()
        for label, metrics in (("train", train_metrics), ("test", test_metrics)):
            for policy, m in metrics.items():
                w.writerow({"split": label, "policy": policy, "axis_count": policy.replace("axes_", "") if policy.startswith("axes_") else "", **m})
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
