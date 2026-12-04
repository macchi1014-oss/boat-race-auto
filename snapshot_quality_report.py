#!/usr/bin/env python3
"""Report pre-deadline racer snapshot signal coverage by time-to-deadline."""
import csv
import json
from collections import defaultdict
from pathlib import Path

DATA = Path("data")
SOURCE = DATA / "racer_snapshot_history.csv"
JSON_OUT = DATA / "snapshot_quality_report.json"
CSV_OUT = DATA / "snapshot_quality_by_window.csv"
FIELDS = ["course_number", "start_timing", "exhibition_time", "weight", "tilt_adjustment"]
WINDOWS = [
    ("0-5", 0, 5),
    ("5-10", 5, 10),
    ("10-15", 10, 15),
    ("15-30", 15, 30),
    ("30-60", 30, 60),
    ("60-120", 60, 120),
    ("120+", 120, float("inf")),
]


def pct(n, d):
    return round(100 * n / d, 2) if d else 0.0


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Snapshot history is missing: {SOURCE}")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit("Snapshot history is empty")

    seen = set()
    buckets = defaultdict(list)
    race_groups = defaultdict(list)
    invalid_deadlines = 0
    for row in rows:
        key = (row["date"], row["stadium_number"], row["race_number"],
               row["captured_at"], row["racer_number"])
        if key in seen:
            raise SystemExit(f"Duplicate snapshot observation: {key}")
        seen.add(key)
        try:
            minutes = float(row["minutes_before_deadline"])
        except (TypeError, ValueError):
            invalid_deadlines += 1
            continue
        if minutes <= 0:
            raise SystemExit(f"Post-deadline snapshot row: {key}")
        bucket = next(name for name, low, high in WINDOWS if low <= minutes < high)
        buckets[bucket].append(row)
        race_key = (row["date"], row["stadium_number"], row["race_number"], row["captured_at"])
        race_groups[race_key].append(row)

    report_rows = []
    for name, low, high in WINDOWS:
        subset = buckets[name]
        item = {"window": name, "observations": len(subset)}
        for field in FIELDS:
            count = sum(bool(r.get(field, "").strip()) for r in subset)
            item[field + "_filled"] = count
            item[field + "_coverage_percent"] = pct(count, len(subset))
        report_rows.append(item)

    complete_groups = sum(len(group) == 6 for group in race_groups.values())
    all_group_count = len(race_groups)
    total = len(rows)
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "source": str(SOURCE),
        "observation_rows": total,
        "unique_observations": len(seen),
        "race_capture_groups": all_group_count,
        "six_boat_capture_groups": complete_groups,
        "six_boat_group_rate_percent": pct(complete_groups, all_group_count),
        "invalid_deadline_rows": invalid_deadlines,
        "overall_field_coverage": {
            field: {"filled": sum(bool(r.get(field, "").strip()) for r in rows),
                    "percent": pct(sum(bool(r.get(field, "").strip()) for r in rows), total)}
            for field in FIELDS
        },
        "by_minutes_before_deadline": report_rows,
    }
    JSON_OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(report_rows[0]))
        writer.writeheader()
        writer.writerows(report_rows)
    print(json.dumps({
        "observation_rows": total,
        "race_capture_groups": all_group_count,
        "six_boat_capture_groups": complete_groups,
        "overall_field_coverage": report["overall_field_coverage"],
        "report": str(JSON_OUT),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
