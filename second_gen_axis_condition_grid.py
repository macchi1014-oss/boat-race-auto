#!/usr/bin/env python3
"""Research-only grid test of backup-axis allocation by main-axis concentration."""
import csv
import json
from collections import defaultdict
from itertools import permutations
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
CSV_OUT = Path("data/second_gen_axis_condition_grid.csv")
JSON_OUT = Path("data/second_gen_axis_condition_grid.json")
VARIANTS = [
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
]
POLICIES = (
    "baseline", "fixed_2_axes", "fixed_3_axes",
    "conc3_to2_else3", "conc3_to3_else2",
    "conc2_to2_else3", "conc2_to3_else2",
    "conc1_to2_else3", "conc1_to3_else2",
)


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def normalize_backup(main, backup, top4):
    seen, result = set(main), []
    for ticket in backup:
        if ticket not in seen:
            result.append(ticket)
            seen.add(ticket)
    rank = {lane: i for i, lane in enumerate(top4)}
    ordered = sorted(
        ((3 * rank[a] + 2 * rank[b] + rank[c], a, b, c)
         for a, b, c in permutations(top4, 3)),
        key=lambda x: (x[0], int(x[1]), int(x[2]), int(x[3]))
    )
    for item in ordered:
        ticket = "-".join(item[1:])
        if ticket not in seen:
            result.append(ticket)
            seen.add(ticket)
        if len(result) == 3:
            break
    if len(result) != 3:
        raise ValueError("Cannot normalize baseline backup")
    return result


def make_backup(main, top4, target_axes):
    rank = {lane: i for i, lane in enumerate(top4)}
    ordered = sorted(
        ((3 * rank[a] + 2 * rank[b] + rank[c], a, b, c)
         for a, b, c in permutations(top4, 3)),
        key=lambda x: (x[0], int(x[1]), int(x[2]), int(x[3]))
    )
    main_set = set(main)
    candidates = [x for x in ordered if "-".join(x[1:]) not in main_set]
    backup, axes = [], set()
    for item in candidates:
        ticket = "-".join(item[1:])
        if item[1] in axes:
            continue
        backup.append(ticket)
        axes.add(item[1])
        if len(axes) == target_axes:
            break
    for item in candidates:
        ticket = "-".join(item[1:])
        if ticket not in backup:
            backup.append(ticket)
        if len(backup) == 3:
            break
    if len(backup) != 3 or len(set(main + backup)) != 6:
        raise ValueError("Could not construct six unique tickets")
    return backup, len(axes)


def target_for(policy, concentration):
    if policy == "fixed_2_axes":
        return 2
    if policy == "fixed_3_axes":
        return 3
    rules = {
        "conc3_to2_else3": 2 if concentration == 3 else 3,
        "conc3_to3_else2": 3 if concentration == 3 else 2,
        "conc2_to2_else3": 2 if concentration == 2 else 3,
        "conc2_to3_else2": 3 if concentration == 2 else 2,
        "conc1_to2_else3": 2 if concentration == 1 else 3,
        "conc1_to3_else2": 3 if concentration == 1 else 2,
    }
    return rules[policy]


