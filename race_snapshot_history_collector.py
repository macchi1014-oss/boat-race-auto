#!/usr/bin/env python3
"""Append valid pre-deadline racer observations from all snapshot sources.

Main prediction snapshots, five-minute near-deadline snapshots, and official
BOAT RACE before-information captures are merged into one immutable history.
Rows are deduplicated by race, capture timestamp, and racer. Research only.
"""
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from snapshot_storage import iter_snapshot_rows, iter_snapshot_files

DATA = Path("data")
SOURCES = [
    DATA / "race_snapshots.jsonl",
    DATA / "race_snapshots_fast.jsonl",
]
OFFICIAL_SOURCE = DATA / "official_beforeinfo_snapshots.jsonl"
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
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def read_jsonl(path):
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8") as source:
        for line in source:
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(item, dict):
                rows.append(item)
    return rows


def race_key(item):
    return (
        str(item.get("date", "")),
        str(item.get("stadium_number", "")),
        str(item.get("race_number", "")),
    )


def main():
    DATA.mkdir(exist_ok=True)
    if not any(iter_snapshot_files("race")):
        raise SystemExit("Snapshot source is missing: data/race_snapshots.jsonl and data/snapshots/race/")

    known = set()
    if OUTPUT.exists():
        with OUTPUT.open(newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                known.add((
                    row.get("date", ""), str(row.get("stadium_number", "")),
                    str(row.get("race_number", "")), row.get("captured_at", ""),
                    str(row.get("racer_number", "")),
                ))

    snapshots = []
    source_counts = Counter()
    base_by_race = {}
    for kind, source_name in (("race", SOURCES[0].name), ("race_fast", SOURCES[1].name)):
        rows = list(iter_snapshot_rows(kind))
        source_counts[source_name] = len(rows)
        for item in rows:
            snapshots.append((item, source_name))
            key = race_key(item)
            racers = item.get("racers") or {}
            if len(racers) == 6 and key not in base_by_race:
                base_by_race[key] = racers

    official_rows = list(iter_snapshot_rows("official"))
    source_counts[OFFICIAL_SOURCE.name] = len(official_rows)
    for item in official_rows:
        # Official before-info stores the six lane-specific preview values as
        # "boats". Join them to stable racer IDs from a race-card snapshot.
        base = base_by_race.get(race_key(item))
        if not base:
            continue
        normalized = dict(item)
        normalized["racers"] = base
        normalized["preview"] = {"racers": item.get("boats") or {}}
        snapshots.append((normalized, OFFICIAL_SOURCE.name))

    added = []
    eligible = Counter()
    for snap, source_name in snapshots:
        captured = parse_dt(snap.get("captured_at"))
        deadline = parse_dt(snap.get("closed_at"))
        if not captured or not deadline or captured >= deadline:
            continue
        eligible[source_name] += 1
        date, venue, race_no = race_key(snap)
        racers = snap.get("racers") or {}
        preview_racers = ((snap.get("preview") or {}).get("racers") or {})
        prediction = snap.get("prediction") or {}
        minutes = round((deadline - captured).total_seconds() / 60, 2)

        for lane in map(str, range(1, 7)):
            base = racers.get(lane) or {}
            boat = preview_racers.get(lane) or {}
            racer = str(base.get("number") or base.get("racer_number")
                        or boat.get("number") or "").strip()
            if not racer:
                continue
            key = (
                date, venue, race_no,
                captured.strftime("%Y-%m-%d %H:%M:%S"), racer,
            )
            if key in known:
                continue
            added.append({
                "date": date, "stadium_number": venue, "race_number": race_no,
                "closed_at": snap.get("closed_at", ""),
                "captured_at": captured.strftime("%Y-%m-%d %H:%M:%S"),
                "minutes_before_deadline": minutes, "entry_number": lane,
                "racer_number": racer,
                "name": base.get("name") or boat.get("name", ""),
                "rank_number": base.get("rank_number"),
                "age": base.get("age"),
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
        "source_rows_read": dict(source_counts),
        "eligible_pre_deadline_snapshots_by_source": dict(eligible),
        "history_rows_added": len(added),
        "unique_observations_total": len(known),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
