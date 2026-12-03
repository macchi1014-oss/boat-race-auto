#!/usr/bin/env python3
"""Build an idempotent, registration-number keyed racer history from archived race JSON.

Only result fields are used for outcomes. Pre-race racer fields and the last
captured snapshot strictly before the race deadline are stored separately.
"""
import csv
import json
import os
import statistics
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo

JST = ZoneInfo("Asia/Tokyo")
DATA_DIR = "data"
SNAPSHOT_FILES = [
    os.path.join(DATA_DIR, "race_snapshots.jsonl"),
    # High-frequency Open API and official BOAT RACE pre-race captures;
    # merge by race key and retain the latest timestamp-valid observation.
    os.path.join(DATA_DIR, "race_snapshots_fast.jsonl"),
    os.path.join(DATA_DIR, "official_beforeinfo_snapshots.jsonl"),
]
HISTORY_FILE = os.path.join(DATA_DIR, "racer_history.csv")
PROFILE_FILE = os.path.join(DATA_DIR, "racer_profiles.csv")

HISTORY_FIELDS = [
    "date", "stadium_number", "race_number", "entry_number",
    "course_number", "racer_number", "name",
    "rank_number", "branch_number", "age",
    "national_win_rate", "national_top_2_percent", "national_top_3_percent",
    "local_win_rate", "local_top_2_percent", "local_top_3_percent",
    "motor_number", "motor_top_2_percent", "motor_top_3_percent",
    "boat_number", "boat_top_2_percent", "boat_top_3_percent",
    "average_start_timing", "result_start_timing", "place_number",
    "technique_number", "wind_speed", "wind_direction_number", "wave_height",
    "weather_number", "snapshot_captured_at", "snapshot_minutes_before_deadline", "snapshot_course_number",
    "snapshot_start_timing", "snapshot_start_timing_source", "snapshot_flying_flag", "snapshot_exhibition_time",
    "snapshot_weight", "snapshot_tilt_adjustment",
    "race_preview_course_number", "race_preview_start_timing", "race_preview_start_timing_source", "race_preview_flying_flag",
    "race_preview_exhibition_time", "race_preview_weight",
    "race_preview_tilt_adjustment"
]
PROFILE_FIELDS = [
    "racer_number", "name", "stadium_number", "course_number",
    "starts", "first_count", "second_count", "third_count",
    "win_rate_percent", "top_2_percent", "top_3_percent",
    "average_start_timing", "start_timing_stddev",
    "result_sample_reliability", "exhibition_time_samples", "preview_exhibition_samples",
    "snapshot_exhibition_samples", "exhibition_sample_reliability",
    "average_exhibition_time", "exhibition_time_stddev", "last_race_date"
]


def as_number(value):
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def parse_datetime(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JST)
        return dt.astimezone(JST)
    except ValueError:
        return None


def load_snapshots():
    snapshots = {}
    for snapshot_file in SNAPSHOT_FILES:
        if not os.path.exists(snapshot_file):
            continue
        with open(snapshot_file, encoding="utf-8") as handle:
            for line in handle:
                try:
                    item = json.loads(line)
                    if item.get("source") == "boatrace.jp/owpc/pc/race/beforeinfo":
                        official_boats = item.get("boats") or {}
                        preview_racers = {}
                        for entry, boat in official_boats.items():
                            preview_racers[str(entry)] = {
                                "course_number": boat.get("course_number"),
                                "start_timing": boat.get("start_timing"),
                                "start_timing_source": boat.get("start_timing_source"),
                                "exhibition_time": boat.get("exhibition_time"),
                                "weight": boat.get("weight"),
                                "tilt_adjustment": boat.get("tilt_adjustment"),
                            }
                        item = dict(item)
                        item["preview"] = {"racers": preview_racers}
                    key = (
                        str(item.get("date", "")),
                        str(item.get("stadium_number", "")),
                        str(item.get("race_number", ""))
                    )
                    deadline = parse_datetime(item.get("closed_at"))
                    captured = parse_datetime(item.get("captured_at"))
                    # Require both timestamps and a capture strictly before deadline.
                    if not deadline or not captured or captured >= deadline:
                        continue
                    previous = snapshots.get(key)
                    if not previous or captured > previous[0]:
                        snapshots[key] = (captured, item)
                except (json.JSONDecodeError, TypeError):
                    continue
    return snapshots


