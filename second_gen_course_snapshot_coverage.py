"""Research-only audit of strictly pre-deadline course snapshot coverage.

Reports both the latest snapshot per race and coverage by minutes remaining
until the deadline. It never backfills preview fields from final race data and
does not affect live predictions.
"""
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

JST = ZoneInfo("Asia/Tokyo")
DATA = Path("data")
SOURCES = (DATA / "race_snapshots.jsonl", DATA / "race_snapshots_fast.jsonl")
START_DATE = "2026-12-02"
CSV_OUT = DATA / "second_gen_course_snapshot_coverage.csv"
JSON_OUT = DATA / "second_gen_course_snapshot_coverage.json"
TIMING_CSV_OUT = DATA / "second_gen_course_snapshot_timing.csv"
FIELDS = [
    "date", "stadium_number", "race_number", "captured_at",
    "minutes_before_deadline", "timing_bucket",
    "course_available_count", "preview_racer_count",
    "racers_course_available_count", "has_six_pre_race_courses",
]
BUCKETS = ("0-10分前", "10-20分前", "20-30分前", "30分超前")


def parse_dt(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JST)
        return dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def valid_course(value):
    try:
        number = int(value)
        return number if 1 <= number <= 6 else None
    except (TypeError, ValueError):
        return None


def timing_bucket(minutes):
    if minutes <= 10:
        return BUCKETS[0]
    if minutes <= 20:
        return BUCKETS[1]
    if minutes <= 30:
        return BUCKETS[2]
    return BUCKETS[3]


def measure(item, captured, deadline):
    preview_racers = (item.get("preview") or {}).get("racers") or {}
    snapshot_racers = item.get("racers") or {}
    available = 0
    snapshot_available = 0
    for entry in map(str, range(1, 7)):
        preview = preview_racers.get(entry) or {}
        if valid_course(preview.get("course_number")) is not None:
            available += 1
        racer = snapshot_racers.get(entry) or {}
        if valid_course(racer.get("course_number")) is not None:
            snapshot_available += 1
    minutes = (deadline - captured).total_seconds() / 60
    return {
        "date": str(item.get("date", "")),
        "stadium_number": str(item.get("stadium_number", "")),
        "race_number": str(item.get("race_number", "")),
        "captured_at": captured.isoformat(),
        "minutes_before_deadline": round(minutes, 2),
        "timing_bucket": timing_bucket(minutes),
        "course_available_count": available,
        "preview_racer_count": len(preview_racers),
        "racers_course_available_count": snapshot_available,
        "has_six_pre_race_courses": int(available == 6),
    }


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def summarize_bucket(label, latest_rows, raw_snapshot_count):
    races = len(latest_rows)
    course_values = sum(row["course_available_count"] for row in latest_rows)
    total_slots = races * 6
    return {
        "timing_bucket": label,
        "snapshot_records": raw_snapshot_count,
        "races_with_snapshot": races,
        "preview_course_values_available": course_values,
        "possible_course_values": total_slots,
        "course_coverage_percent": round(100 * course_values / total_slots, 2) if total_slots else None,
        "races_with_six_pre_race_courses": sum(row["has_six_pre_race_courses"] for row in latest_rows),
        "races_with_partial_course_data": sum(0 < row["course_available_count"] < 6 for row in latest_rows),
        "races_with_zero_course_data": sum(row["course_available_count"] == 0 for row in latest_rows),
    }


def main():
    latest = {}
    latest_by_bucket = {label: {} for label in BUCKETS}
    raw_bucket_counts = Counter()
    invalid_timestamp_rows = 0

    for source in SOURCES:
        if not source.exists():
            continue
        with source.open(encoding="utf-8") as handle:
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

                row = measure(item, captured, deadline)
                bucket = row["timing_bucket"]
                raw_bucket_counts[bucket] += 1
                current = latest_by_bucket[bucket].get(key)
                if current is None or captured > current[0]:
                    latest_by_bucket[bucket][key] = (captured, row)

                current_latest = latest.get(key)
                if current_latest is None or captured > current_latest[0]:
                    latest[key] = (captured, row)

    latest_rows = [value[1] for _, value in sorted(latest.items())]
    timing_rows = []
    timing_summary = []
    for label in BUCKETS:
        bucket_rows = [
            value[1] for _, value in sorted(latest_by_bucket[label].items())
        ]
        timing_rows.extend(bucket_rows)
        timing_summary.append(
            summarize_bucket(label, bucket_rows, raw_bucket_counts[label])
        )

    DATA.mkdir(exist_ok=True)
    write_csv(CSV_OUT, latest_rows)
    write_csv(TIMING_CSV_OUT, timing_rows)

    total_preview_racers = sum(row["preview_racer_count"] for row in latest_rows)
    total_course_values = sum(row["course_available_count"] for row in latest_rows)
    total_snapshot_racer_course_values = sum(
        row["racers_course_available_count"] for row in latest_rows
    )
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_deadline_snapshots_only": True,
        "course_source": "snapshot.preview.racers[].course_number",
        "validation_start_date": START_DATE,
        "races_with_valid_pre_deadline_snapshot": len(latest_rows),
        "races_with_six_pre_race_courses": sum(row["has_six_pre_race_courses"] for row in latest_rows),
        "races_with_partial_course_data": sum(0 < row["course_available_count"] < 6 for row in latest_rows),
        "races_with_zero_course_data": sum(row["course_available_count"] == 0 for row in latest_rows),
        "preview_course_values_available": total_course_values,
        "preview_racer_objects": total_preview_racers,
        "raw_racer_course_values_available_diagnostic_only": total_snapshot_racer_course_values,
        "invalid_or_missing_timestamp_records_ignored": invalid_timestamp_rows,
        "coverage_percent": round(100 * total_course_values / (len(latest_rows) * 6), 2) if latest_rows else None,
        "timing_bucket_method": "各レース・各時間帯で最も締切に近い有効な締切前スナップショットを採用。時間帯は0-10、10-20、20-30、30分超。",
        "timing_bucket_summary": timing_summary,
        "caveat": "締切前スナップショットのコース情報の取得状況を監視する研究用集計。予測精度・回収率を示さず、本番予想には影響しない。",
    }
    JSON_OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
