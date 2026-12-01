#!/usr/bin/env python3
"""Research-only fixed-budget main/backup stake allocation audit.

Returns are counted per ticket. If the winning combination appears in both
main and backup, both independently staked tickets are paid, avoiding the
under-count in a combined-hit-only calculation.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
OUTPUT = Path("data/second_gen_stake_allocation_audit.json")
CSV_OUTPUT = Path("data/second_gen_stake_allocation_audit.csv")
VARIANTS = [
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
]
# Per-ticket yen on each of the three main tickets; backup receives the
# complementary amount so that 3*main + 3*backup always equals 600 yen.
MAIN_STAKES = [0, 25, 50, 75, 100, 125, 150, 175, 200]


def combos(value):
    return {x.strip() for x in (value or "").split(";") if x.strip()}


def main():
    if not SOURCE.exists():
        raise SystemExit("Hierarchical ST combination CSV is missing")
    grouped = defaultdict(list)
    race_sets = {}
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            variant = row.get("variant", "")
            if variant not in VARIANTS or row.get("payout_yen", "") == "":
                continue
            try:
                payout = int(float(row["payout_yen"]))
            except (TypeError, ValueError):
                continue
            winning = row.get("winning_combination", "")
            main_hit = winning in combos(row.get("main_candidates"))
            backup_hit = winning in combos(row.get("backup_candidates"))
            key = (row.get("date", ""), row.get("stadium_number", ""), row.get("race_number", ""))
            grouped[variant].append({
                "key": key, "payout": payout,
                "main_hit": main_hit, "backup_hit": backup_hit,
            })
            race_sets.setdefault(variant, set()).add(key)

    if set(grouped) != set(VARIANTS):
        raise SystemExit("One or more expected variants are missing")
    reference = race_sets[VARIANTS[0]]
    if not reference or any(race_sets[v] != reference for v in VARIANTS):
        raise SystemExit("Variants do not share the same non-empty race set")

    summary = {}
    csv_rows = []
    for variant in VARIANTS:
        rows = grouped[variant]
        n = len(rows)
        policies = []
        for main_unit in MAIN_STAKES:
            backup_unit = 200 - main_unit
            main_hits = sum(x["main_hit"] for x in rows)
            backup_hits = sum(x["backup_hit"] for x in rows)
            overlap = sum(x["main_hit"] and x["backup_hit"] for x in rows)
            main_return = sum(x["payout"] * main_unit / 100 for x in rows if x["main_hit"])
            backup_return = sum(x["payout"] * backup_unit / 100 for x in rows if x["backup_hit"])
            total_return = main_return + backup_return
            stake = n * 600
            item = {
                "main_stake_per_ticket_yen": main_unit,
                "backup_stake_per_ticket_yen": backup_unit,
                "main_stake_share_percent": round(100 * main_unit / 200, 2),
                "backup_stake_share_percent": round(100 * backup_unit / 200, 2),
                "races": n,
                "main_hit_races": main_hits,
                "backup_hit_races": backup_hits,
                "overlap_hit_races": overlap,
                "main_return_yen": round(main_return, 2),
                "backup_return_yen": round(backup_return, 2),
                "total_stake_yen": stake,
                "total_return_yen": round(total_return, 2),
                "profit_yen": round(total_return - stake, 2),
                "roi_percent": round(100 * total_return / stake, 2),
                "ticket_level_return_counting_overlap_twice": True,
            }
            policies.append(item)
            csv_rows.append({"variant": variant, **item})
        summary[variant] = {"races": n, "policies": policies}

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_race_ticket_sets": True,
        "same_race_set_per_policy": True,
        "paired_races": len(reference),
        "fixed_budget_per_race_yen": 600,
        "ticket_count": "3 main + 3 backup",
        "main_stake_per_ticket_grid_yen": MAIN_STAKES,
        "backup_stake_per_ticket_rule": "200 yen minus main stake per ticket",
        "return_accounting": "Count main and backup winning tickets separately. If the same winning combination is present in both sets, both tickets receive their respective stake-scaled payout.",
        "variants": summary,
        "caveats": [
            "Retrospective allocation sensitivity audit, not a future profitability guarantee.",
            "All policies use identical precomputed main/backup ticket sets and identical race identities.",
            "No ticket selection or prediction logic is changed; only hypothetical stake per ticket changes.",
            "The grid is exploratory and must not be selected using this same sample for live deployment.",
            "No live prediction files or main.py are modified.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with CSV_OUTPUT.open("w", newline="", encoding="utf-8-sig") as handle:
        fields = ["variant", "main_stake_per_ticket_yen", "backup_stake_per_ticket_yen",
                  "main_stake_share_percent", "backup_stake_share_percent", "races",
                  "main_hit_races", "backup_hit_races", "overlap_hit_races",
                  "main_return_yen", "backup_return_yen", "total_stake_yen",
                  "total_return_yen", "profit_yen", "roi_percent",
                  "ticket_level_return_counting_overlap_twice"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(csv_rows)
    print(json.dumps({
        "research_only": True,
        "paired_races": len(reference),
        "base_only_policies": summary["base_only"]["policies"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
