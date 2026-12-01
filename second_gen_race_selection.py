#!/usr/bin/env python3
"""Research-only race selection / pass-vs-bet evaluation using pre-race model consensus."""
import csv
import json
from collections import defaultdict
from itertools import permutations
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
CSV_OUT = Path("data/second_gen_race_selection.csv")
JSON_OUT = Path("data/second_gen_race_selection.json")
VARIANTS = [
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
]
FILTERS = (
    "all_races",
    "consensus_ge4",
    "consensus_ge5",
    "consensus_ge6",
    "st_axis_agreement_ge2",
    "st_top4_stability_ge_half",
    "consensus5_and_stable",
    "consensus5_and_rank_gap3",
)


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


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
    if len(result) != 3 or len(set(main + result)) != 6:
        raise ValueError("Could not construct six unique tickets")
    return result


def selected(name, f):
    if name == "all_races":
        return True
    if name == "consensus_ge4":
        return f["top1_consensus"] >= 4
    if name == "consensus_ge5":
        return f["top1_consensus"] >= 5
    if name == "consensus_ge6":
        return f["top1_consensus"] >= 6
    if name == "st_axis_agreement_ge2":
        return f["st_axis_agreement"] >= 2
    if name == "st_top4_stability_ge_half":
        return f["st_top4_stability"] >= 0.5
    if name == "consensus5_and_stable":
        return f["top1_consensus"] >= 5 and f["st_axis_agreement"] >= 2
    if name == "consensus5_and_rank_gap3":
        return f["top1_consensus"] >= 5 and f["consensus_rank_gap"] >= 3
    raise KeyError(name)


def summarize(rows):
    n = len(rows)
    hits = [r for r in rows if r["hit"]]
    settled = [r for r in rows if r["payout_yen"] not in ("", None)]
    returned = sum(int(r["payout_yen"]) for r in hits
                   if r["payout_yen"] not in ("", None))
    high = [r for r in hits if r["payout_yen"] not in ("", None)
            and int(r["payout_yen"]) >= 10000]
    stake = len(settled) * 600
    return {
        "selected_races": n,
        "settled_races": len(settled),
        "six_ticket_hits": len(hits),
        "hit_rate_percent": round(100 * len(hits) / n, 2) if n else None,
        "high_payout_hits_10000_plus": len(high),
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(100 * returned / stake, 2) if stake else None,
        "average_return_per_selected_race_yen": round(returned / len(settled), 2) if settled else None,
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
        for key, model_rows in sorted(grouped.items()):
            if set(model_rows) != set(VARIANTS):
                continue
            current = model_rows[variant]
            main = split(current.get("main_candidates"))
            backup = normalize_backup(main, split(current.get("backup_candidates")),
                                      split(current.get("top4_candidates")))
            if len(main) != 3 or len(split(current.get("top4_candidates"))) != 4:
                continue

            top1_counts = defaultdict(int)
            rank_points = defaultdict(int)
            for name in VARIANTS:
                r = model_rows[name]
                top1 = str(r.get("top1_candidate", "")).strip()
                if top1:
                    top1_counts[top1] += 1
                for pos, lane in enumerate(split(r.get("top4_candidates"))):
                    rank_points[lane] += 4 - pos
            if not rank_points:
                continue
            points = sorted(rank_points.values(), reverse=True)
            gap = points[0] - points[1] if len(points) > 1 else 0
            axis_agreement = 0
            overlaps = []
            for threshold in (1, 3, 5):
                mean = model_rows[f"base_plus_hier_t{threshold}_mean"]
                combined = model_rows[f"base_plus_hier_t{threshold}_combined"]
                axis_agreement += int(mean.get("top1_candidate") == combined.get("top1_candidate"))
                overlaps.append(len(set(split(mean.get("top4_candidates"))) &
                                    set(split(combined.get("top4_candidates")))) / 4)
            features = {
                "top1_consensus": max(top1_counts.values(), default=0),
                "consensus_rank_gap": gap,
                "st_axis_agreement": axis_agreement,
                "st_top4_stability": round(sum(overlaps) / len(overlaps), 4),
            }
            actual = current.get("winning_combination", "")
            payout = current.get("payout_yen", "")
            all_tickets = set(main + backup)
            item = {
                "date": current["date"], "stadium_number": current["stadium_number"],
                "race_number": current["race_number"], "variant": variant,
                "winning_combination": actual, "payout_yen": payout,
                "hit": int(actual in all_tickets),
                "main_hit": int(actual in set(main)),
                "backup_hit": int(actual in set(backup)),
                **features,
            }
            race_rows.append(item)

        if not race_rows:
            raise SystemExit(f"No paired races for {variant}")
        summaries[variant] = {
            "paired_races": len(race_rows),
            "filters": {},
        }
        for filter_name in FILTERS:
            chosen = [r for r in race_rows if selected(filter_name, r)]
            metrics = summarize(chosen)
            metrics["coverage_percent"] = round(100 * len(chosen) / len(race_rows), 2)
            metrics["skipped_races"] = len(race_rows) - len(chosen)
            summaries[variant]["filters"][filter_name] = metrics
            for r in race_rows:
                output.append({
                    **r,
                    "filter": filter_name,
                    "selected_for_bet": int(selected(filter_name, r)),
                    "all_six_tickets_unique": 1,
                })

    paired_counts = {v["paired_races"] for v in summaries.values()}
    if len(paired_counts) != 1:
        raise SystemExit("Variants do not share a common paired race set")
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_race_selection_features": True,
        "outcomes_used_only_for_evaluation": True,
        "same_race_set_per_variant": True,
        "paired_races": next(iter(paired_counts)),
        "fixed_budget": "3 main + 3 backup, 100 yen each; hypothetical only; skipped races stake 0",
        "feature_definitions": {
            "top1_consensus": "Maximum number of seven pre-race model variants agreeing on the same top1 lane.",
            "consensus_rank_gap": "Difference between first and second lane rank-points; each model top4 contributes 4,3,2,1.",
            "st_axis_agreement": "Number of matching top1 lanes across three pre-race ST mean/combined pairs.",
            "st_top4_stability": "Mean top4 overlap ratio across those three ST mean/combined pairs.",
        },
        "filter_definitions": {
            "all_races": "Bet every paired race; reference baseline.",
            "consensus_ge4": "Bet only when at least 4 of 7 model variants agree on top1.",
            "consensus_ge5": "Bet only when at least 5 of 7 model variants agree on top1.",
            "consensus_ge6": "Bet only when at least 6 of 7 model variants agree on top1.",
            "st_axis_agreement_ge2": "Bet only when at least 2 of 3 ST mean/combined pairs agree on top1.",
            "st_top4_stability_ge_half": "Bet only when average top4 overlap across ST pairs is at least 0.5.",
            "consensus5_and_stable": "Bet only when top1 consensus >=5 and ST axis agreement >=2.",
            "consensus5_and_rank_gap3": "Bet only when top1 consensus >=5 and consensus rank gap >=3.",
        },
        "variants": summaries,
        "interpretation_rules": [
            "A filter with fewer than 100 selected races is exploratory only.",
            "A high ROI on a small subset is not sufficient evidence of an edge.",
            "Thresholds are predeclared diagnostics, not tuned against payout outcomes.",
            "Retrospective results require chronological forward-only validation before production consideration.",
        ],
        "caveats": [
            "Historical paired backtest; not a future return guarantee.",
            "All bet/pass features use pre-race model outputs only; results and payouts are evaluation-only.",
            "Model agreement is a proxy, not a calibrated win probability.",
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