def build_history():
    snapshots = load_snapshots()
    rows = {}
    if not os.path.isdir(DATA_DIR):
        return []

    for filename in sorted(os.listdir(DATA_DIR)):
        if not (filename.endswith(".json") and filename[:8].isdigit()):
            continue
        path = os.path.join(DATA_DIR, filename)
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, json.JSONDecodeError):
            continue

        stadiums = (data.get("programs") or {}).get("stadiums") or {}
        for stadium_key, stadium in stadiums.items():
            for race_key, race in ((stadium or {}).get("races") or {}).items():
                result = race.get("result") or {}
                result_racers = result.get("racers") or {}
                if not result_racers:
                    continue

                date = str(race.get("date") or filename[:4] + "-" + filename[4:6] + "-" + filename[6:8])
                stadium_no = str(race.get("stadium_number") or stadium_key)
                race_no = str(race.get("race_number") or race_key)
                race_key_tuple = (date, stadium_no, race_no)
                snap_pair = snapshots.get(race_key_tuple)
                snap = snap_pair[1] if snap_pair else {}
                # All pre-race attributes must come from the timestamp-validated
                # snapshot. Do not backfill from the final archived daily JSON.
                if not snap:
                    continue
                snap_racers = (snap.get("preview") or {}).get("racers") or {}
                pre_racers = snap.get("racers") or {}

                for entry_key, result_racer in result_racers.items():
                    result_racer = result_racer or {}
                    place = as_number(result_racer.get("place_number"))
                    if place is None:
                        continue
                    entry = str(result_racer.get("entry_number") or entry_key)
                    pre = pre_racers.get(entry) or {}
                    snap_racer = snap_racers.get(entry) or {}
                    racer_number = result_racer.get("number") or pre.get("number")
                    if racer_number in (None, ""):
                        continue

                    course = result_racer.get("course_number")
                    if course in (None, ""):
                        course = snap_racer.get("course_number")
                    if course in (None, ""):
                        course = entry

                    key = (date, stadium_no, race_no, str(racer_number))
                    snapshot_st_source = snap_racer.get("start_timing_source", "")
                    snapshot_st_value = snap_racer.get("start_timing")
                    snapshot_st_text = str(snapshot_st_source or "").strip().upper()
                    snapshot_is_flying = snapshot_st_text.startswith("F")
                    if not snapshot_is_flying:
                        parsed_snapshot_st = as_number(snapshot_st_value)
                        snapshot_is_flying = parsed_snapshot_st is not None and parsed_snapshot_st < 0
                    # F.XX is a flying-start marker, not a negative numeric ST.
                    # Preserve its raw source and a separate flag.
                    clean_snapshot_st = "" if snapshot_is_flying else snapshot_st_value
                    row = {
                        "date": date,
                        "stadium_number": stadium_no,
                        "race_number": race_no,
                        "entry_number": entry,
                        "course_number": course,
                        "racer_number": str(racer_number),
                        "name": result_racer.get("name") or pre.get("name", ""),
                        "rank_number": pre.get("rank_number", ""),
                        "branch_number": pre.get("branch_number", ""),
                        "age": pre.get("age", ""),
                        "national_win_rate": pre.get("national_win_rate", ""),
                        "national_top_2_percent": pre.get("national_top_2_percent", ""),
                        "national_top_3_percent": pre.get("national_top_3_percent", ""),
                        "local_win_rate": pre.get("local_win_rate", ""),
                        "local_top_2_percent": pre.get("local_top_2_percent", ""),
                        "local_top_3_percent": pre.get("local_top_3_percent", ""),
                        "motor_number": pre.get("motor_number", ""),
                        "motor_top_2_percent": pre.get("motor_top_2_percent", ""),
                        "motor_top_3_percent": pre.get("motor_top_3_percent", ""),
                        "boat_number": pre.get("boat_number", ""),
                        "boat_top_2_percent": pre.get("boat_top_2_percent", ""),
                        "boat_top_3_percent": pre.get("boat_top_3_percent", ""),
                        "average_start_timing": pre.get("average_start_timing", ""),
                        "result_start_timing": result_racer.get("start_timing", ""),
                        "place_number": int(place),
                        "technique_number": result.get("technique_number", ""),
                        "wind_speed": result.get("wind_speed", ""),
                        "wind_direction_number": result.get("wind_direction_number", ""),
                        "wave_height": result.get("wave_height", ""),
                        "weather_number": result.get("weather_number", ""),
                        "snapshot_captured_at": snap.get("captured_at", ""),
                        "snapshot_minutes_before_deadline": round((parse_datetime(snap.get("closed_at")) - parse_datetime(snap.get("captured_at"))).total_seconds() / 60, 2) if parse_datetime(snap.get("closed_at")) and parse_datetime(snap.get("captured_at")) else "",
                        "snapshot_course_number": snap_racer.get("course_number", ""),
                        "snapshot_start_timing": clean_snapshot_st,
                        "snapshot_start_timing_source": snapshot_st_source,
                        "snapshot_flying_flag": int(snapshot_is_flying) if snapshot_st_source not in (None, "") or snapshot_st_value not in (None, "") else "",
                        "snapshot_exhibition_time": snap_racer.get("exhibition_time", ""),
                        "snapshot_weight": snap_racer.get("weight", ""),
                        "snapshot_tilt_adjustment": snap_racer.get("tilt_adjustment", ""),
                        # These fields come only from the latest snapshot
                        # captured strictly before the deadline. Never backfill
                        # them from the final daily JSON.
                        "race_preview_course_number": snap_racer.get("course_number", ""),
                        "race_preview_start_timing": clean_snapshot_st,
                        "race_preview_start_timing_source": snapshot_st_source,
                        "race_preview_flying_flag": int(snapshot_is_flying) if snapshot_st_source not in (None, "") or snapshot_st_value not in (None, "") else "",
                        "race_preview_exhibition_time": snap_racer.get("exhibition_time", ""),
                        "race_preview_weight": snap_racer.get("weight", ""),
                        "race_preview_tilt_adjustment": snap_racer.get("tilt_adjustment", "")
                    }
                    rows[key] = row
    return list(rows.values())


