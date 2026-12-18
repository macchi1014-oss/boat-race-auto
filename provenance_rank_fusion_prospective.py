#!/usr/bin/env python3
"""Prospective monitor for the frozen provenance/sample-count t5 rank-fusion rule.

Research-only. Reads the existing paired hierarchical-ST and feature CSVs.
Only dates strictly after the frozen cutoff are evaluated; historical rows are
never used to tune the rule. No production prediction files are modified.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

COMBO = Path("data/second_gen_hierarchical_st_combo.csv")
FEATURES = Path("data/second_gen_hierarchical_st_features.csv")
OUTPUT = Path("data/provenance_rank_fusion_prospective.json")
CUTOFF = "2026-12-18"
T5_VARIANT = "base_plus_hier_t5_combined"
BASE_VARIANT = "base_only"
K = 3.0
MAX_T5_WEIGHT = 0.75
TICKETS = 6
STAKE_PER_RACE = 600


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def race_key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def ticket_list(row):
    return [x for x in (row.get("main_candidates", "") + ";" +
                        row.get("backup_candidates", "")).split(";") if x]


def entrant_weight(row):
    source = row.get("t5_source", "")
    try:
        n = max(0.0, float(row.get("t5_samples") or 0))
    except (TypeError, ValueError):
        n = 0.0
    if source == "population":
        return MAX_T5_WEIGHT
    return MAX_T5_WEIGHT * n / (n + K) if n + K else 0.0


def metrics(rows):
    n = len(rows)
    if not n:
        return {"races": 0, "hit_percent": None, "roi_percent": None,
                "profit_yen": 0, "investment_yen": 0, "return_yen": 0}
    hits = sum(x["hit"] for x in rows)
    returned = sum(x["payout"] for x in rows if x["hit"])
    invested = n * STAKE_PER_RACE
    return {
        "races": n,
        "hit_percent": round(100 * hits / n, 2),
        "roi_percent": round(100 * returned / invested, 2),
        "profit_yen": returned - invested,
        "investment_yen": invested,
        "return_yen": returned,
    }


def main():
    combo_rows = read_csv(COMBO)
    feature_rows = read_csv(FEATURES)
    features = defaultdict(list)
    for row in feature_rows:
        features[race_key(row)].append(row)

    grouped = defaultdict(dict)
    duplicate_variants = set()
    for row in combo_rows:
        if row.get("date", "") <= CUTOFF:
            continue
        if row.get("variant") in (BASE_VARIANT, T5_VARIANT):
            key = race_key(row)
            if row["variant"] in grouped[key]:
                duplicate_variants.add(key)
            grouped[key][row["variant"]] = row

    evaluated = []
    excluded = defaultdict(int)
    daily = defaultdict(list)
    for key, variants in sorted(grouped.items()):
        if key in duplicate_variants:
            excluded["duplicate_paired_variant"] += 1
            continue
        base = variants.get(BASE_VARIANT)
        t5 = variants.get(T5_VARIANT)
        if not base or not t5:
            excluded["missing_paired_variant"] += 1
            continue
        if not base.get("payout_yen") or not t5.get("payout_yen"):
            excluded["missing_settlement"] += 1
            continue
        if (base.get("winning_combination") != t5.get("winning_combination")
                or base.get("payout_yen") != t5.get("payout_yen")):
            excluded["paired_result_mismatch"] += 1
            continue
        entrants = features.get(key, [])
        if len(entrants) != 6:
            excluded["feature_rows_not_six"] += 1
            continue
        if len({x.get("racer_number", "") for x in entrants}) != 6:
            excluded["feature_racers_not_unique"] += 1
            continue
        allowed_sources = {"population", "racer_all", "racer_course_all_venues", "racer_venue_course"}
        if any(x.get("t5_source") not in allowed_sources for x in entrants):
            excluded["unknown_feature_source"] += 1
            continue
        try:
            samples = [float(x.get("t5_samples") or 0) for x in entrants]
        except (TypeError, ValueError):
            excluded["invalid_feature_sample_count"] += 1
            continue
        if any(not math.isfinite(n) or n < 0 for n in samples):
            excluded["invalid_feature_sample_count"] += 1
            continue
        if any(x.get("feature_cutoff_rule") != "strictly_before_target_date"
               for x in entrants):
            excluded["feature_temporal_rule_unverified"] += 1
            continue

        base_tickets = ticket_list(base)
        t5_tickets = ticket_list(t5)
        if (len(base_tickets) != TICKETS or len(t5_tickets) != TICKETS
                or len(set(base_tickets)) != TICKETS or len(set(t5_tickets)) != TICKETS):
            excluded["ticket_count_not_six"] += 1
            continue
        weight = sum(entrant_weight(x) for x in entrants) / 6.0
        union = list(dict.fromkeys(base_tickets + t5_tickets))
        ranked = sorted(
            union,
            key=lambda ticket: (
                -((1.0 - weight) * (1.0 / (base_tickets.index(ticket) + 1)
                                    if ticket in base_tickets else 0.0)
                  + weight * (1.0 / (t5_tickets.index(ticket) + 1)
                              if ticket in t5_tickets else 0.0)),
                ticket,
            ),
        )[:TICKETS]
        winning = base["winning_combination"]
        payout = int(float(base["payout_yen"]))
        record = {
            "date": key[0], "hit": winning in ranked,
            "base_hit": winning in base_tickets,
            "t5_hit": winning in t5_tickets,
            "payout": payout, "t5_weight": round(weight, 4),
            "t5_source_mix": sorted({x.get("t5_source", "") for x in entrants}),
        }
        evaluated.append(record)
        daily[key[0]].append(record)

    result = {
        "research_only": True,
        "production_changed": False,
        "frozen_after_date": CUTOFF,
        "rule": {
            "per_entrant_weight": "population => 0.75; otherwise 0.75*n/(n+3)",
            "race_weight": "mean of six entrant weights",
            "fusion": "weighted reciprocal rank of base and t5-combined six-ticket lists; keep top six",
            "stake_yen_per_race": STAKE_PER_RACE,
        },
        "status": "awaiting_future_dates" if not evaluated else "prospective_results_available",
        "evaluated_through": max((x["date"] for x in evaluated), default=None),
        "overall": {
            "adaptive": metrics(evaluated),
            "base": metrics([dict(x, hit=x["base_hit"]) for x in evaluated]),
            "t5": metrics([dict(x, hit=x["t5_hit"]) for x in evaluated]),
        },
        "daily": {date: {
            "adaptive": metrics(rows),
            "base": metrics([dict(x, hit=x["base_hit"]) for x in rows]),
            "t5": metrics([dict(x, hit=x["t5_hit"]) for x in rows]),
        } for date, rows in sorted(daily.items())},
        "excluded": dict(excluded),
        "evaluated_races": len(evaluated),
        "note": "The rule is frozen; do not tune K or weights using these prospective outcomes.",
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
