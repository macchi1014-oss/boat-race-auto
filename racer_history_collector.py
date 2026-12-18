#!/usr/bin/env python3
"""Append completed-race racer history from archived race JSON and pre-race snapshots.

History is keyed by (date, venue, race, racer registration number), so repeated
workflow runs never duplicate a racer's row for the same race.
"""
import csv
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path("data")
HISTORY = DATA / "racer_history.csv"
SNAPSHOT_SOURCES = (DATA / "race_snapshots.jsonl", DATA / "race_snapshots_fast.jsonl")
JST = ZoneInfo("Asia/Tokyo")

FIELDS = [
    "date", "stadium_number", "race_number", "entry_number", "course_number",
    "racer_number", "name", "rank_number", "branch_number", "age",
    "national_win_rate", "national_top_2_percent", "national_top_3_percent",
    "local_win_rate", "local_top_2_percent", "local_top_3_percent",
    "motor_number", "motor_top_2_percent", "motor_top_3_percent",
    "boat_number", "boat_top_2_percent", "boat_top_3_percent",
    "average_start_timing", "result_start_timing", "place_number",
    "technique_number", "wind_speed", "wind_direction_number", "wave_height",
    "weather_number", "snapshot_captured_at", "snapshot_minutes_before_deadline",
    "snapshot_course_number", "snapshot_start_timing",
    "snapshot_start_timing_source", "snapshot_flying_flag",
    "snapshot_exhibition_time", "snapshot_weight", "snapshot_tilt_adjustment",
    "race_preview_course_number", "race_preview_start_timing",
    "race_preview_start_timing_source", "race_preview_flying_flag",
    "race_preview_exhibition_time", "race_preview_weight",
    "race_preview_tilt_adjustment"
]


def parse_dt(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value))
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def read_history():
    if not HISTORY.exists():
        return [], list(FIELDS), set()
    with HISTORY.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = list(dict.fromkeys([*(reader.fieldnames or []), *FIELDS]))
    keys = {
        (r.get("date", ""), str(r.get("stadium_number", "")),
         str(r.get("race_number", "")), str(r.get("racer_number", "")))
        for r in rows
    }
    return rows, set(fields) | set(FIELDS), keys


def merge_missing_fields(newer, older):
    """Fill null fields in the newer race snapshot using older safe captures."""
    merged = dict(newer)
    new_base = dict(merged.get("racers") or {})
    for lane, old_boat in (older.get("racers") or {}).items():
        new_boat = dict(new_base.get(lane) or {})
        for field, value in old_boat.items():
            if new_boat.get(field) in ("", None) and value not in ("", None):
                new_boat[field] = value
        new_base[lane] = new_boat
    merged["racers"] = new_base

    new_preview_container = dict(merged.get("preview") or {})
    new_preview = dict(new_preview_container.get("racers") or {})
    old_preview = (older.get("preview") or {}).get("racers") or {}
    for lane, old_boat in old_preview.items():
        new_boat = dict(new_preview.get(lane) or {})
        for field, value in old_boat.items():
            if new_boat.get(field) in ("", None) and value not in ("", None):
                new_boat[field] = value
        new_preview[lane] = new_boat
    new_preview_container["racers"] = new_preview
    merged["preview"] = new_preview_container
    return merged


def read_snapshots():
    latest = {}
    # Merge both regular and five-minute snapshots. The course-coverage audit
    # already uses both sources; history collection must use the same evidence.
    for source in SNAPSHOT_SOURCES:
        if not source.exists():
            continue
        with source.open(encoding="utf-8") as f:
            for line in f:
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    continue
                key = (str(item.get("date", "")), str(item.get("stadium_number", "")),
                       str(item.get("race_number", "")))
                captured = parse_dt(item.get("captured_at"))
                deadline = parse_dt(item.get("closed_at"))
                if not captured or (deadline and captured >= deadline):
                    continue
                previous = latest.get(key)
                if previous is None:
                    latest[key] = (captured, item)
                elif captured > previous[0]:
                    latest[key] = (captured, merge_missing_fields(item, previous[1]))
                else:
                    # A lower-frequency source may carry fields missing from
                    # the newest fast capture. Merge it without changing the
                    # timestamp used for deadline alignment.
                    latest[key] = (previous[0], merge_missing_fields(previous[1], item))
    return latest


