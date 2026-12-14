#!/usr/bin/env python3
"""Research-only replay of course-ST correction multipliers.

Uses only frozen pre-race lane scores stored by course_st_live_shadow.py.
Does not modify live predictions or production scoring.
"""
import csv
import json
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import adaptive_profile_shadow as model

DATA = Path("data")
SOURCE = DATA / "course_st_live_shadow_evaluation.csv"
OUT_CSV = DATA / "course_st_multiplier_research.csv"
OUT_JSON = DATA / "course_st_multiplier_research.json"
MULTIPLIERS = (0.0, 0.5, 0.75, 1.0, 1.25)


def parse_lane_values(value):
    out = {}
    for item in (value or "").split(";"):
        if not item.strip() or ":" not in item:
            continue
        lane, raw = item.split(":", 1)
        try:
            number = float(raw)
        except ValueError:
            continue
        if lane.strip() in {"1", "2", "3", "4", "5", "6"}:
            out[lane.strip()] = number
    return out


def read_rows():
    if not SOURCE.exists():
        raise SystemExit(f"Missing source file: {SOURCE}")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def make_tickets(base, adjustment, st_points, multiplier):
    scores = {
        lane: base[lane] + adjustment.get(lane, 0.0) + multiplier * st_points.get(lane, 0.0)
        for lane in map(str, range(1, 7))
    }
    return model.make_six_tickets(scores)


def summarize(rows, hit_key):
    n = len(rows)
    if not n:
        return {"races": 0, "hits": 0, "hit_rate_percent": None,
                "stake_yen": 0, "return_yen": 0, "profit_yen": 0,
                "roi_percent": None}
    hits = sum(int(r[hit_key]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[hit_key]))
    stake = n * 600
    return {
        "races": n, "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2),
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2),
    }


def evaluate(rows, family, multiplier, active_filter=None, drop_top=0):
    eligible = []
    for row in rows:
        try:
            active = int(row.get("course_st_active_boats") or 0)
            payout = int(float(row.get("payout_yen") or 0))
            winning = row.get("winning_combination", "").strip()
        except (TypeError, ValueError):
            continue
        if not winning or payout < 0:
            continue
        if active_filter is not None and active != active_filter:
            continue
        base = parse_lane_values(row.get("base_scores_by_lane"))
        if len(base) != 6:
            continue
        if family == "raw":
            st = parse_lane_values(row.get("raw_st_points_by_lane"))
            adjustment = {}
        elif family == "profile_raw":
            st = parse_lane_values(row.get("raw_st_points_by_lane"))
            adjustment = parse_lane_values(row.get("profile_adjustments_by_lane"))
        elif family == "shrunk":
            st = parse_lane_values(row.get("shrunk_st_points_by_lane"))
            adjustment = {}
        else:  # profile_shrunk
            st = parse_lane_values(row.get("shrunk_st_points_by_lane"))
            adjustment = parse_lane_values(row.get("profile_adjustments_by_lane"))
        if len(st) != 6:
            continue
        main, backup = make_tickets(base, adjustment, st, multiplier)
        tickets = main + backup
        if len(main) != 3 or len(backup) != 3 or len(set(tickets)) != 6:
            continue
        hit = int(winning in set(tickets))
        slot = next((i + 1 for i, ticket in enumerate(tickets) if ticket == winning), 0)
        eligible.append({
            "date": row["date"], "stadium_number": row["stadium_number"],
            "race_number": row["race_number"], "payout_yen": payout,
            "hit": hit, "slot": slot,
            "main_hits": int(winning in set(main)),
            "backup_hits": int(winning in set(backup)),
        })
    if drop_top and eligible:
        excluded = set(id(x) for x in sorted(eligible, key=lambda x: x["payout_yen"], reverse=True)[:drop_top])
        eligible = [x for x in eligible if id(x) not in excluded]
    metrics = summarize(eligible, "hit")
    metrics["main_hits"] = sum(x["main_hits"] for x in eligible)
    metrics["backup_hits"] = sum(x["backup_hits"] for x in eligible)
    metrics["slot_hits"] = {
        f"ticket_{i}": sum(x["slot"] == i for x in eligible) for i in range(1, 7)
    }
    return metrics


def main():
    source_rows = read_rows()
    # A row is eligible only when its frozen score components and settlement exist.
    eligible = [r for r in source_rows if r.get("base_scores_by_lane")
                and r.get("winning_combination") and r.get("payout_yen") not in ("", None)]
    if not eligible:
        summary = {
            "research_only": True,
            "status": "waiting_for_new_shadow_rows",
            "eligible_settled_races": 0,
            "required_fields": ["base_scores_by_lane", "raw_st_points_by_lane",
                               "shrunk_st_points_by_lane"],
            "note": "Historical rows cannot be multiplier-replayed because lane-level scores were not stored before this update."
        }
        OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(summary, ensure_ascii=False))
        return

    output = []
    for family in ("raw", "profile_raw", "shrunk", "profile_shrunk"):
        for multiplier in MULTIPLIERS:
            for active in (None, 5, 6):
                metrics = evaluate(eligible, family, multiplier, active_filter=active)
                output.append({
                    "family": family, "multiplier": multiplier,
                    "active_boats": "all" if active is None else active,
                    **metrics,
                    "roi_ex_top1": evaluate(eligible, family, multiplier, active, 1)["roi_percent"],
                    "roi_ex_top2": evaluate(eligible, family, multiplier, active, 2)["roi_percent"],
                })

    dates = sorted({r["date"] for r in eligible})
    split_at = max(1, min(len(dates) - 1, int(len(dates) * 0.70))) if len(dates) > 1 else len(dates)
    train_dates, test_dates = set(dates[:split_at]), set(dates[split_at:])
    holdout = []
    for family in ("raw", "profile_raw", "shrunk", "profile_shrunk"):
        for multiplier in MULTIPLIERS:
            subset = [r for r in eligible if r["date"] in test_dates]
            for active in (None, 5, 6):
                metrics = evaluate(subset, family, multiplier, active_filter=active)
                metrics["roi_ex_top1"] = evaluate(
                    subset, family, multiplier, active_filter=active, drop_top=1
                )["roi_percent"]
                metrics["roi_ex_top2"] = evaluate(
                    subset, family, multiplier, active_filter=active, drop_top=2
                )["roi_percent"]
                holdout.append({
                    "family": family, "multiplier": multiplier,
                    "active_boats": "all" if active is None else active,
                    "period": "chronological_last_30_percent_dates",
                    **metrics,
                })

    fields = sorted({key for row in output for key in row})
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "eligible_settled_races": len(eligible),
        "date_range": [min(dates), max(dates)],
        "train_date_count": len(train_dates),
        "holdout_date_count": len(test_dates),
        "multipliers": list(MULTIPLIERS),
        "overall_and_active_boat_comparisons": output,
        "chronological_holdout": holdout,
        "method": "Same settled race cohort and six tickets x 100 yen per race; top-1/top-2 payout sensitivity shown separately. Multiplier is applied to frozen ST rank points only.",
        "warning": "Do not select a multiplier from overall ROI alone; require holdout improvement in hit rate and payout robustness."
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "eligible_settled_races": len(eligible),
        "date_range": summary["date_range"],
        "csv": str(OUT_CSV), "json": str(OUT_JSON),
        "holdout_dates": len(test_dates),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