def stats(rows, policy):
    hits = [r for r in rows if r[f"{policy}_hit"]]
    main_hits = sum(r["winning_combination"] in r["_main"] for r in rows)
    backup_hits = sum(r["winning_combination"] in r[f"_{policy}_backup"] for r in rows)
    settled = [r for r in rows if r.get("payout_yen") not in ("", None)]
    high = [r for r in hits if r.get("payout_yen") not in ("", None)
            and int(r["payout_yen"]) >= 10000]
    returned = sum(int(r["payout_yen"]) for r in hits
                   if r.get("payout_yen") not in ("", None))
    stake = len(settled) * 600
    return {
        "races": len(rows), "settled_races": len(settled),
        "six_ticket_hits": len(hits),
        "six_ticket_hit_percent": round(100 * len(hits) / len(rows), 2) if rows else None,
        "main_hits": main_hits, "backup_hits": backup_hits,
        "high_payout_hits_10000_plus": len(high),
        "high_payout_return_yen": sum(int(r["payout_yen"]) for r in high),
        "assumed_stake_yen": stake, "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def main():
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        source_rows = list(csv.DictReader(handle))
    grouped = defaultdict(dict)
    for row in source_rows:
        if row.get("variant") in VARIANTS:
            grouped[(row["date"], row["stadium_number"], row["race_number"])][row["variant"]] = row

    output, variant_summaries = [], {}
    for variant in VARIANTS:
        race_rows = []
        for race_key, variant_rows in sorted(grouped.items()):
            row = variant_rows.get(variant)
            if not row:
                continue
            main = split(row.get("main_candidates"))
            baseline = split(row.get("backup_candidates"))
            top4 = split(row.get("top4_candidates"))
            if len(main) != 3 or len(baseline) != 3 or len(top4) != 4:
                continue
            axes = [ticket.split("-")[0] for ticket in main]
            concentration = max(axes.count(axis) for axis in set(axes))
            actual = row["winning_combination"]
            item = {
                "date": row["date"], "stadium_number": row["stadium_number"],
                "race_number": row["race_number"], "variant": variant,
                "winning_combination": actual, "payout_yen": row.get("payout_yen", ""),
                "_main": main, "main_axis_concentration": concentration,
            }
            for policy in POLICIES:
                if policy == "baseline":
                    backup = normalize_backup(main, baseline, top4)
                    axis_count = len({ticket.split("-")[0] for ticket in backup})
                else:
                    target = target_for(policy, concentration)
                    backup, axis_count = make_backup(main, top4, target)
                if len(set(main + backup)) != 6:
                    raise SystemExit(f"Duplicate tickets: {race_key}/{variant}/{policy}")
                item[f"_{policy}_backup"] = backup
                item[f"{policy}_hit"] = int(actual in set(main + backup))
                item[f"{policy}_axes"] = axis_count
            race_rows.append(item)
            output.append({
                "date": item["date"], "stadium_number": item["stadium_number"],
                "race_number": item["race_number"], "variant": variant,
                "winning_combination": actual, "payout_yen": item["payout_yen"],
                "main_axis_concentration": concentration,
                **{f"{p}_backup": ";".join(item[f"_{p}_backup"]) for p in POLICIES},
                **{f"{p}_hit": item[f"{p}_hit"] for p in POLICIES},
                **{f"{p}_axes": item[f"{p}_axes"] for p in POLICIES},
                "all_policies_six_unique": 1,
            })
        if not race_rows:
            raise SystemExit(f"No paired races for {variant}")
        buckets = {}
        for concentration in (1, 2, 3):
            subset = [r for r in race_rows if r["main_axis_concentration"] == concentration]
            if subset:
                buckets[str(concentration)] = {
                    "races": len(subset),
                    "policies": {p: stats(subset, p) for p in POLICIES},
                }
        variant_summaries[variant] = {
            "paired_races": len(race_rows),
            "policies": {p: stats(race_rows, p) for p in POLICIES},
            "by_main_axis_concentration": buckets,
        }

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_race_inputs": True,
        "same_race_set_per_policy": True,
        "fixed_budget": "3 main + 3 backup, 100 yen each; hypothetical only",
        "policy_definitions": {
            "baseline": "Existing backup tickets, normalized to three unique tickets.",
            "fixed_2_axes": "Backup tickets span two distinct first-place axes.",
            "fixed_3_axes": "Backup tickets span three distinct first-place axes.",
            "conc3_to2_else3": "Use two axes only when all three main tickets share one first-place axis; otherwise three.",
            "conc3_to3_else2": "Use three axes only when all three main tickets share one first-place axis; otherwise two.",
            "conc2_to2_else3": "Use two axes when the main tickets have a 2-of-3 first-place concentration; otherwise three.",
            "conc2_to3_else2": "Use three axes at 2-of-3 concentration; otherwise two.",
            "conc1_to2_else3": "Use two axes when all three main first-place axes differ; otherwise three.",
            "conc1_to3_else2": "Use three axes when all three main first-place axes differ; otherwise two.",
        },
        "paired_races": next(iter(variant_summaries.values()))["paired_races"],
        "variants": variant_summaries,
        "caveats": [
            "Retrospective paired comparison only; no future ROI guarantee.",
            "Allocation rules use only pre-race main ticket structure.",
            "Actual result and payout are used only for evaluation, never ticket construction.",
            "All policies retain the same main three and exactly three distinct backup tickets; all six combinations are unique.",
            "Concentration buckets are diagnostic subsets and not proof of causal effects; forward-only validation is required.",
        ],
    }
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    JSON_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["paired_races"]:
        raise SystemExit("No paired races")


if __name__ == "__main__":
    main()
