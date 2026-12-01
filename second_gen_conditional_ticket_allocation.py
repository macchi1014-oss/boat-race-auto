#!/usr/bin/env python3
"""Research-only conditional backup-axis allocation experiment."""
import csv
import json
from collections import defaultdict
from itertools import permutations
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
CSV_OUT = Path("data/second_gen_conditional_ticket_allocation.csv")
JSON_OUT = Path("data/second_gen_conditional_ticket_allocation.json")
VARIANTS = [
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
]
POLICIES = ("baseline", "fixed_2_axes", "fixed_3_axes", "adaptive_main_concentration")


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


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
        combo = "-".join(item[1:])
        if item[1] in axes:
            continue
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
        raise ValueError("Could not construct six unique tickets")
    return backup, len(axes)


def normalize_backup(main, backup, top4):
    """Remove main overlap and duplicates, preserving order and filling from ranked top4."""
    unique, seen = [], set(main)
    for combo in backup:
        if combo not in seen:
            unique.append(combo)
            seen.add(combo)
    if len(unique) < 3:
        rank = {lane: i for i, lane in enumerate(top4)}
        ordered = sorted(
            ((3 * rank[a] + 2 * rank[b] + rank[c], a, b, c)
             for a, b, c in permutations(top4, 3)),
            key=lambda x: (x[0], int(x[1]), int(x[2]), int(x[3]))
        )
        for item in ordered:
            combo = "-".join(item[1:])
            if combo not in seen:
                unique.append(combo)
                seen.add(combo)
            if len(unique) == 3:
                break
    if len(unique) != 3:
        raise ValueError("Could not normalize baseline backup to three unique tickets")
    return unique


def stats(rows, policy):
    hits = [r for r in rows if r[f"{policy}_hit"] == 1]
    main_hits = [r for r in rows if r["winning_combination"] in r["_main"]]
    backup_hits = [r for r in rows if r["winning_combination"] in r[f"_{policy}_backup"]]
    settled = [r for r in rows if r.get("payout_yen") not in ("", None)]
    high = [r for r in hits if r.get("payout_yen") not in ("", None) and int(r["payout_yen"]) >= 10000]
    stake = len(settled) * 600
    returned = sum(int(r["payout_yen"]) for r in hits if r.get("payout_yen") not in ("", None))
    return {
        "races": len(rows), "six_ticket_hits": len(hits),
        "six_ticket_hit_percent": round(100 * len(hits) / len(rows), 2) if rows else None,
        "main_hits": len(main_hits), "backup_hits": len(backup_hits),
        "high_payout_hits_10000_plus": len(high),
        "high_payout_return_yen": sum(int(r["payout_yen"]) for r in high),
        "assumed_stake_yen": stake, "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def main():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        source_rows = list(csv.DictReader(f))
    grouped = defaultdict(dict)
    for row in source_rows:
        if row.get("variant") in VARIANTS:
            grouped[(row["date"], row["stadium_number"], row["race_number"])][row["variant"]] = row

    output, summaries = [], {}
    for variant in VARIANTS:
        race_rows = []
        for race_key, variant_rows in sorted(grouped.items()):
            row = variant_rows.get(variant)
            if not row:
                continue
            main, baseline_backup, top4 = (
                split(row.get("main_candidates")),
                split(row.get("backup_candidates")),
                split(row.get("top4_candidates")),
            )
            if len(main) != 3 or len(baseline_backup) != 3 or len(top4) != 4:
                continue
            main_axes = [x.split("-")[0] for x in main]
            concentration = max(main_axes.count(axis) for axis in set(main_axes))
            target_axes = 2 if concentration == 3 else 3
            policies = {
                "baseline": (normalize_backup(main, baseline_backup, top4), len({x.split("-")[0] for x in normalize_backup(main, baseline_backup, top4)})),
                "fixed_2_axes": make_backup(main, top4, 2),
                "fixed_3_axes": make_backup(main, top4, 3),
                "adaptive_main_concentration": make_backup(main, top4, target_axes),
            }
            actual = row["winning_combination"]
            item = {
                "date": row["date"], "stadium_number": row["stadium_number"],
                "race_number": row["race_number"], "variant": variant,
                "winning_combination": actual, "payout_yen": row.get("payout_yen", ""),
                "_main": main, "_main_concentration": concentration,
            }
            for policy, (backup, axes_count) in policies.items():
                tickets = set(main + backup)
                if len(tickets) != 6:
                    raise SystemExit(f"Duplicate tickets at {race_key}/{variant}/{policy}")
                item[f"_{policy}_backup"] = backup
                item[f"{policy}_hit"] = int(actual in tickets)
                item[f"{policy}_axes"] = axes_count
            race_rows.append(item)
            output.append({
                "date": item["date"], "stadium_number": item["stadium_number"],
                "race_number": item["race_number"], "variant": variant,
                "winning_combination": actual, "payout_yen": item["payout_yen"],
                "main_axis_concentration": concentration,
                "adaptive_target_axes": target_axes,
                **{f"{p}_backup": ";".join(item[f"_{p}_backup"]) for p in POLICIES},
                **{f"{p}_hit": item[f"{p}_hit"] for p in POLICIES},
                **{f"{p}_axes": item[f"{p}_axes"] for p in POLICIES},
                "all_policies_six_unique": 1,
            })
        if not race_rows:
            raise SystemExit(f"No races for {variant}")
        summaries[variant] = {
            "paired_races": len(race_rows),
            "policies": {p: stats(race_rows, p) for p in POLICIES},
            "adaptive_target_axes_distribution": {
                str(k): sum(1 for r in race_rows if (2 if r["_main_concentration"] == 3 else 3) == k)
                for k in (2, 3)
            },
        }

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_race_inputs": True,
        "same_race_set_per_policy": True,
        "fixed_budget": "3 main + 3 backup, 100 yen each; hypothetical only",
        "adaptive_rule": "If all three main tickets share the same first-place axis, allocate two distinct first-place axes across backup; otherwise allocate three. Main tickets remain unchanged.",
        "policy_definitions": {
            "baseline": "Existing backup construction.",
            "fixed_2_axes": "Choose backup tickets across two distinct first-place axes.",
            "fixed_3_axes": "Choose backup tickets across three distinct first-place axes.",
            "adaptive_main_concentration": "Choose two axes when main first-place axis concentration is 3/3; otherwise choose three.",
        },
        "paired_races": next(iter(summaries.values()))["paired_races"],
        "variants": summaries,
        "caveats": [
            "Retrospective comparison only; no future ROI guarantee.",
            "Adaptive rule uses only the pre-race main ticket structure; no results, payouts, or actual course data are used to construct tickets.",
            "All policies retain the same main three and exactly three distinct backup tickets, with six unique combinations.",
            "Threshold is exploratory and requires forward-only validation before any production use.",
        ],
    }
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    JSON_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["paired_races"]:
        raise SystemExit("No paired races")


if __name__ == "__main__":
    main()
