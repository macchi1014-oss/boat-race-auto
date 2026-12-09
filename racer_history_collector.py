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
SNAPSHOTS = DATA / "race_snapshots.jsonl"
FAST_SNAPSHOTS = DATA / "race_snapshots_fast.jsonl"
OFFICIAL_SNAPSHOTS = DATA / "official_beforeinfo_snapshots.jsonl"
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
    # Keep a deterministic CSV column order while preserving any legacy columns.
    return rows, list(dict.fromkeys([*fields, *FIELDS])), keys


def read_snapshots():
    """Merge the newest non-empty pre-deadline values across all capture streams."""
    merged = {}
    sources = (SNAPSHOTS, FAST_SNAPSHOTS, OFFICIAL_SNAPSHOTS)
    for source in sources:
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
                # Require both timestamps so only provably pre-deadline captures
                # can enter prediction-time history.
                if not captured or not deadline or captured >= deadline:
                    continue

                record = merged.setdefault(key, {
                    "captured_at": captured,
                    "closed_at": item.get("closed_at"),
                    "preview": {"racers": {}},
                    "_field_times": {},
                })
                if captured > record["captured_at"]:
                    record["captured_at"] = captured
                    record["closed_at"] = item.get("closed_at")

                # The legacy/fast streams use preview.racers; the official
                # BOAT RACE stream uses boats. Normalize both without allowing
                # later null fields to erase an earlier valid observation.
                racers = ((item.get("preview") or {}).get("racers") or {})
                official_boats = item.get("boats") or {}
                for lane, boat in {**racers, **official_boats}.items():
                    target = record["preview"]["racers"].setdefault(str(lane), {})
                    for field in (
                        "course_number", "start_timing", "start_timing_source",
                        "flying_flag", "start_timing_flag", "exhibition_time",
                        "weight", "tilt_adjustment",
                    ):
                        value = boat.get(field)
                        if value in (None, ""):
                            continue
                        field_key = (str(lane), field)
                        previous_time = record["_field_times"].get(field_key)
                        if previous_time is None or captured >= previous_time:
                            target[field] = value
                            record["_field_times"][field_key] = captured

    return {
        key: (record["captured_at"], {
            "closed_at": record["closed_at"],
            "preview": record["preview"],
        })
        for key, record in merged.items()
    }

def main():
    DATA.mkdir(exist_ok=True)
    existing, fields, known = read_history()
    snapshots = read_snapshots()
    added = []
    repaired = 0
    existing_by_key = {
        (row.get("date", ""), str(row.get("stadium_number", "")),
         str(row.get("race_number", "")), str(row.get("racer_number", ""))): row
        for row in existing
    }
    # These values are available in the archived race entry list and describe
    # pre-race registration/performance data. Never backfill result or
    # deadline-sensitive exhibition fields from the final archive.
    BASE_FIELDS = (
        "name", "rank_number", "branch_number", "age",
        "national_win_rate", "national_top_2_percent", "national_top_3_percent",
        "local_win_rate", "local_top_2_percent", "local_top_3_percent",
        "motor_number", "motor_top_2_percent", "motor_top_3_percent",
        "boat_number", "boat_top_2_percent", "boat_top_3_percent",
        "average_start_timing",
    )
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
                        # Repair only empty pre-race fields from the archived
                        # entry list. Keep all existing non-empty values and
                        # never overwrite snapshot/result-derived columns.
                        prior = existing_by_key.get(key)
                        if prior is not None:
                            for field in BASE_FIELDS:
                                value = base.get(field)
                                if prior.get(field) in (None, "") and value not in (None, ""):
                                    prior[field] = value
                                    repaired += 1
                            # Backfill only empty snapshot-derived fields from a
                            # capture whose timestamp is verified before deadline.
                            snapshot_values = {
                                "snapshot_captured_at": captured.strftime("%Y-%m-%d %H:%M:%S") if captured else "",
                                "snapshot_minutes_before_deadline": minutes_before,
                                "snapshot_course_number": snap_boat.get("course_number"),
                                "snapshot_start_timing": snap_boat.get("start_timing"),
                                "snapshot_start_timing_source": snap_boat.get("start_timing_source"),
                                "snapshot_flying_flag": snap_boat.get("flying_flag"),
                                "snapshot_exhibition_time": snap_boat.get("exhibition_time"),
                                "snapshot_weight": snap_boat.get("weight"),
                                "snapshot_tilt_adjustment": snap_boat.get("tilt_adjustment"),
                            }
                            for field, value in snapshot_values.items():
                                if prior.get(field) in (None, "") and value not in (None, ""):
                                    prior[field] = value
                                    repaired += 1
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

    if added or repaired:
        with HISTORY.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(existing + added)

    print(json.dumps({
        "races_scanned": scanned,
        "history_rows_added": len(added),
        "history_rows_repaired_fields": repaired,
        "history_rows_total": len(existing) + len(added),
        "unique_racer_race_keys": len(known),
        "source_snapshots": len(snapshots),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
