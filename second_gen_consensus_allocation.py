#!/usr/bin/env python3
"""Research-only ensemble-consensus and ST-stability backup allocation grid."""
import csv
import json
from collections import defaultdict
from itertools import permutations
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
CSV_OUT = Path("data/second_gen_consensus_allocation.csv")
JSON_OUT = Path("data/second_gen_consensus_allocation.json")
VARIANTS = [
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
]
POLICIES = (
    "baseline", "fixed_2_axes", "fixed_3_axes",
    "consensus4_to2_else3", "consensus5_to2_else3",
    "consensus6_to2_else3", "stable_consensus_to2_else3",
    "large_rank_gap_to2_else3", "composite_to2_else3",
)


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def ranked_backup(main, top4, target_axes):
    rank = {lane: i for i, lane in enumerate(top4)}
    ordered = sorted(
        ((3 * rank[a] + 2 * rank[b] + rank[c], a, b, c)
         for a, b, c in permutations(top4, 3)),
        key=lambda x: (x[0], int(x[1]), int(x[2]), int(x[3]))
    )
    candidates = [x for x in ordered if "-".join(x[1:]) not in set(main)]
    backup, axes = [], set()
    for item in candidates:
        ticket = "-".join(item[1:])
        if item[1] not in axes:
            backup.append(ticket)
            axes.add(item[1])
        if len(axes) >= target_axes:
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


def normalize_backup(main, backup, top4):
    result, seen = [], set(main)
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