def main():
    DATA.mkdir(exist_ok=True)
    existing, fields, known = read_history()
    existing_by_key = {
        (r.get("date", ""), str(r.get("stadium_number", "")),
         str(r.get("race_number", "")), str(r.get("racer_number", ""))): r
        for r in existing
    }
    snapshots = read_snapshots()
    added = []
    updated_existing = False
    scanned = 0

    for path in sorted(DATA.glob("????????.json")):
        if not path.stem.isdigit():
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        stadiums = (payload.get("programs") or {}).get("stadiums") or {}
        for venue, stadium in stadiums.items():
            for race_no, race in (stadium.get("races") or {}).items():
                result = race.get("result") or {}
                actual = result.get("racers") or {}
                if not actual:
                    continue
                scanned += 1
                date = str(race.get("date") or path.stem)
                race_key = (date, str(venue), str(race_no))
                snap_pair = snapshots.get(race_key)
                snap = snap_pair[1] if snap_pair else {}
                snap_preview = (snap.get("preview") or {}).get("racers") or {}
                preview = (race.get("preview") or {})
                preview_racers = preview.get("racers") or {}
                deadline = parse_dt(race.get("closed_at"))
                captured = snap_pair[0] if snap_pair else None
                minutes_before = round((deadline - captured).total_seconds() / 60, 2) if deadline and captured else ""

                for lane in map(str, range(1, 7)):
                    base = (race.get("racers") or {}).get(lane) or {}
                    result_boat = actual.get(lane) or {}
                    preview_boat = preview_racers.get(lane) or {}
                    snap_boat = snap_preview.get(lane) or {}
                    racer_id = str(result_boat.get("number") or base.get("number") or "").strip()
                    if not racer_id:
                        continue
                    key = (date, str(venue), str(race_no), racer_id)
                    if key in known:
                        # Backfill missing pre-race fields from the merged,
                        # strictly pre-deadline snapshot sources. Never replace
                        # an already stored value or alter race outcomes.
                        old = existing_by_key.get(key)
                        if old and snap_pair:
                            candidates = {
                                "snapshot_captured_at": captured.strftime("%Y-%m-%d %H:%M:%S") if captured else "",
                                "snapshot_minutes_before_deadline": minutes_before,
                                "snapshot_course_number": snap_boat.get("course_number"),
                                "snapshot_start_timing": snap_boat.get("start_timing"),
                                "snapshot_start_timing_source": snap_boat.get("start_timing_source"),
                                "snapshot_flying_flag": snap_boat.get("flying_flag"),
                                "snapshot_exhibition_time": snap_boat.get("exhibition_time"),
                                "snapshot_weight": snap_boat.get("weight"),
                                "snapshot_tilt_adjustment": snap_boat.get("tilt_adjustment"),
                                "race_preview_course_number": preview_boat.get("course_number"),
                                "race_preview_start_timing": preview_boat.get("start_timing"),
                                "race_preview_start_timing_source": preview_boat.get("start_timing_source"),
                                "race_preview_flying_flag": preview_boat.get("flying_flag"),
                                "race_preview_exhibition_time": preview_boat.get("exhibition_time"),
                                "race_preview_weight": preview_boat.get("weight"),
                                "race_preview_tilt_adjustment": preview_boat.get("tilt_adjustment"),
                            }
                            for field, value in candidates.items():
                                if old.get(field) in ("", None) and value not in ("", None):
                                    old[field] = value
                                    updated_existing = True
                        continue
                    place = result_boat.get("place_number")
                    if place in (None, ""):
                        continue

                    row = {
                        "date": date, "stadium_number": venue, "race_number": race_no,
                        "entry_number": lane,
                        "course_number": result_boat.get("course_number"),
                        "racer_number": racer_id,
                        "name": result_boat.get("name") or base.get("name", ""),
                        "rank_number": base.get("rank_number"),
                        "branch_number": base.get("branch_number"),
                        "age": base.get("age"),
                        "national_win_rate": base.get("national_win_rate"),
                        "national_top_2_percent": base.get("national_top_2_percent"),
                        "national_top_3_percent": base.get("national_top_3_percent"),
                        "local_win_rate": base.get("local_win_rate"),
                        "local_top_2_percent": base.get("local_top_2_percent"),
                        "local_top_3_percent": base.get("local_top_3_percent"),
                        "motor_number": base.get("motor_number"),
                        "motor_top_2_percent": base.get("motor_top_2_percent"),
                        "motor_top_3_percent": base.get("motor_top_3_percent"),
                        "boat_number": base.get("boat_number"),
                        "boat_top_2_percent": base.get("boat_top_2_percent"),
                        "boat_top_3_percent": base.get("boat_top_3_percent"),
                        "average_start_timing": base.get("average_start_timing"),
                        "result_start_timing": result_boat.get("start_timing"),
                        "place_number": place,
                        "technique_number": result.get("technique_number"),
                        "wind_speed": result.get("wind_speed", preview.get("wind_speed")),
                        "wind_direction_number": result.get("wind_direction_number", preview.get("wind_direction_number")),
                        "wave_height": result.get("wave_height", preview.get("wave_height")),
                        "weather_number": result.get("weather_number", preview.get("weather_number")),
                        "snapshot_captured_at": captured.strftime("%Y-%m-%d %H:%M:%S") if captured else "",
                        "snapshot_minutes_before_deadline": minutes_before,
                        "snapshot_course_number": snap_boat.get("course_number"),
                        "snapshot_start_timing": snap_boat.get("start_timing"),
                        "snapshot_start_timing_source": snap_boat.get("start_timing_source"),
                        "snapshot_flying_flag": snap_boat.get("flying_flag"),
                        "snapshot_exhibition_time": snap_boat.get("exhibition_time"),
                        "snapshot_weight": snap_boat.get("weight"),
                        "snapshot_tilt_adjustment": snap_boat.get("tilt_adjustment"),
                        "race_preview_course_number": preview_boat.get("course_number"),
                        "race_preview_start_timing": preview_boat.get("start_timing"),
                        "race_preview_start_timing_source": preview_boat.get("start_timing_source"),
                        "race_preview_flying_flag": preview_boat.get("flying_flag"),
                        "race_preview_exhibition_time": preview_boat.get("exhibition_time"),
                        "race_preview_weight": preview_boat.get("weight"),
                        "race_preview_tilt_adjustment": preview_boat.get("tilt_adjustment"),
                    }
                    added.append(row)
                    known.add(key)

    if added or updated_existing:
        with HISTORY.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(existing + added)

    print(json.dumps({
        "races_scanned": scanned,
        "history_rows_added": len(added),
        "existing_rows_backfilled": int(updated_existing),
        "history_rows_total": len(existing) + len(added),
        "unique_racer_race_keys": len(known),
        "source_snapshots": len(snapshots),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
