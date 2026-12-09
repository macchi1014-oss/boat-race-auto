import contextlib
import csv
import io
import json
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import racer_history_collector as collector

history = Path("data/racer_history.csv")
base_fields = [
    "name", "rank_number", "branch_number", "age",
    "national_win_rate", "national_top_2_percent", "national_top_3_percent",
    "local_win_rate", "local_top_2_percent", "local_top_3_percent",
    "motor_number", "motor_top_2_percent", "motor_top_3_percent",
    "boat_number", "boat_top_2_percent", "boat_top_3_percent",
    "average_start_timing",
]
snapshot_fields = [
    "snapshot_captured_at", "snapshot_minutes_before_deadline",
    "snapshot_course_number", "snapshot_start_timing",
    "snapshot_start_timing_source", "snapshot_flying_flag",
    "snapshot_exhibition_time", "snapshot_weight", "snapshot_tilt_adjustment",
]
repairable_fields = base_fields + snapshot_fields

protected_fields = [
    "result_start_timing", "place_number", "technique_number", "wind_speed",
    "wind_direction_number", "wave_height", "weather_number",
    "snapshot_captured_at", "snapshot_minutes_before_deadline",
    "snapshot_course_number", "snapshot_start_timing",
    "snapshot_start_timing_source", "snapshot_flying_flag",
    "snapshot_exhibition_time", "snapshot_weight", "snapshot_tilt_adjustment",
    "race_preview_course_number", "race_preview_start_timing",
    "race_preview_start_timing_source", "race_preview_flying_flag",
    "race_preview_exhibition_time", "race_preview_weight",
    "race_preview_tilt_adjustment",
]

def read_rows():
    with history.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return list(reader), list(reader.fieldnames or [])

def key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")), str(row.get("racer_number", "")))

before, headers_before = read_rows()
before_by_key = {key(row): row for row in before}
missing_before = {field: sum(not str(row.get(field, "") or "").strip() for row in before)
                  for field in base_fields}

stdout = io.StringIO()
with contextlib.redirect_stdout(stdout):
    collector.main()
collector_summary = json.loads(stdout.getvalue().strip().splitlines()[-1])

after, headers_after = read_rows()
after_by_key = {key(row): row for row in after}
missing_after = {field: sum(not str(row.get(field, "") or "").strip() for row in after)
                 for field in base_fields}
filled = {field: sum(
    not str(old.get(field, "") or "").strip()
    and bool(str(after_by_key[k].get(field, "") or "").strip())
    for k, old in before_by_key.items() if k in after_by_key
) for field in repairable_fields}

overwritten = []
protected_changed = []
for k, old in before_by_key.items():
    new = after_by_key.get(k)
    if new is None:
        continue
    for field, old_value in old.items():
        if str(old_value or "").strip() and str(new.get(field, "") or "") != str(old_value):
            overwritten.append({"key": k, "field": field})
    for field in protected_fields:
        if str(old.get(field, "") or "") != str(new.get(field, "") or ""):
            protected_changed.append({"key": k, "field": field})

def snapshot_diagnostics():
    snapshots = collector.read_snapshots()
    lane_values = 0
    lane_slots = 0
    complete_races = 0
    minute_offsets = []
    for (date, venue, race_no), (captured, item) in snapshots.items():
        racers = ((item.get("preview") or {}).get("racers") or {})
        present = 0
        for lane in map(str, range(1, 7)):
            lane_slots += 1
            boat = racers.get(lane) or {}
            value = boat.get("exhibition_time")
            if value not in (None, ""):
                lane_values += 1
                present += 1
        if present == 6:
            complete_races += 1
        deadline = collector.parse_dt(item.get("closed_at"))
        if deadline:
            minute_offsets.append(round((deadline - captured).total_seconds() / 60, 2))
    offsets = sorted(minute_offsets)
    return {
        "latest_pre_deadline_snapshot_races": len(snapshots),
        "snapshot_lane_slots": lane_slots,
        "snapshot_lanes_with_exhibition_time": lane_values,
        "snapshot_lane_exhibition_coverage_percent": round(100 * lane_values / lane_slots, 2) if lane_slots else 0,
        "races_with_six_snapshot_exhibition_times": complete_races,
        "races_total_with_snapshot": len(snapshots),
        "six_lane_snapshot_exhibition_coverage_percent": round(100 * complete_races / len(snapshots), 2) if snapshots else 0,
        "capture_minutes_before_deadline": {
            "min": offsets[0] if offsets else None,
            "median": offsets[len(offsets) // 2] if offsets else None,
            "max": offsets[-1] if offsets else None,
        },
    }


def feature_coverage(rows):
    fields = [
        "national_win_rate", "local_win_rate", "motor_top_2_percent",
        "average_start_timing", "age", "snapshot_exhibition_time",
    ]
    row_counts = {
        field: {
            "available_rows": sum(bool(str(row.get(field, "") or "").strip()) for row in rows),
            "missing_rows": sum(not str(row.get(field, "") or "").strip() for row in rows),
        }
        for field in fields
    }
    races = {}
    for row in rows:
        race_key = (row.get("date", ""), str(row.get("stadium_number", "")),
                    str(row.get("race_number", "")))
        races.setdefault(race_key, []).append(row)
    race_counts = {}
    for field in fields:
        complete = sum(
            len(items) == 6 and all(str(item.get(field, "") or "").strip() for item in items)
            for items in races.values()
        )
        race_counts[field] = {
            "races_with_six_values": complete,
            "races_total": len(races),
            "six_lane_complete_rate_percent": round(100 * complete / len(races), 2) if races else 0,
        }
    return {"row_level": row_counts, "race_level": race_counts}

keys_after = [key(row) for row in after]
duplicate_count = len(keys_after) - len(set(keys_after))
report = {
    "research_only": True,
    "live_prediction_model_changed": False,
    "real_archive_repair_executed_in_ephemeral_runner": True,
    "history_rows_before": len(before),
    "history_rows_after": len(after),
    "new_rows_added": len(after) - len(before),
    "duplicate_keys_after": duplicate_count,
    "base_field_missing_before": missing_before,
    "base_field_missing_after": missing_after,
    "base_field_values_filled": filled,
    "historical_feature_coverage_before": feature_coverage(before),
    "historical_feature_coverage_after": feature_coverage(after),
    "total_repairable_fields_filled": sum(filled.values()),\n    "snapshot_fields_filled": {field: filled[field] for field in snapshot_fields},
    "preexisting_nonempty_values_overwritten": len(overwritten),
    "protected_result_snapshot_values_changed": len(protected_changed),
    "collector_summary": collector_summary,
    "snapshot_exhibition_diagnostics": snapshot_diagnostics(),
}
print(json.dumps(report, ensure_ascii=False, indent=2))
if duplicate_count or overwritten or protected_changed:
    raise SystemExit("Repair safety validation failed")
if any(missing_after[f] > missing_before[f] for f in base_fields):
    raise SystemExit("Missing base-field count increased")
if len(after) < len(before):
    raise SystemExit("History row count unexpectedly decreased")
