#!/usr/bin/env python3
"""Research-only test of diversifying backup tickets across first-place axes."""
import csv
import json
from collections import defaultdict
from itertools import permutations
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
CSV_OUT = Path("data/second_gen_ticket_diversification.csv")
JSON_OUT = Path("data/second_gen_ticket_diversification.json")
VARIANTS = [
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
]


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def stats(rows, ticket_field):
    n = len(rows)
    settled = [r for r in rows if r.get("payout_yen") not in ("", None)]
    hits = [r for r in rows if r["winning_combination"] in r[ticket_field]]
    main_hits = [r for r in rows if r["winning_combination"] in r["_main"]]
    backup_hits = [r for r in rows if r["winning_combination"] in r["_backup"]]
    high = [r for r in hits if r.get("payout_yen") not in ("", None)
            and int(r["payout_yen"]) >= 10000]
    stake = len(settled) * 600
    returned = sum(int(r["payout_yen"]) for r in hits if r.get("payout_yen") not in ("", None))
    return {
        "races": n, "settled_races": len(settled),
        "six_ticket_hits": len(hits),
        "six_ticket_hit_percent": round(100 * len(hits) / n, 2) if n else None,
        "main_hits": len(main_hits), "backup_hits": len(backup_hits),
        "high_payout_hits_10000_plus": len(high),
        "high_payout_return_yen": sum(int(r["payout_yen"]) for r in high),
        "assumed_stake_yen": stake, "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Missing input: {SOURCE}")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        source_rows = list(csv.DictReader(f))
    grouped = defaultdict(dict)
    for row in source_rows:
        if row.get("variant") in VARIANTS:
            grouped[(row["date"], row["stadium_number"], row["race_number"])][row["variant"]] = row

    output = []
    summaries = {}
    for variant in VARIANTS:
        base_rows, diversified_rows = [], []
        for race_key, variants in sorted(grouped.items()):
            row = variants.get(variant)
            if not row:
                continue
            main = split(row.get("main_candidates"))
            old_backup = split(row.get("backup_candidates"))
            top4 = split(row.get("top4_candidates"))
            if len(main) != 3 or len(old_backup) != 3 or len(top4) != 4:
                continue
            rank = {lane: i for i, lane in enumerate(top4)}
            ordered = sorted(
                ((3 * rank[a] + 2 * rank[b] + rank[c], a, b, c)
                 for a, b, c in permutations(top4, 3)),
                key=lambda x: (x[0], int(x[1]), int(x[2]), int(x[3]))
            )
            main_set = set(main)
            candidates = [x for x in ordered if "-".join(x[1:]) not in main_set]
            # First pass: take one backup ticket per distinct first-place axis.
            new_backup, used_axes = [], set()
            for item in candidates:
                combo = "-".join(item[1:])
                if item[1] in used_axes:
                    continue
                new_backup.append(combo)
                used_axes.add(item[1])
                if len(new_backup) == 3:
                    break
            # Fill any remaining slots by score while preserving six unique tickets.
            for item in candidates:
                combo = "-".join(item[1:])
                if combo not in new_backup:
                    new_backup.append(combo)
                if len(new_backup) == 3:
                    break
            if len(new_backup) != 3 or len(set(main + new_backup)) != 6:
                raise SystemExit(f"Ticket uniqueness/size failure: {race_key} {variant}")
            actual = row["winning_combination"]
            common = {
                "date": row["date"], "stadium_number": row["stadium_number"],
                "race_number": row["race_number"], "variant": variant,
                "winning_combination": actual, "payout_yen": row.get("payout_yen", ""),
                "_main": main, "_backup": old_backup,
            }
            base_rows.append({**common, "_tickets": set(main + old_backup)})
            diversified_rows.append({**common, "_backup": new_backup,
                                     "_tickets": set(main + new_backup)})
            output.append({
                "date": row["date"], "stadium_number": row["stadium_number"],
                "race_number": row["race_number"], "variant": variant,
                "winning_combination": actual, "payout_yen": row.get("payout_yen", ""),
                "baseline_main": ";".join(main), "baseline_backup": ";".join(old_backup),
                "diversified_main": ";".join(main), "diversified_backup": ";".join(new_backup),
                "baseline_hit": int(actual in set(main + old_backup)),
                "diversified_hit": int(actual in set(main + new_backup)),
                "baseline_backup_axes": len({x.split("-")[0] for x in old_backup}),
                "diversified_backup_axes": len({x.split("-")[0] for x in new_backup}),
                "all_six_unique": int(len(set(main + new_backup)) == 6),
            })
        if len(base_rows) != len(diversified_rows) or not base_rows:
            raise SystemExit(f"No paired races for {variant}")
        summaries[variant] = {
            "baseline": stats(base_rows, "_tickets"),
            "diversified": stats(diversified_rows, "_tickets"),
            "paired_races": len(base_rows),
            "delta_roi_points": round(
                stats(diversified_rows, "_tickets")["assumed_roi_percent"]
                - stats(base_rows, "_tickets")["assumed_roi_percent"], 2),
            "delta_hits": (stats(diversified_rows, "_tickets")["six_ticket_hits"]
                           - stats(base_rows, "_tickets")["six_ticket_hits"]),
            "mean_baseline_backup_first_axes": round(
                sum(len({x.split("-")[0] for x in r["_backup"]}) for r in base_rows) / len(base_rows), 3),
            "mean_diversified_backup_first_axes": round(
                sum(len({x.split("-")[0] for x in r["_backup"]}) for r in diversified_rows) / len(diversified_rows), 3),
        }

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_race_inputs": True,
        "same_race_set_per_pair": True,
        "ticket_budget": "3 main + 3 backup, 100 yen each; hypothetical only",
        "method": "Keep the baseline main three unchanged. Re-rank permutations within the same top-four candidates, then choose up to three backup tickets with distinct first-place axes, filling any remaining slots by score. All six tickets must be unique.",
        "paired_races": next(iter(summaries.values()))["paired_races"],
        "variants": summaries,
        "caveats": [
            "Retrospective paired comparison only; no claim of future profitability.",
            "Only first-place-axis diversity changes; candidate pool and main tickets stay fixed.",
            "This experiment uses the already-generated pre-race candidate rankings and does not read actual course, finish-position features, or post-race information to construct tickets.",
            "A higher hit rate does not imply a higher ROI; forward-only validation is required."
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
