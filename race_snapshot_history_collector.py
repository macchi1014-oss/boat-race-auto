#!/usr/bin/env python3
"""Append every valid pre-deadline racer observation from race_snapshots.jsonl.

Rows are immutable and deduplicated by race, capture timestamp, and racer.
This is research-only source data; it does not alter live predictions.
"""
import csv
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path("data")
SOURCE = DATA / "race_snapshots.jsonl"
OUTPUT = DATA / "racer_snapshot_history.csv"
JST = ZoneInfo("Asia/Tokyo")
FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "captured_at",
    "minutes_before_deadline", "entry_number", "racer_number", "name",
    "rank_number", "age", "course_number", "average_start_timing",
    "national_win_rate", "local_win_rate", "motor_number",
    "motor_top_2_percent", "boat_number", "boat_top_2_percent",
    "start_timing", "start_timing_source", "flying_flag",
    "exhibition_time", "weight", "tilt_adjustment",
    "main_candidates", "backup_candidates", "confidence_score",
]


def parse_dt(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value))
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def main():
    DATA.mkdir(exist_ok=True)
    if not SOURCE.exists():
        raise SystemExit(f"Snapshot source is missing: {SOURCE}")

    known = set()
    if OUTPUT.exists():
        with OUTPUT.open(newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                known.add((row.get("date", ""), str(row.get("stadium_number", "")),
                           str(row.get("race_number", "")), row.get("captured_at", ""),
                           str(row.get("racer_number", ""))))

    added = []
    snapshots_read = 0
    snapshots_eligible = 0
    with SOURCE.open(encoding="utf-8") as source:
        for line in source:
            try:
                snap = json.loads(line)
            except json.JSONDecodeError:
                continue
            snapshots_read += 1
            captured = parse_dt(snap.get("captured_at"))
            deadline = parse_dt(snap.get("closed_at"))
            if not captured or not deadline or captured >= deadline:
                continue
            snapshots_eligible += 1
            date = str(snap.get("date", ""))
            venue = str(snap.get("stadium_number", ""))
            race_no = str(snap.get("race_number", ""))
            preview_racers = ((snap.get("preview") or {}).get("racers") or {})
            racers = snap.get("racers") or {}
            prediction = snap.get("prediction") or {}
            minutes = round((deadline - captured).total_seconds() / 60, 2)

            for lane in map(str, range(1, 7)):
                base = racers.get(lane) or {}
                boat = preview_racers.get(lane) or {}
                racer = str(base.get("number") or boat.get("number") or "").strip()
                if not racer:
                    continue
                key = (date, venue, race_no, captured.strftime("%Y-%m-%d %H:%M:%S"), racer)
                if key in known:
                    continue
                added.append({
                    "date": date, "stadium_number": venue, "race_number": race_no,
                    "closed_at": snap.get("closed_at", ""),
                    "captured_at": captured.strftime("%Y-%m-%d %H:%M:%S"),
                    "minutes_before_deadline": minutes, "entry_number": lane,
                    "racer_number": racer, "name": base.get("name") or boat.get("name", ""),
                    "rank_number": base.get("rank_number"), "age": base.get("age"),
                    "course_number": boat.get("course_number") or base.get("course_number"),
                    "average_start_timing": base.get("average_start_timing"),
                    "national_win_rate": base.get("national_win_rate"),
                    "local_win_rate": base.get("local_win_rate"),
                    "motor_number": base.get("motor_number"),
                    "motor_top_2_percent": base.get("motor_top_2_percent"),
                    "boat_number": base.get("boat_number"),
                    "boat_top_2_percent": base.get("boat_top_2_percent"),
                    "start_timing": boat.get("start_timing"),
                    "start_timing_source": boat.get("start_timing_source"),
                    "flying_flag": boat.get("flying_flag"),
                    "exhibition_time": boat.get("exhibition_time"),
                    "weight": boat.get("weight"),
                    "tilt_adjustment": boat.get("tilt_adjustment"),
                    "main_candidates": prediction.get("main_candidates"),
                    "backup_candidates": prediction.get("backup_candidates"),
                    "confidence_score": prediction.get("confidence_score"),
                })
                known.add(key)

    if added:
        write_header = not OUTPUT.exists() or OUTPUT.stat().st_size == 0
        with OUTPUT.open("a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            if write_header:
                writer.writeheader()
            writer.writerows(added)

    print(json.dumps({
        "research_only": True,
        "does_not_change_live_predictions": True,
        "snapshots_read": snapshots_read,
        "eligible_pre_deadline_snapshots": snapshots_eligible,
        "history_rows_added": len(added),
        "unique_observations_total": len(known),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
