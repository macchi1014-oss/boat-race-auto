#!/usr/bin/env python3
"""Research-only chronological holdout for fixed-budget ticket stake allocation."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
JSON_OUT = Path("data/second_gen_stake_allocation_forward_validation.json")
CSV_OUT = Path("data/second_gen_stake_allocation_forward_validation.csv")
VARIANTS = [
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
]
MAIN_STAKES = [0, 25, 50, 75, 100, 125, 150, 175, 200]
SPLIT = 0.70


def combos(value):
    return {x.strip() for x in (value or "").split(";") if x.strip()}


def load_rows():
    grouped = defaultdict(dict)
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            variant = row.get("variant", "")
            if variant not in VARIANTS or row.get("payout_yen", "") == "":
                continue
            try:
                payout = int(float(row["payout_yen"]))
            except (TypeError, ValueError):
                continue
            key = (row.get("date", ""), row.get("stadium_number", ""), row.get("race_number", ""))
            if not all(key):
                continue
            winning = row.get("winning_combination", "")
            grouped[variant][key] = {
                "key": key, "payout": payout,
                "main_hit": winning in combos(row.get("main_candidates")),
                "backup_hit": winning in combos(row.get("backup_candidates")),
            }
    if set(grouped) != set(VARIANTS):
        raise SystemExit("Expected stake-allocation variants are incomplete")
    key_sets = [set(grouped[v]) for v in VARIANTS]
    if not key_sets[0] or any(s != key_sets[0] for s in key_sets[1:]):
        raise SystemExit("Variants do not share identical race identities")
    return grouped, sorted(key_sets[0])


def evaluate(rows, main_unit):
    backup_unit = 200 - main_unit
    n = len(rows)
    stake = n * 600
    main_hits = sum(r["main_hit"] for r in rows)
    backup_hits = sum(r["backup_hit"] for r in rows)
    overlap = sum(r["main_hit"] and r["backup_hit"] for r in rows)
    main_return = sum(r["payout"] * main_unit / 100 for r in rows if r["main_hit"])
    backup_return = sum(r["payout"] * backup_unit / 100 for r in rows if r["backup_hit"])
    returned = main_return + backup_return
    return {
        "main_stake_per_ticket_yen": main_unit,
        "backup_stake_per_ticket_yen": backup_unit,
        "races": n, "main_hit_races": main_hits,
        "backup_hit_races": backup_hits, "overlap_hit_races": overlap,
        "total_stake_yen": stake, "total_return_yen": round(returned, 2),
        "profit_yen": round(returned - stake, 2),
        "roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def main():
    if not SOURCE.exists():
        raise SystemExit("Hierarchical ST combination CSV is missing")
    grouped, race_keys = load_rows()
    # Split on whole calendar dates so no same-day races leak across train/test.
    dates = sorted({key[0] for key in race_keys})
    split_at = int(len(dates) * SPLIT)
    if split_at < 1 or split_at >= len(dates):
        raise SystemExit("Insufficient dates for chronological train/test split")
    train_dates, test_dates = set(dates[:split_at]), set(dates[split_at:])
    train_keys = [key for key in race_keys if key[0] in train_dates]
    test_keys = [key for key in race_keys if key[0] in test_dates]
    results, output_rows = {}, []
    for variant in VARIANTS:
        by_key = grouped[variant]
        train = [by_key[k] for k in train_keys]
        test = [by_key[k] for k in test_keys]
        train_policies = [(evaluate(train, unit), unit) for unit in MAIN_STAKES]
        # Choose using training period only. Conservative tie-break: lower main stake.
        selected_train, selected_unit = max(
            train_policies, key=lambda item: (item[0]["roi_percent"], -item[1])
        )
        selected_test = evaluate(test, selected_unit)
        baseline_test = evaluate(test, 100)
        policy_test = []
        for unit in MAIN_STAKES:
            tr = evaluate(train, unit)
            te = evaluate(test, unit)
            output_rows.append({
                "variant": variant, "policy_role": "all_grid",
                "train_main_stake_per_ticket_yen": unit,
                "test_main_stake_per_ticket_yen": unit,
                "train_roi_percent": tr["roi_percent"],
                **{f"test_{k}": v for k, v in te.items()},
            })
            policy_test.append({"main_stake_per_ticket_yen": unit,
                                "train": tr, "test": te})
        output_rows.append({
            "variant": variant, "policy_role": "train_selected",
            "train_main_stake_per_ticket_yen": selected_unit,
            "test_main_stake_per_ticket_yen": selected_unit,
            "train_roi_percent": selected_train["roi_percent"],
            **{f"test_{k}": v for k, v in selected_test.items()},
        })
        results[variant] = {
            "selected_main_stake_per_ticket_yen": selected_unit,
            "selected_backup_stake_per_ticket_yen": 200 - selected_unit,
            "train_selected_policy": selected_train,
            "selected_policy_test": selected_test,
            "equal_split_test": baseline_test,
            "all_policies": policy_test,
        }

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_split": True,
        "policy_selected_on_train_only": True,
        "test_results_excluded_from_policy_selection": True,
        "same_race_set_across_variants": True,
        "fixed_budget_per_race_yen": 600,
        "ticket_count": "3 main + 3 backup",
        "split_method": "Chronological 70% earliest calendar dates train, 30% latest calendar dates holdout test; no date is shared across splits",
        "split_ratio_train": SPLIT,
        "total_races": len(race_keys),
        "train_races": len(train_keys), "test_races": len(test_keys),\n        "train_dates": len(train_dates), "test_dates": len(test_dates),
        "train_date_range": [train_keys[0][0], train_keys[-1][0]],
        "test_date_range": [test_keys[0][0], test_keys[-1][0]],
        "main_stake_grid_yen": MAIN_STAKES,
        "variants": results,
        "caveats": [
            "Historical chronological holdout is not a guarantee of future profitability.",
            "The latest 30% is used only for evaluation; it does not select the policy.",
            "The test period may still be small or regime-specific; repeat on later live forward data.",
            "Only hypothetical stake allocation changes; ticket selection and main.py remain untouched."
        ],
    }
    JSON_OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        fields = list(output_rows[0])
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)
    print(json.dumps({
        "research_only": True, "train_races": len(train_keys),
        "test_races": len(test_keys), "test_date_range": summary["test_date_range"],
        "selected_test_roi_by_variant": {
            k: v["selected_policy_test"]["roi_percent"] for k, v in results.items()
        }
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
