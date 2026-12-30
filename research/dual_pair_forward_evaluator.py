#!/usr/bin/env python3
"""Aggregate-only evaluator for frozen same-input rank-vs-PL prospective pairs.

Research branch only. Reads create-once dual_prediction_pairs_*.jsonl files and
settled race_results.csv. The report intentionally contains aggregate metrics,
not per-race winning tickets, outcomes, or payout rows.
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

KEYS = ("date", "stadium_number", "race_number")
CAPS = (5000, 10000, 20000)


def key(row):
    return tuple(str(row.get(k, "")).strip() for k in KEYS)


def tickets(main, backup, label):
    a = [x.strip() for x in str(main or "").split(";") if x.strip()]
    b = [x.strip() for x in str(backup or "").split(";") if x.strip()]
    all_t = a + b
    if len(a) != 3 or len(b) != 3 or len(set(all_t)) != 6:
        raise ValueError(f"{label}: expected 3+3 distinct tickets")
    for item in all_t:
        p = item.split("-")
        if len(p) != 3 or any(not x.isdigit() or not 1 <= int(x) <= 6 for x in p) or len(set(p)) != 3:
            raise ValueError(f"{label}: invalid trifecta ticket")
    return set(all_t)


def read_results(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for row in rows:
        k = key(row)
        if not all(k):
            continue
        if k in out:
            raise ValueError("duplicate settled-result race key")
        if not row.get("winning_combination"):
            continue
        out[k] = (row["winning_combination"].strip(), max(0, int(float(row.get("payout_yen") or 0))))
    return out


def metric(records, model, cap=None):
    n = len(records)
    hits = sum(x[model]["hit"] for x in records)
    returned = sum(min(x[model]["payout"], cap) if cap is not None and x[model]["hit"] else
                   x[model]["payout"] if x[model]["hit"] else 0 for x in records)
    stake = n * 600
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2) if n else 0.0,
        "stake_yen": stake,
        "return_yen": returned,
        "net_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if stake else 0.0,
    }


def evaluate(data_dir):
    results = read_results(data_dir / "race_results.csv")
    frozen = {}
    total_pair_rows = 0
    for path in sorted(data_dir.glob("dual_prediction_pairs_*.jsonl")):
        with path.open(encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                if not line.strip():
                    continue
                total_pair_rows += 1
                row = json.loads(line)
                k = key(row)
                if not all(k):
                    raise ValueError(f"missing race key in {path.name}:{line_no}")
                if k in frozen:
                    raise ValueError("duplicate frozen paired race key")
                if row.get("same_frozen_input_for_both_models") is not True:
                    raise ValueError("pair does not certify same frozen model input")
                if row.get("research_only") is not True:
                    raise ValueError("pair missing research-only marker")
                if not 12 <= float(row.get("capture_minutes_before_deadline", -1)) <= 20:
                    raise ValueError("pair outside the fixed 12-20 minute window")
                rank = tickets(row.get("rank_main_candidates"), row.get("rank_backup_candidates"), "rank")
                pl = tickets(row.get("pl_main_candidates"), row.get("pl_backup_candidates"), "PL")
                frozen[k] = {
                    "date": k[0],
                    "course_known_count": int(row.get("course_known_count", -1)),
                    "rank_tickets": rank,
                    "pl_tickets": pl,
                }

    paired = []
    for k, row in frozen.items():
        if k not in results:
            continue
        winning, payout = results[k]
        paired.append({
            "date": row["date"],
            "course_known_count": row["course_known_count"],
            "rank": {"hit": winning in row["rank_tickets"], "payout": payout},
            "pl": {"hit": winning in row["pl_tickets"], "payout": payout},
            "current_selector": {
                "hit": winning in (row["pl_tickets"] if row["course_known_count"] in (0, 6) else row["rank_tickets"]),
                "payout": payout,
            },
        })

    if any(x["course_known_count"] not in range(7) for x in paired):
        raise ValueError("invalid course-known count")

    report = {
        "scope": "research-only frozen paired predictions; exact race-key settlement join",
        "capture_window_minutes": [12, 20],
        "total_frozen_pair_rows": total_pair_rows,
        "unique_frozen_races": len(frozen),
        "settled_matched_races": len(paired),
        "pending_unsettled_races": len(frozen) - len(paired),
        "accounting": "6 unique tickets per model; 100 yen per ticket; 600 yen per race; one payout maximum",
        "current_selector_rule": "Use PL when course_known_count is 0 or 6; otherwise use rank_points (1-5). Mirrors main.py shadow selection.",
        "raw": {
            "rank_points": metric(paired, "rank"),
            "pl_probability": metric(paired, "pl"),
            "current_main_selector": metric(paired, "current_selector"),
        },
        "payout_cap_sensitivity": {
            str(cap): {
                "rank_points": metric(paired, "rank", cap),
                "pl_probability": metric(paired, "pl", cap),
                "current_main_selector": metric(paired, "current_selector", cap),
            } for cap in CAPS
        },
        "paired_hit_outcomes": {
            "pl_only": sum(x["pl"]["hit"] and not x["rank"]["hit"] for x in paired),
            "rank_only": sum(x["rank"]["hit"] and not x["pl"]["hit"] for x in paired),
            "both": sum(x["rank"]["hit"] and x["pl"]["hit"] for x in paired),
            "neither": sum(not x["rank"]["hit"] and not x["pl"]["hit"] for x in paired),
        },
        "current_selector_vs_rank": {
            "selector_only": sum(x["current_selector"]["hit"] and not x["rank"]["hit"] for x in paired),
            "rank_only": sum(x["rank"]["hit"] and not x["current_selector"]["hit"] for x in paired),
            "both": sum(x["rank"]["hit"] and x["current_selector"]["hit"] for x in paired),
            "neither": sum(not x["rank"]["hit"] and not x["current_selector"]["hit"] for x in paired),
        },
        "course_known_strata": {},
        "by_date": {},
        "inference_note": "Do not infer stable ROI from one date. Prefer at least 8 independent settled dates; report date-block uncertainty before adoption.",
    }

    for count in range(7):
        subset = [x for x in paired if x["course_known_count"] == count]
        if subset:
            report["course_known_strata"][str(count)] = {
                "rank_points": metric(subset, "rank"),
                "pl_probability": metric(subset, "pl"),
                "current_main_selector": metric(subset, "current_selector"),
            }
    for date in sorted({x["date"] for x in paired}):
        subset = [x for x in paired if x["date"] == date]
        report["by_date"][date] = {
            "rank_points": metric(subset, "rank"),
            "pl_probability": metric(subset, "pl"),
            "current_main_selector": metric(subset, "current_selector"),
        }
    return report


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--output", default="data/dual_pair_forward_evaluation.json")
    args = parser.parse_args()
    report = evaluate(Path(args.data_dir))
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "total_frozen_pair_rows", "unique_frozen_races", "settled_matched_races",
        "pending_unsettled_races", "raw", "payout_cap_sensitivity",
        "paired_hit_outcomes", "current_selector_vs_rank", "course_known_strata", "by_date",
    )}, ensure_ascii=False, indent=2))
    print(f"Aggregate report: {out}")


if __name__ == "__main__":
    main()

# Evaluator changes are deliberately restricted to aggregate-only reporting.
