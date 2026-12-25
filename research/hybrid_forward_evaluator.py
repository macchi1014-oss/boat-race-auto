"""Paired, leakage-safe evaluator for PL and PL-main/legacy-backup portfolios.

Inputs are three CSVs:
- probability predictions: main_candidates, backup_candidates
- legacy predictions: candidate_ranking_json (full ordered 24)
- settled results: winning_combination, payout_yen

Rows are joined by (date, stadium_number, race_number). No result field is used
to construct candidates. Both strategies pay exactly six 100-yen slots; a race
pays at most once even if duplicate slots exist.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from research.hybrid_candidate_policy import build_hybrid_portfolio

KEYS = ("date", "stadium_number", "race_number")
RANKING_SCHEMA = "legacy_rank_points_full24_v1"


def read_csv(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def key(row):
    return tuple(str(row.get(field, "")).strip() for field in KEYS)


def parse_tickets(value):
    if isinstance(value, list):
        tickets = [str(item).strip() for item in value if str(item).strip()]
    else:
        tickets = [item.strip() for item in str(value or "").split(";") if item.strip()]
    if len(tickets) != 3:
        raise ValueError("Each PL component must contain exactly three tickets")
    for ticket in tickets:
        parts = ticket.split("-")
        if len(parts) != 3 or any(not part.isdigit() or not 1 <= int(part) <= 6 for part in parts):
            raise ValueError("Invalid trifecta ticket: " + repr(ticket))
        if len(set(parts)) != 3:
            raise ValueError("Trifecta ticket repeats a lane: " + repr(ticket))
    return tickets


def index_rows(rows, label):
    indexed = {}
    duplicates = set()
    for row in rows:
        row_key = key(row)
        if row_key == ("", "", ""):
            continue
        if row_key in indexed:
            duplicates.add(row_key)
        indexed[row_key] = row
    if duplicates:
        example = sorted(duplicates)[0]
        raise ValueError("Duplicate " + label + " race keys: " + str(len(duplicates)) + "; example=" + repr(example))
    return indexed


def validate_ranking(ranking, schema_version):
    if schema_version != RANKING_SCHEMA:
        raise ValueError("unsupported legacy ranking schema: " + str(schema_version or "missing"))
    if not isinstance(ranking, list) or len(ranking) != 24:
        raise ValueError("legacy ranking must contain 24 rows")
    combinations = []
    ranks = []
    for item in ranking:
        if not isinstance(item, dict):
            raise ValueError("legacy ranking rows must be objects")
        combo = str(item.get("combination") or "")
        parts = combo.split("-")
        if len(parts) != 3 or any(not part.isdigit() or not 1 <= int(part) <= 6 for part in parts) or len(set(parts)) != 3:
            raise ValueError("invalid legacy ranking combination: " + repr(combo))
        combinations.append(combo)
        ranks.append(int(item.get("rank", 0)))
    if len(set(combinations)) != 24:
        raise ValueError("legacy ranking contains duplicate combinations")
    if sorted(ranks) != list(range(1, 25)):
        raise ValueError("legacy ranking ranks must be exactly 1..24")
    return ranking


def score(tickets, winning, payout, stake_per_slot=100):
    if len(tickets) != 6:
        raise ValueError("A portfolio must have exactly six ticket slots")
    hit = str(winning).strip() in set(tickets)
    stake = len(tickets) * stake_per_slot
    returned = max(0, int(float(payout or 0))) if hit else 0
    return {
        "hit": int(hit),
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
    }


def summarize(rows):
    races = len(rows)
    hits = sum(row["hit"] for row in rows)
    stake = sum(row["stake_yen"] for row in rows)
    returned = sum(row["return_yen"] for row in rows)
    return {
        "races": races,
        "hits": hits,
        "hit_rate_percent": round(hits / races * 100, 2) if races else 0.0,
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(returned / stake * 100, 2) if stake else 0.0,
    }


def evaluate(probability_rows, legacy_rows, result_rows):
    probability = index_rows(probability_rows, "probability prediction")
    legacy = index_rows(legacy_rows, "legacy prediction")
    results = index_rows(result_rows, "settled result")

    paired = []
    skipped = defaultdict(int)
    for race_key in sorted(set(probability) & set(legacy) & set(results)):
        p_row, l_row, result = probability[race_key], legacy[race_key], results[race_key]
        try:
            pl_main = parse_tickets(p_row.get("main_candidates"))
            pl_backup = parse_tickets(p_row.get("backup_candidates"))
            ranking = json.loads(l_row.get("candidate_ranking_json") or "[]")
            ranking = validate_ranking(ranking, l_row.get("candidate_ranking_schema_version"))
            winning = result.get("winning_combination", "")
            if not winning:
                raise ValueError("missing winning combination")
            payout = result.get("payout_yen", 0)
            hybrid = build_hybrid_portfolio(pl_main, ranking)
            a = score(pl_main + pl_backup, winning, payout)
            b = score(hybrid["all_candidates"], winning, payout)
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            skipped[str(exc)] += 1
            continue

        course_count = str(p_row.get("course_known_count", "") or "unknown")
        record = {
            "date": race_key[0],
            "stadium_number": race_key[1],
            "race_number": race_key[2],
            "course_known_count": course_count,
            "winning_combination": winning,
            "strategy_a_pl_main_pl_backup": a,
            "strategy_b_pl_main_legacy_backup_dedup": b,
            "hybrid_backup_candidates": ";".join(hybrid["backup_candidates"]),
            "hybrid_policy_version": hybrid["policy_version"],
        }
        paired.append(record)

    strategies = {
        "A_pl_main_plus_pl_backup": summarize([r["strategy_a_pl_main_pl_backup"] for r in paired]),
        "B_pl_main_plus_legacy_backup_dedup": summarize([r["strategy_b_pl_main_legacy_backup_dedup"] for r in paired]),
    }
    strata = {}
    for label, predicate in (
        ("complete_course_6", lambda r: r["course_known_count"] == "6"),
        ("partial_course_1_to_5", lambda r: r["course_known_count"] in {"1", "2", "3", "4", "5"}),
        ("unknown_course", lambda r: r["course_known_count"] == "unknown"),
    ):
        subset = [r for r in paired if predicate(r)]
        strata[label] = {
            "A": summarize([r["strategy_a_pl_main_pl_backup"] for r in subset]),
            "B": summarize([r["strategy_b_pl_main_legacy_backup_dedup"] for r in subset]),
        }
    return {
        "eligible_races": len(paired),
        "joined_races": len(set(probability) & set(legacy) & set(results)),
        "skipped_rows": dict(skipped),
        "accounting": "six slots x 100 yen; one payout maximum per race; no duplicate-weighted payout",
        "strategies": strategies,
        "course_strata": strata,
        "race_audit": paired,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probability-predictions", required=True)
    parser.add_argument("--legacy-predictions", required=True)
    parser.add_argument("--results", required=True)
    parser.add_argument("--output", required=True, help="JSON report path")
    args = parser.parse_args()

    report = evaluate(
        read_csv(args.probability_predictions),
        read_csv(args.legacy_predictions),
        read_csv(args.results),
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "eligible_races": report["eligible_races"],
        "strategies": report["strategies"],
        "course_strata": report["course_strata"],
        "skipped_rows": report["skipped_rows"],
        "output": str(output),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
