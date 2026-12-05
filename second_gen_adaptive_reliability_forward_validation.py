#!/usr/bin/env python3
"""Chronological holdout for adaptive racer-history reliability parameters.

Selects weight/shrink parameters on earlier whole dates, freezes them, and
compares against the base-only six-ticket reference on later whole dates.
Research only; no production prediction logic is changed.
"""
import csv
import json
import random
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


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def main():
    with PICKS.open(newline="", encoding="utf-8-sig") as f:
        picks = list(csv.DictReader(f))
    base_rows = {}
    for row in picks:
        if row.get("variant") != VARIANT:
            continue
        key = (row["date"], row["stadium_number"], row["race_number"])
        if key in base_rows:
            raise SystemExit(f"Duplicate base-only reference race: {key}")
        base_rows[key] = row

    # Match both strategies on exactly the same races with six distinct
    # baseline tickets, using the same backup de-duplication rule as walk-forward.
    eligible_base = {}
    for key, row in base_rows.items():
        main_t = split(row.get("main_candidates"))
        backup = list(dict.fromkeys(x for x in split(row.get("backup_candidates"))
                                    if x not in main_t))
        top4 = split(row.get("top4_candidates"))
        if (len(main_t) == 3 and len(set(main_t)) == 3
                and len(backup) == 3 and len(top4) == 4
                and row.get("payout_yen") not in ("", None)
                and row.get("winning_combination")):
            eligible_base[key] = {
                "row": row, "tickets": set(main_t + backup),
            }

    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        all_adaptive = list(csv.DictReader(f))
    adaptive = []
    for row in all_adaptive:
        key = (row["date"], row["stadium_number"], row["race_number"])
        if key in eligible_base:
            baseline_row = eligible_base[key]["row"]
            if (row.get("winning_combination") != baseline_row.get("winning_combination")
                    or int(float(row["payout_yen"])) != int(float(baseline_row["payout_yen"]))):
                raise SystemExit(f"Adaptive/baseline outcome labels differ: {key}")
            if row.get("six_unique") != "1" or len(split(row.get("six_tickets"))) != 6:
                raise SystemExit(f"Adaptive six-ticket construction is invalid: {key}")
            adaptive.append(row)

    if not adaptive:
        raise SystemExit("No matched eligible races for adaptive/baseline comparison")
    by_policy = defaultdict(list)
    for row in adaptive:
        by_policy[(row["weight"], row["shrink_k"])].append(row)
    policies = sorted(by_policy, key=lambda x: (float(x[0]), int(x[1])))
    policy_keys = {}
    for policy, rows in by_policy.items():
        keys = [(r["date"], r["stadium_number"], r["race_number"]) for r in rows]
        if len(keys) != len(set(keys)):
            raise SystemExit(f"Duplicate adaptive race keys for policy {policy}")
        policy_keys[policy] = set(keys)
    reference_keys = next(iter(policy_keys.values()))
    if any(keys != reference_keys for keys in policy_keys.values()):
        raise SystemExit("Adaptive policies do not use identical race samples")

    dates = sorted({r["date"] for r in adaptive})
    if len(dates) < 4:
        raise SystemExit("Not enough whole dates for chronological holdout")
    split_at = max(1, min(len(dates) - 1, int(len(dates) * 0.7)))
    train_dates, test_dates = dates[:split_at], dates[split_at:]
    train_set, test_set = set(train_dates), set(test_dates)

    summaries = []
    for weight, shrink in policies:
        rows = by_policy[(weight, shrink)]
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

    baseline_test = []
    for key in reference_keys:
        date = key[0]
        if date not in test_set:
            continue
        base = eligible_base[key]
        row = base["row"]
        baseline_test.append({
            "hit": int(row["winning_combination"] in base["tickets"]),
            "payout_yen": int(float(row["payout_yen"])),
        })
    baseline_metric = metric(baseline_test)
    if selected_test["races"] != baseline_metric["races"]:
        raise SystemExit("Adaptive and baseline test sample sizes differ")

    # Paired bootstrap on per-race returned-yen differences. Both methods use
    # the same settled races and the same 600-yen stake assumption.
    selected_rows = next(
        rows for policy, rows in by_policy.items()
        if float(policy[0]) == selected["weight"]
        and int(policy[1]) == selected["shrink_k"]
    )
    selected_test_by_key = {
        (row["date"], row["stadium_number"], row["race_number"]): row
        for row in selected_rows if row["date"] in test_set
    }
    paired_return_deltas = []
    for key in reference_keys:
        if key[0] not in test_set:
            continue
        adaptive_row = selected_test_by_key[key]
        baseline_row = eligible_base[key]["row"]
        baseline_tickets = eligible_base[key]["tickets"]
        adaptive_hit = adaptive_row["winning_combination"] in set(
            split(adaptive_row.get("six_tickets"))
        )
        baseline_hit = baseline_row["winning_combination"] in baseline_tickets
        adaptive_return = int(float(adaptive_row["payout_yen"])) if adaptive_hit else 0
        baseline_return = int(float(baseline_row["payout_yen"])) if baseline_hit else 0
        paired_return_deltas.append(adaptive_return - baseline_return)

    if len(paired_return_deltas) != selected_test["races"]:
        raise SystemExit("Paired bootstrap sample does not match test race count")
    paired_mean_delta = (
        sum(paired_return_deltas) / len(paired_return_deltas)
        if paired_return_deltas else 0.0
    )
    rng = random.Random(20261205)
    bootstrap_means = []
    bootstrap_samples = 10000
    sample_size = len(paired_return_deltas)
    for _ in range(bootstrap_samples):
        sampled_total = sum(
            paired_return_deltas[rng.randrange(sample_size)]
            for _ in range(sample_size)
        )
        bootstrap_means.append(sampled_total / sample_size)
    bootstrap_means.sort()
    ci_low = bootstrap_means[int(0.025 * (bootstrap_samples - 1))]
    ci_high = bootstrap_means[int(0.975 * (bootstrap_samples - 1))]
    paired_roi_delta = paired_mean_delta / 600 * 100
    paired_roi_ci = [ci_low / 600 * 100, ci_high / 600 * 100]
    if selected["train"]["races"] != sum(
            1 for key in reference_keys if key[0] in train_set):
        raise SystemExit("Adaptive training sample does not match eligible baseline races")

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_split": True,
        "whole_calendar_dates_only": True,
        "parameters_selected_on_train_only": True,
        "selected_parameters_frozen_before_test": True,
        "outcomes_used_only_for_policy_selection_and_evaluation": True,
        "matched_six_ticket_baseline_sample": True,
        "all_adaptive_policies_use_identical_race_keys": True,
        "train_test_sample_counts_match_baseline": True,
        "eligible_matched_races": len(reference_keys),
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
        "paired_test_mean_return_delta_yen_per_race": round(paired_mean_delta, 2),
        "paired_test_roi_delta_bootstrap_95_ci_percentage_points": [
            round(paired_roi_ci[0], 2), round(paired_roi_ci[1], 2)
        ],
        "paired_test_bootstrap": {
            "method": "paired race-level percentile bootstrap",
            "samples": bootstrap_samples,
            "seed": 20261205,
            "same_test_races_for_both_policies": True
        },
        "policy_grid": summaries,
        "caveats": [
            "Uses hypothetical six tickets at 100 yen each, not actual purchase records.",
            "Adaptive and baseline results are compared only on the same races with six distinct baseline tickets.",
            "Short date range; the frozen holdout is not evidence of durable profitability.",
            "The paired bootstrap interval describes uncertainty in this short holdout and is not proof of future profitability.",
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
