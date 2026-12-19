#!/usr/bin/env python3
"""Prospective, research-only lock for the frozen raw course-ST x1.25 policy.

Candidate: exactly five usable course-specific ST estimates, raw ST rank points
multiplied by 1.25, added to the saved baseline lane scores. Six tickets are
generated with the existing shadow helper. This file never reads results while
creating or extending the immutable candidate ledger.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

import adaptive_profile_shadow as model

DATA = Path("data")
SOURCE = DATA / "course_st_live_shadow.csv"
LOCK = DATA / "course_st_multiplier_forward_lock.csv"
SCORED = DATA / "course_st_multiplier_forward_scored.csv"
SUMMARY = DATA / "course_st_multiplier_forward.json"
START_DATE = "2026-12-20"
ACTIVE_BOATS = 5
MULTIPLIER = 1.25
TARGET_RACES = 300
TARGET_DATES = 15

LOCK_FIELDS = [
    "date", "stadium_number", "race_number", "source_generated_at",
    "source_closed_at", "course_st_active_boats", "multiplier",
    "baseline_main", "baseline_backup", "candidate_main", "candidate_backup",
    "base_scores_by_lane", "raw_st_points_by_lane",
]
SCORED_FIELDS = LOCK_FIELDS + [
    "winning_combination", "payout_yen", "baseline_hit", "candidate_hit",
    "candidate_only_hit", "baseline_only_hit",
]


def read_rows(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_rows(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def parse_lane_values(value):
    values = {}
    for item in (value or "").split(";"):
        if ":" not in item:
            continue
        lane, raw = item.split(":", 1)
        try:
            number = float(raw)
        except ValueError:
            continue
        lane = lane.strip()
        if lane in {"1", "2", "3", "4", "5", "6"}:
            values[lane] = number
    return values


def split_tickets(value):
    return [item.strip() for item in (value or "").split(";") if item.strip()]


def valid_six(main, backup):
    return len(main) == 3 and len(backup) == 3 and len(set(main + backup)) == 6


def parse_time(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
    except ValueError:
        return None


def make_candidate(row):
    base = parse_lane_values(row.get("base_scores_by_lane"))
    st = parse_lane_values(row.get("raw_st_points_by_lane"))
    if set(base) != set("123456") or set(st) != set("123456"):
        return None
    scores = {lane: base[lane] + MULTIPLIER * st[lane] for lane in "123456"}
    main, backup = model.make_six_tickets(scores)
    if not valid_six(main, backup):
        return None
    return main, backup


def lock_candidates():
    if not SOURCE.exists():
        raise SystemExit(f"Missing pre-race source ledger: {SOURCE}")
    source_rows = read_rows(SOURCE)
    existing = read_rows(LOCK)
    existing_by_key = {}
    for row in existing:
        key = (row["date"], row["stadium_number"], row["race_number"])
        if key in existing_by_key:
            raise SystemExit(f"Duplicate forward-lock key: {key}")
        existing_by_key[key] = row

    new_rows = []
    rejected = {
        "before_start_date": 0, "wrong_active_boat_count": 0,
        "missing_or_invalid_time": 0, "not_strictly_pre_deadline": 0,
        "invalid_baseline": 0, "missing_score_components": 0,
    }
    for source in source_rows:
        date = str(source.get("date", ""))
        if date < START_DATE:
            rejected["before_start_date"] += 1
            continue
        key = (date, str(source.get("stadium_number", "")),
               str(source.get("race_number", "")))
        if key in existing_by_key:
            continue
        try:
            active = int(source.get("course_st_active_boats") or 0)
        except ValueError:
            active = 0
        if active != ACTIVE_BOATS:
            rejected["wrong_active_boat_count"] += 1
            continue
        generated = parse_time(source.get("generated_at"))
        closed = parse_time(source.get("closed_at"))
        if generated is None or closed is None:
            rejected["missing_or_invalid_time"] += 1
            continue
        # Both timestamps are recorded in local JST without offsets in this ledger.
        if generated.tzinfo is None and closed.tzinfo is None:
            strictly_before = generated < closed
        else:
            if generated.tzinfo is None or closed.tzinfo is None:
                rejected["missing_or_invalid_time"] += 1
                continue
            strictly_before = generated < closed
        if not strictly_before:
            rejected["not_strictly_pre_deadline"] += 1
            continue
        baseline_main = split_tickets(source.get("baseline_main"))
        baseline_backup = split_tickets(source.get("baseline_backup"))
        if not valid_six(baseline_main, baseline_backup):
            rejected["invalid_baseline"] += 1
            continue
        candidate = make_candidate(source)
        if candidate is None:
            rejected["missing_score_components"] += 1
            continue
        candidate_main, candidate_backup = candidate
        row = {
            "date": date, "stadium_number": key[1], "race_number": key[2],
            "source_generated_at": source.get("generated_at", ""),
            "source_closed_at": source.get("closed_at", ""),
            "course_st_active_boats": active, "multiplier": MULTIPLIER,
            "baseline_main": ";".join(baseline_main),
            "baseline_backup": ";".join(baseline_backup),
            "candidate_main": ";".join(candidate_main),
            "candidate_backup": ";".join(candidate_backup),
            "base_scores_by_lane": source.get("base_scores_by_lane", ""),
            "raw_st_points_by_lane": source.get("raw_st_points_by_lane", ""),
        }
        new_rows.append(row)
        existing_by_key[key] = row

    combined = existing + new_rows
    combined.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    if new_rows or not LOCK.exists():
        write_rows(LOCK, LOCK_FIELDS, combined)
    return combined, len(new_rows), rejected


def evaluate_locked_candidates(locked):
    # Results are read only after the immutable pre-race candidate ledger is saved.
    result_map = {}
    for result in read_rows(DATA / "race_results.csv"):
        key = (str(result.get("date", "")), str(result.get("stadium_number", "")),
               str(result.get("race_number", "")))
        result_map[key] = result

    scored = []
    for row in locked:
        key = (row["date"], row["stadium_number"], row["race_number"])
        result = result_map.get(key)
        if not result:
            continue
        winning = str(result.get("winning_combination", "")).strip()
        try:
            payout = int(float(result.get("payout_yen") or 0))
        except (TypeError, ValueError):
            continue
        if not winning or payout < 0:
            continue
        baseline = set(split_tickets(row["baseline_main"]) + split_tickets(row["baseline_backup"]))
        candidate = set(split_tickets(row["candidate_main"]) + split_tickets(row["candidate_backup"]))
        if len(baseline) != 6 or len(candidate) != 6:
            raise SystemExit(f"Invalid frozen six-ticket set: {key}")
        baseline_hit = int(winning in baseline)
        candidate_hit = int(winning in candidate)
        scored.append({
            **row, "winning_combination": winning, "payout_yen": payout,
            "baseline_hit": baseline_hit, "candidate_hit": candidate_hit,
            "candidate_only_hit": int(candidate_hit and not baseline_hit),
            "baseline_only_hit": int(baseline_hit and not candidate_hit),
        })
    scored.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    write_rows(SCORED, SCORED_FIELDS, scored)

    def metrics(rows, prefix):
        n = len(rows)
        hits = sum(int(row[prefix + "_hit"]) for row in rows)
        returned = sum(int(row["payout_yen"]) for row in rows if int(row[prefix + "_hit"]))
        stake = n * 600
        return {
            "races": n, "hits": hits,
            "hit_rate_percent": round(100 * hits / n, 2) if n else None,
            "stake_yen": stake, "return_yen": returned,
            "profit_yen": returned - stake,
            "roi_percent": round(100 * returned / stake, 2) if n else None,
        }

    baseline = metrics(scored, "baseline")
    candidate = metrics(scored, "candidate")
    top_payout_keys = {
        (r["date"], r["stadium_number"], r["race_number"])
        for r in sorted(scored, key=lambda r: int(r["payout_yen"]), reverse=True)[:2]
    }
    robust_rows = [r for r in scored
                   if (r["date"], r["stadium_number"], r["race_number"]) not in top_payout_keys]
    by_date = {}
    for row in scored:
        bucket = by_date.setdefault(row["date"], {
            "races": 0, "baseline_hits": 0, "candidate_hits": 0,
            "candidate_only_hits": 0, "baseline_only_hits": 0,
            "baseline_return_yen": 0, "candidate_return_yen": 0,
        })
        bucket["races"] += 1
        bucket["baseline_hits"] += int(row["baseline_hit"])
        bucket["candidate_hits"] += int(row["candidate_hit"])
        bucket["candidate_only_hits"] += int(row["candidate_only_hit"])
        bucket["baseline_only_hits"] += int(row["baseline_only_hit"])
        if row["baseline_hit"]:
            bucket["baseline_return_yen"] += int(row["payout_yen"])
        if row["candidate_hit"]:
            bucket["candidate_return_yen"] += int(row["payout_yen"])

    dates = sorted({row["date"] for row in scored})
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "candidate_ledger_append_only": True,
        "candidate_generation_uses_results_or_payouts": False,
        "source_rows_require_pre_deadline_generation": True,
        "forward_start_date": START_DATE,
        "frozen_policy": {
            "active_course_st_boats_exactly": ACTIVE_BOATS,
            "feature": "raw course-specific ST rank points",
            "multiplier": MULTIPLIER,
            "tickets_per_variant": 6,
            "stake_per_ticket_yen": 100,
        },
        "target": {"eligible_paired_races": TARGET_RACES, "settled_dates": TARGET_DATES},
        "locked_candidate_races": len(locked),
        "new_locks_this_run": 0,
        "settled_paired_races": len(scored),
        "settled_dates": len(dates),
        "baseline": baseline,
        "candidate": candidate,
        "candidate_only_hits": sum(int(r["candidate_only_hit"]) for r in scored),
        "baseline_only_hits": sum(int(r["baseline_only_hit"]) for r in scored),
        "baseline_roi_ex_top2": metrics(robust_rows, "baseline")["roi_percent"],
        "candidate_roi_ex_top2": metrics(robust_rows, "candidate")["roi_percent"],
        "by_date": by_date,
        "status": "collecting" if len(scored) < TARGET_RACES or len(dates) < TARGET_DATES else "target_reached_review_required",
        "last_run_at": datetime.now().isoformat(timespec="seconds"),
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main():
    locked, new_count, rejected = lock_candidates()
    summary = evaluate_locked_candidates(locked)
    summary["new_locks_this_run"] = new_count
    summary["lock_rejections_this_run"] = rejected
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "locked_candidate_races": summary["locked_candidate_races"],
        "new_locks_this_run": new_count,
        "settled_paired_races": summary["settled_paired_races"],
        "settled_dates": summary["settled_dates"],
        "status": summary["status"],
        "production_logic_changed": False,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
