#!/usr/bin/env python3
"""Evaluate the frozen forward lock only after results have settled."""
import csv
import json
from collections import defaultdict
from pathlib import Path

DATA = Path("data")
START_DATE = "2026-12-20"
HISTORY = DATA / "official_beforeinfo_12_20_shadow_history.csv"
CANDIDATES = DATA / "fixed_axis_pair_forward_lock.csv"
REPORT = DATA / "fixed_axis_pair_forward_evaluation.json"


def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def key(row):
    return (row.get("date", ""), row.get("stadium_number", ""),
            row.get("race_number", ""), row.get("snapshot_at", ""))


def summarize(rows, prefix):
    n = len(rows)
    hits = sum(row[prefix + "_hit"] for row in rows)
    returned = sum(row[prefix + "_return"] for row in rows)
    stake = n * 600
    return {
        "races": n, "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 3) if n else None,
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 3) if stake else None,
    }


def main():
    candidate_groups = defaultdict(list)
    for row in read_csv(CANDIDATES):
        if row.get("date", "") >= START_DATE:
            candidate_groups[key(row)].append(row)

    history = {}
    for row in read_csv(HISTORY):
        if row.get("date", "") >= START_DATE:
            history[key(row)] = row

    paired = []
    malformed = 0
    for event_key, group in candidate_groups.items():
        if len(group) != 20:
            malformed += 1
            continue
        event = history.get(event_key)
        if not event:
            continue
        winning = str(event.get("winning_combination") or "")
        payout = event.get("payout_yen")
        if not winning or payout in (None, ""):
            continue
        try:
            payout = int(float(payout))
        except (TypeError, ValueError):
            continue
        top_six = [r["conditional_ticket"] for r in
                   sorted(group, key=lambda x: int(x["pair_rank"]))[:6]]
        baseline = ([x for x in (event.get("baseline_main_candidates") or "").split(";") if x]
                    + [x for x in (event.get("baseline_backup_candidates") or "").split(";") if x])
        if len(top_six) != 6 or len(set(top_six)) != 6 or len(baseline) != 6 or len(set(baseline)) != 6:
            continue
        paired.append({
            "date": event_key[0],
            "candidate_hit": winning in top_six,
            "baseline_hit": winning in baseline,
            "candidate_return": payout if winning in top_six else 0,
            "baseline_return": payout if winning in baseline else 0,
            "payout": payout,
        })

    by_date = defaultdict(list)
    for row in paired:
        by_date[row["date"]].append(row)
    daily = {}
    for date, rows in sorted(by_date.items()):
        daily[date] = {
            "races": len(rows),
            "candidate_hits": sum(r["candidate_hit"] for r in rows),
            "baseline_hits": sum(r["baseline_hit"] for r in rows),
            "candidate_return_yen": sum(r["candidate_return"] for r in rows),
            "baseline_return_yen": sum(r["baseline_return"] for r in rows),
        }

    candidate_summary = summarize(paired, "candidate")
    baseline_summary = summarize(paired, "baseline")
    dates = len(by_date)
    report = {
        "research_only": True,
        "live_logic_changed": False,
        "forward_start_date": START_DATE,
        "policy": "Frozen fixed baseline main axis + top six conditional ordered second/third pairs; six tickets x ¥100 per settled race.",
        "outcomes_used_only_for_evaluation": True,
        "candidate_policy": candidate_summary,
        "contemporaneous_baseline": baseline_summary,
        "paired_deltas": {
            "hit_rate_percentage_points": round(candidate_summary["hit_rate_percent"] - baseline_summary["hit_rate_percent"], 3) if paired else None,
            "roi_percentage_points": round(candidate_summary["roi_percent"] - baseline_summary["roi_percent"], 3) if paired else None,
            "profit_yen": candidate_summary["profit_yen"] - baseline_summary["profit_yen"],
        },
        "candidate_only_hits": sum(r["candidate_hit"] and not r["baseline_hit"] for r in paired),
        "baseline_only_hits": sum(r["baseline_hit"] and not r["candidate_hit"] for r in paired),
        "both_hit": sum(r["candidate_hit"] and r["baseline_hit"] for r in paired),
        "neither_hit": sum(not r["candidate_hit"] and not r["baseline_hit"] for r in paired),
        "largest_candidate_only_payout_yen": max((r["payout"] for r in paired if r["candidate_hit"] and not r["baseline_hit"]), default=0),
        "candidate_return_capped_10000_yen": sum(min(r["candidate_return"], 10000) for r in paired),
        "baseline_return_capped_10000_yen": sum(min(r["baseline_return"], 10000) for r in paired),
        "counts": {
            "forward_candidate_events": len(candidate_groups),
            "settled_paired_races": len(paired),
            "settled_dates": dates,
            "malformed_candidate_events": malformed,
            "target_races": 300,
            "target_dates": 15,
            "lock_complete": len(paired) >= 300 and dates >= 15,
        },
        "by_date": daily,
        "deployment_decision": "NOT_ELIGIBLE_BEFORE_LOCK_COMPLETE",
        "limitations": [
            "This is a hypothetical shadow evaluation, not actual wagers.",
            "The forward lock starts 2026-12-20 and does not include the retrospective 2026-12-08 to 2026-12-19 cohort.",
            "No policy tuning or pair-count changes are permitted during the lock.",
            "Do not deploy even after the sample threshold unless hit rate, ROI, and payout concentration are reviewed together."
        ],
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], ensure_ascii=False))
    print(json.dumps({"candidate": candidate_summary, "baseline": baseline_summary,
                      "deltas": report["paired_deltas"]}, ensure_ascii=False))
    if malformed:
        raise SystemExit("Malformed forward candidate events found")


if __name__ == "__main__":
    main()