def target_for(policy, features):
    consensus = features["top1_consensus"]
    stable = features["st_axis_agreement"] >= 2
    gap = features["consensus_rank_gap"]
    if policy == "fixed_2_axes":
        return 2
    if policy == "fixed_3_axes":
        return 3
    if policy == "consensus4_to2_else3":
        return 2 if consensus >= 4 else 3
    if policy == "consensus5_to2_else3":
        return 2 if consensus >= 5 else 3
    if policy == "consensus6_to2_else3":
        return 2 if consensus >= 6 else 3
    if policy == "stable_consensus_to2_else3":
        return 2 if consensus >= 4 and stable else 3
    if policy == "large_rank_gap_to2_else3":
        return 2 if gap >= 4 else 3
    if policy == "composite_to2_else3":
        return 2 if consensus >= 5 and stable and gap >= 3 else 3
    raise KeyError(policy)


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
            key = (row["date"], row["stadium_number"], row["race_number"])
            grouped[key][row["variant"]] = row

    output, summaries = [], {}
    for variant in VARIANTS:
        race_rows = []
        for race_key, model_rows in sorted(grouped.items()):
            if set(model_rows) != set(VARIANTS):
                continue
            current = model_rows[variant]
            main = split(current.get("main_candidates"))
            baseline = split(current.get("backup_candidates"))
            top4 = split(current.get("top4_candidates"))
            if len(main) != 3 or len(baseline) != 3 or len(top4) != 4:
                continue

            top1_counts = defaultdict(int)
            rank_points = defaultdict(int)
            for name in VARIANTS:
                r = model_rows[name]
                top1 = str(r.get("top1_candidate", "")).strip()
                if top1:
                    top1_counts[top1] += 1
                for position, lane in enumerate(split(r.get("top4_candidates"))):
                    rank_points[lane] += 4 - position
            consensus_order = sorted(rank_points, key=lambda lane: (-rank_points[lane], int(lane)))
            if len(consensus_order) < 4:
                continue
            top1_consensus = max(top1_counts.values(), default=0)
            ordered_points = sorted(rank_points.values(), reverse=True)
            rank_gap = ordered_points[0] - ordered_points[1] if len(ordered_points) > 1 else 0

            st_pairs = [(f"base_plus_hier_t{t}_mean", f"base_plus_hier_t{t}_combined")
                        for t in (1, 3, 5)]
            axis_agreement = 0
            overlaps = []
            for mean_name, combined_name in st_pairs:
                a, b = model_rows[mean_name], model_rows[combined_name]
                axis_agreement += int(a.get("top1_candidate") == b.get("top1_candidate"))
                overlaps.append(len(set(split(a.get("top4_candidates"))) &
                                    set(split(b.get("top4_candidates")))) / 4)
            st_top4_stability = round(sum(overlaps) / len(overlaps), 4)
            features = {
                "top1_consensus": top1_consensus,
                "consensus_rank_gap": rank_gap,
                "st_axis_agreement": axis_agreement,
                "st_top4_stability": st_top4_stability,
            }
            actual = current["winning_combination"]
            item = {
                "date": current["date"], "stadium_number": current["stadium_number"],
                "race_number": current["race_number"], "variant": variant,
                "winning_combination": actual, "payout_yen": current.get("payout_yen", ""),
                "_main": main, **features,
            }
            for policy in POLICIES:
                if policy == "baseline":
                    backup = normalize_backup(main, baseline, top4)
                    axes_count = len({x.split("-")[0] for x in backup})
                else:
                    backup, axes_count = ranked_backup(main, top4, target_for(policy, features))
                if len(set(main + backup)) != 6:
                    raise SystemExit(f"Duplicate tickets: {race_key}/{variant}/{policy}")
                item[f"_{policy}_backup"] = backup
                item[f"{policy}_hit"] = int(actual in set(main + backup))
                item[f"{policy}_axes"] = axes_count
            race_rows.append(item)
            output.append({
                "date": item["date"], "stadium_number": item["stadium_number"],
                "race_number": item["race_number"], "variant": variant,
                "winning_combination": actual, "payout_yen": item["payout_yen"],
                **features,
                **{f"{p}_backup": ";".join(item[f"_{p}_backup"]) for p in POLICIES},
                **{f"{p}_hit": item[f"{p}_hit"] for p in POLICIES},
                **{f"{p}_axes": item[f"{p}_axes"] for p in POLICIES},
                "all_policies_six_unique": 1,
            })
        if not race_rows:
            raise SystemExit(f"No paired races for {variant}")
        summaries[variant] = {
            "paired_races": len(race_rows),
            "policies": {p: stats(race_rows, p) for p in POLICIES},
            "by_top1_consensus": {
                str(k): {
                    "races": sum(r["top1_consensus"] == k for r in race_rows),
                    "policies": {p: stats([r for r in race_rows if r["top1_consensus"] == k], p)
                                 for p in POLICIES},
                }
                for k in sorted({r["top1_consensus"] for r in race_rows})
            },
        }

    paired = {v["paired_races"] for v in summaries.values()}
    if len(paired) != 1:
        raise SystemExit("Variants do not share the same paired race set")
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_race_inputs": True,
        "same_race_set_per_policy": True,
        "consensus_uses_pre_race_model_outputs_only": True,
        "stability_uses_mean_vs_combined_pre_race_rankings_only": True,
        "paired_races": next(iter(paired)),
        "fixed_budget": "3 main + 3 backup, 100 yen each; hypothetical only",
        "feature_definitions": {
            "top1_consensus": "Count of seven pre-race model variants agreeing on the same top1 lane.",
            "consensus_rank_gap": "Difference between first and second lane points; each model top4 contributes 4,3,2,1.",
            "st_axis_agreement": "Number of matching top1 lanes across the three paired hierarchical ST mean/combined model pairs.",
            "st_top4_stability": "Mean top4 overlap ratio across those three ST mean/combined pairs.",
            "note": "These are model-consensus/stability proxies, not calibrated probabilities or raw racer score margins.",
        },
        "policy_definitions": {
            "baseline": "Existing backup tickets, normalized to three unique tickets.",
            "fixed_2_axes": "Two distinct backup first-place axes.",
            "fixed_3_axes": "Three distinct backup first-place axes.",
            "consensus4_to2_else3": "Two axes if at least 4 of 7 models agree on top1.",
            "consensus5_to2_else3": "Two axes if at least 5 of 7 models agree on top1.",
            "consensus6_to2_else3": "Two axes if at least 6 of 7 models agree on top1.",
            "stable_consensus_to2_else3": "Two axes if at least 4 models agree and at least 2 of 3 ST model pairs agree on top1.",
            "large_rank_gap_to2_else3": "Two axes if consensus rank-point gap is at least 4.",
            "composite_to2_else3": "Two axes if top1 consensus >=5, ST top1 agreement >=2/3, and rank-point gap >=3.",
        },
        "variants": summaries,
        "caveats": [
            "Retrospective paired comparison only; no future ROI guarantee.",
            "All allocation features are built from pre-race model outputs; result and payout are used only for evaluation.",
            "Consensus and stability are proxies, not calibrated probabilities or proven racer tendencies.",
            "Forward-only validation is required before production consideration.",
        ],
    }
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    JSON_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
