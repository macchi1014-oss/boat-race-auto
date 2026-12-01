"""Research-only audit of timestamp-valid pre-race course snapshot coverage.

This script does not alter predictions. It measures how many of the six racers
have a usable preview course in the latest snapshot captured strictly before
the race deadline, from the forward-validation start date onward.
"""
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

JST = ZoneInfo("Asia/Tokyo")
DATA = Path("data")
SOURCE = DATA / "race_snapshots.jsonl"
START_DATE = "2026-12-02"
CSV_OUT = DATA / "second_gen_course_snapshot_coverage.csv"
JSON_OUT = DATA / "second_gen_course_snapshot_coverage.json"
FIELDS = [
    "date", "stadium_number", "race_number", "captured_at",
    "course_available_count", "preview_racer_count",
    "racers_course_available_count", "has_six_pre_race_courses",
]


def parse_dt(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JST)
        return dt.astimezone(JST)
    except ValueError:
        return None


def valid_course(value):
    try:
        number = int(value)
        return number if 1 <= number <= 6 else None
    except (TypeError, ValueError):
        return None


def main():
    latest = {}
    invalid_timestamp_rows = 0
    if SOURCE.exists():
        with SOURCE.open(encoding="utf-8") as handle:
            for line in handle:
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    continue
                date = str(item.get("date", ""))
                if date < START_DATE:
                    continue
                deadline = parse_dt(item.get("closed_at"))
                captured = parse_dt(item.get("captured_at"))
                if not deadline or not captured or captured >= deadline:
                    invalid_timestamp_rows += 1
                    continue
                key = (date, str(item.get("stadium_number", "")),
                       str(item.get("race_number", "")))
                if not all(key):
                    continue
                if key not in latest or captured > latest[key][0]:
                    latest[key] = (captured, item)

    rows = []
    total_preview_racers = 0
    total_course_values = 0
    total_snapshot_racer_course_values = 0
    course_counts = Counter()
    snapshot_racer_course_counts = Counter()
    for key, (captured, item) in sorted(latest.items()):
        preview_racers = (item.get("preview") or {}).get("racers") or {}
        snapshot_racers = item.get("racers") or {}
        available = 0
        snapshot_available = 0
        for entry in map(str, range(1, 7)):
            preview = preview_racers.get(entry) or {}
            course = valid_course(preview.get("course_number"))
            if course is not None:
                available += 1
                course_counts[str(course)] += 1
            racer = snapshot_racers.get(entry) or {}
            snapshot_course = valid_course(racer.get("course_number"))
            if snapshot_course is not None:
                snapshot_available += 1
                total_snapshot_racer_course_values += 1
                snapshot_racer_course_counts[str(snapshot_course)] += 1
        total_preview_racers += len(preview_racers)
        total_course_values += available
        rows.append({
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "captured_at": captured.isoformat(),
            "course_available_count": available,
            "preview_racer_count": len(preview_racers),
            "racers_course_available_count": snapshot_available,
            "has_six_pre_race_courses": int(available == 6),
        })

    DATA.mkdir(exist_ok=True)
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    races = len(rows)
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_deadline_snapshots_only": True,
        "course_source": "snapshot.preview.racers[].course_number",
        "validation_start_date": START_DATE,
        "races_with_valid_pre_deadline_snapshot": races,
        "races_with_six_pre_race_courses": sum(r["has_six_pre_race_courses"] for r in rows),
        "races_with_partial_course_data": sum(0 < r["course_available_count"] < 6 for r in rows),
        "races_with_zero_course_data": sum(r["course_available_count"] == 0 for r in rows),
        "preview_course_values_available": total_course_values,
        "preview_racer_objects": total_preview_racers,
        "raw_racer_course_values_available_diagnostic_only": total_snapshot_racer_course_values,
        "raw_racer_course_number_counts_diagnostic_only": dict(sorted(snapshot_racer_course_counts.items())),
        "preview_course_number_counts": dict(sorted(course_counts.items())),
        "invalid_or_missing_timestamp_records_ignored": invalid_timestamp_rows,
        "coverage_percent": round(100 * total_course_values / (races * 6), 2) if races else None,
        "caveat": "締切前スナップショットのコース情報の取得状況を監視する研究用集計。予測精度・回収率を示さず、本番予想には影響しない。",
    }
    JSON_OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
