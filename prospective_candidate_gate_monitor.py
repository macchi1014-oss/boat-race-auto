#!/usr/bin/env python3
"""Prospective, research-only monitor for the frozen late-snapshot gate."""
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

DATA = Path("data")
LOCK = DATA / "late_snapshot_candidate_gate_lock.json"
INPUT = DATA / "late_snapshot_feature_races.csv"
OUTPUT = DATA / "late_snapshot_candidate_gate_prospective.json"
OUTPUT_CSV = DATA / "late_snapshot_candidate_gate_prospective_races.csv"


def parse_time(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def as_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def eligible(row, lock):
    stamp = parse_time(row.get("snapshot_at"))
    locked_at = parse_time(lock["locked_at"])
    if stamp is None or locked_at is None or stamp < locked_at:
        return False
    if row.get("date", "") < lock["eligible_from_date"]:
        return False
    if row.get("baseline_source", "") not in lock["allowed_baseline_sources"]:
        return False
    mismatch = as_float(row.get("entry_course_mismatch_count"))
    if mismatch is None or mismatch < lock["eligibility"]["entry_course_mismatch_count_min"]:
        return False
    fastest = str(row.get("exhibition_best_lane", "")).strip()
    main_first = [x.strip() for x in str(row.get("baseline_main_first_lanes", "")).split(";") if x.strip()]
    if not fastest or len(main_first) != 3 or fastest in main_first:
        return False
    required = ("baseline_hit", "baseline_return", "limited1_hit", "limited1_return")
    return all(as_float(row.get(field)) is not None for field in required)


def summarize(rows, hit_key, return_key):
    n = len(rows)
    stake = n * 600
    hits = sum(int(as_float(row.get(hit_key)) or 0) for row in rows)
    returned = sum(as_float(row.get(return_key)) or 0.0 for row in rows)
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(hits / n * 100, 3) if n else None,
        "stake_yen": stake,
        "return_yen": round(returned, 2),
        "profit_yen": round(returned - stake, 2),
        "roi_percent": round(returned / stake * 100, 3) if stake else None,
    }


def evaluate(rows, lock):
    selected = [row for row in rows if eligible(row, lock)]
    deltas = [
        (as_float(row.get("limited1_return")) or 0.0) -
        (as_float(row.get("baseline_return")) or 0.0)
        for row in selected
    ]
    top5 = sum(sorted((value for value in deltas if value > 0), reverse=True)[:5])
    daily = {}
    for row, delta in zip(selected, deltas):
        daily[row.get("date", "")] = daily.get(row.get("date", ""), 0.0) + delta
    result_rows = []
    for row, delta in zip(selected, deltas):
        result_rows.append({
            "date": row.get("date", ""),
            "stadium_number": row.get("stadium_number", ""),
            "race_number": row.get("race_number", ""),
            "snapshot_at": row.get("snapshot_at", ""),
            "baseline_source": row.get("baseline_source", ""),
            "entry_course_mismatch_count": row.get("entry_course_mismatch_count", ""),
            "exhibition_best_lane": row.get("exhibition_best_lane", ""),
            "baseline_main_first_lanes": row.get("baseline_main_first_lanes", ""),
            "baseline_hit": row.get("baseline_hit", ""),
            "limited1_hit": row.get("limited1_hit", ""),
            "baseline_return": row.get("baseline_return", ""),
            "limited1_return": row.get("limited1_return", ""),
            "return_delta_yen": round(delta, 2),
        })
    report = {
        "schema_version": "late_snapshot_candidate_gate_prospective_v1",
        "research_only": True,
        "does_not_change_live_predictions": True,
        "live_prediction_model_changed": False,
        "lock": lock,
        "counts": {
            "feature_rows_read": len(rows),
            "settled_rows_after_lock_and_source_filter": sum(
                1 for row in rows
                if parse_time(row.get("snapshot_at")) is not None
                and parse_time(row.get("snapshot_at")) >= parse_time(lock["locked_at"])
                and row.get("date", "") >= lock["eligible_from_date"]
                and row.get("baseline_source", "") in lock["allowed_baseline_sources"]
            ),
            "eligible_settled_races": len(selected),
            "independent_dates": len({row.get("date", "") for row in selected}),
        },
        "baseline": summarize(selected, "baseline_hit", "baseline_return"),
        "one_backup_slot": summarize(selected, "limited1_hit", "limited1_return"),
        "delta_vs_baseline": {
            "return_delta_yen": round(sum(deltas), 2),
            "top_five_positive_race_deltas_yen": round(top5, 2),
            "return_delta_excluding_top_five_positive_races_yen": round(sum(deltas) - top5, 2),
            "new_only_hits": sum(int(as_float(row.get("limited1_hit")) or 0) == 1 and int(as_float(row.get("baseline_hit")) or 0) == 0 for row in selected),
            "baseline_only_hits": sum(int(as_float(row.get("limited1_hit")) or 0) == 0 and int(as_float(row.get("baseline_hit")) or 0) == 1 for row in selected),
            "positive_days": sum(value > 0 for value in daily.values()),
            "negative_days": sum(value < 0 for value in daily.values()),
            "flat_days": sum(value == 0 for value in daily.values()),
        },
        "status": "waiting_for_new_eligible_settled_races" if not selected else "prospective_shadow_accumulating",
        "stability_review_ready": len({row.get("date", "") for row in selected}) >= lock["evaluation"]["minimum_independent_dates_before_stability_review"],
        "decision": "research_only_no_adoption",
    }
    return report, result_rows


def main():
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    if lock.get("research_only") is not True or lock.get("live_prediction_model_changed") is not False:
        raise SystemExit("Prospective lock safety fields are invalid")
    with INPUT.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    report, result_rows = evaluate(rows, lock)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = list(result_rows[0]) if result_rows else [
        "date", "stadium_number", "race_number", "snapshot_at", "baseline_source",
        "entry_course_mismatch_count", "exhibition_best_lane", "baseline_main_first_lanes",
        "baseline_hit", "limited1_hit", "baseline_return", "limited1_return", "return_delta_yen",
    ]
    with OUTPUT_CSV.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(result_rows)
    print(json.dumps({
        "counts": report["counts"], "baseline": report["baseline"],
        "one_backup_slot": report["one_backup_slot"],
        "delta_vs_baseline": report["delta_vs_baseline"],
        "status": report["status"], "stability_review_ready": report["stability_review_ready"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