def sample_reliability(samples):
    if samples < 5:
        return "参考値"
    if samples < 10:
        return "低"
    if samples < 30:
        return "中"
    return "高"


def build_profiles(history):
    groups = defaultdict(list)
    for row in history:
        groups[(row["racer_number"], row["stadium_number"], str(row["course_number"]))].append(row)
        groups[(row["racer_number"], "ALL", str(row["course_number"]))].append(row)

    profiles = []
    for (racer_number, stadium, course), items in groups.items():
        places = [int(float(x["place_number"])) for x in items]
        sts = []
        exhibition_times = []
        preview_exhibition_samples = 0
        snapshot_exhibition_samples = 0
        for item in items:
            value = as_number(item.get("result_start_timing"))
            if value is not None and 0 <= value <= 1:
                sts.append(value)
            # Untimestamped archived preview fields are not trusted as pre-race data.
            exhibition = as_number(item.get("snapshot_exhibition_time"))
            if exhibition is not None and 0 < exhibition <= 20:
                exhibition_times.append(exhibition)
                snapshot_exhibition_samples += 1
        starts = len(places)
        name = next((x["name"] for x in reversed(items) if x["name"]), "")
        profiles.append({
            "racer_number": racer_number,
            "name": name,
            "stadium_number": stadium,
            "course_number": course,
            "starts": starts,
            "first_count": sum(p == 1 for p in places),
            "second_count": sum(p == 2 for p in places),
            "third_count": sum(p == 3 for p in places),
            "win_rate_percent": round(100 * sum(p == 1 for p in places) / starts, 2),
            "top_2_percent": round(100 * sum(p <= 2 for p in places) / starts, 2),
            "top_3_percent": round(100 * sum(p <= 3 for p in places) / starts, 2),
            "result_sample_reliability": sample_reliability(starts),
            "average_start_timing": round(statistics.mean(sts), 4) if sts else "",
            "start_timing_stddev": round(statistics.pstdev(sts), 4) if len(sts) >= 2 else "",
            "exhibition_time_samples": len(exhibition_times),
            "preview_exhibition_samples": preview_exhibition_samples,
            "snapshot_exhibition_samples": snapshot_exhibition_samples,
            "exhibition_sample_reliability": sample_reliability(len(exhibition_times)),
            "average_exhibition_time": round(statistics.mean(exhibition_times), 3) if exhibition_times else "",
            "exhibition_time_stddev": round(statistics.pstdev(exhibition_times), 3) if len(exhibition_times) >= 2 else "",
            "last_race_date": max(x["date"] for x in items)
        })
    return profiles


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    history = build_history()
    history.sort(key=lambda x: (x["date"], int(x["stadium_number"]), int(x["race_number"]), int(x["entry_number"])))
    profiles = build_profiles(history)
    write_csv(HISTORY_FILE, HISTORY_FIELDS, history)
    write_csv(PROFILE_FILE, PROFILE_FIELDS, profiles)
    print(f"第2世代 選手履歴: {len(history)}件")
    print(f"第2世代 選手プロフィール: {len(profiles)}件")
    print(f"締切前スナップショット: {sum(bool(x['snapshot_captured_at']) for x in history)}件")
    print(f"スナップショット展示タイム: {sum(bool(x['snapshot_exhibition_time']) for x in history)}件")
    print(f"保存JSONの展示タイム: {sum(bool(x['race_preview_exhibition_time']) for x in history)}件")
    print("登録番号をキーに履歴を再構築しました（重複なし）。")


if __name__ == "__main__":
    main()
