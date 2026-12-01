#!/usr/bin/env python3
"""Research-only split analysis of main/backup tickets and payout bands."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
OUTPUT = Path("data/second_gen_ticket_split_analysis.json")
CSV_OUTPUT = Path("data/second_gen_ticket_split_analysis.csv")
VARIANTS = [
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
]
BUCKETS = [
    ("low_0_2999", 0, 2999),
    ("mid_3000_9999", 3000, 9999),
    ("high_10000_plus", 10000, None),
]


def combos(value):
    return {x.strip() for x in (value or "").split(";") if x.strip()}


def bucket(payout):
    for name, lower, upper in BUCKETS:
        if payout >= lower and (upper is None or payout <= upper):
            return name
    return "unknown"


def metrics(rows):
    n = len(rows)
    if not n:
        return {"races": 0}
    main_hits = sum(x["main_hit"] for x in rows)
    backup_hits = sum(x["backup_hit"] for x in rows)
    either_hits = sum(x["either_hit"] for x in rows)
    payout_main = sum(x["payout"] for x in rows if x["main_hit"])
    payout_backup = sum(x["payout"] for x in rows if x["backup_hit"])
    payout_either = sum(x["payout"] for x in rows if x["either_hit"])
    stake_main = n * 300
    stake_backup = n * 300
    stake_both = n * 600
    return {
        "races": n,
        "main_hits": main_hits,
        "main_hit_percent": round(100 * main_hits / n, 2),
        "backup_hits": backup_hits,
        "backup_hit_percent": round(100 * backup_hits / n, 2),
        "either_hits": either_hits,
        "six_ticket_hit_percent": round(100 * either_hits / n, 2),
        "main_only_stake_yen": stake_main,
        "main_only_return_yen": payout_main,
        "main_only_roi_percent": round(100 * payout_main / stake_main, 2),
        "backup_only_stake_yen": stake_backup,
        "backup_only_return_yen": payout_backup,
        "backup_only_roi_percent": round(100 * payout_backup / stake_backup, 2),
        "combined_stake_yen": stake_both,
        "combined_return_yen": payout_either,
        "combined_roi_percent": round(100 * payout_either / stake_both, 2),
        "main_backup_overlap_hits": sum(x["main_hit"] and x["backup_hit"] for x in rows),
    }


def main():
    if not SOURCE.exists():
        raise SystemExit("Hierarchical ST combination CSV is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        source_rows = list(csv.DictReader(f))
    grouped = defaultdict(list)
    race_sets = {}
    for row in source_rows:
        variant = row.get("variant", "")
        if variant not in VARIANTS:
            continue
        payout_text = row.get("payout_yen", "")
        if payout_text == "":
            continue
        try:
            payout = int(float(payout_text))
        except (TypeError, ValueError):
            continue
        winning = row.get("winning_combination", "")
        main_hit = winning in combos(row.get("main_candidates"))
        backup_hit = winning in combos(row.get("backup_candidates"))
        item = {
            "date": row.get("date", ""),
            "stadium_number": row.get("stadium_number", ""),
            "race_number": row.get("race_number", ""),
            "variant": variant,
            "payout": payout,
            "payout_band": bucket(payout),
            "main_hit": main_hit,
            "backup_hit": backup_hit,
            "either_hit": main_hit or backup_hit,
        }
        grouped[variant].append(item)
        race_sets.setdefault(variant, set()).add(
            (item["date"], item["stadium_number"], item["race_number"])
        )

    if set(grouped) != set(VARIANTS):
        raise SystemExit("One or more expected variants are missing")
    reference = race_sets[VARIANTS[0]]
    if not reference or any(race_sets[v] != reference for v in VARIANTS):
        raise SystemExit("Variants do not share the same non-empty race set")

    summary = {}
    detail_rows = []
    for variant in VARIANTS:
        rows = grouped[variant]
        all_metrics = metrics(rows)
        by_band = {}
        for band_name, _, _ in BUCKETS:
            band_rows = [x for x in rows if x["payout_band"] == band_name]
            by_band[band_name] = metrics(band_rows)
            for strategy in ("main_only", "backup_only", "combined"):
                m = by_band[band_name]
                detail_rows.append({
                    "variant": variant,
                    "payout_band": band_name,
                    "strategy": strategy,
                    "races": m.get("races", 0),
                    "hits": m.get({
                        "main_only": "main_hits",
                        "backup_only": "backup_hits",
                        "combined": "either_hits",
                    }[strategy], 0),
                    "hit_percent": m.get({
                        "main_only": "main_hit_percent",
                        "backup_only": "backup_hit_percent",
                        "combined": "six_ticket_hit_percent",
                    }[strategy]),
                    "stake_yen": m.get({
                        "main_only": "main_only_stake_yen",
                        "backup_only": "backup_only_stake_yen",
                        "combined": "combined_stake_yen",
                    }[strategy], 0),
                    "return_yen": m.get({
                        "main_only": "main_only_return_yen",
                        "backup_only": "backup_only_return_yen",
                        "combined": "combined_return_yen",
                    }[strategy], 0),
                    "roi_percent": m.get({
                        "main_only": "main_only_roi_percent",
                        "backup_only": "backup_only_roi_percent",
                        "combined": "combined_roi_percent",
                    }[strategy]),
                })
        summary[variant] = {"overall": all_metrics, "payout_bands": by_band}

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "source": str(SOURCE),
        "paired_races": len(reference),
        "variants": summary,
        "payout_bands": {
            "low_0_2999": "0-2,999 yen",
            "mid_3000_9999": "3,000-9,999 yen",
            "high_10000_plus": "10,000 yen and above",
        },
        "stake_assumption": {
            "main_only": "3 tickets x 100 yen = 300 yen per race",
            "backup_only": "3 tickets x 100 yen = 300 yen per race",
            "combined": "6 tickets x 100 yen = 600 yen per race",
        },
        "caveats": [
            "Payout bands are defined by the actual winning trifecta payout, not predicted odds.",
            "ROI within a payout band includes every race in that band in the denominator, including misses.",
            "This is a retrospective descriptive split on the same seven-day sample, not a prospective ROI guarantee.",
            "No live prediction files or main.py are modified.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with CSV_OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
        fields = ["variant", "payout_band", "strategy", "races", "hits", "hit_percent", "stake_yen", "return_yen", "roi_percent"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(detail_rows)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
