#!/usr/bin/env python3
"""Audit timestamp-valid pre-race ST values, keeping flying-start markers separate."""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
JSON_OUT = Path("data/second_gen_snapshot_st_quality.json")
CSV_OUT = Path("data/second_gen_snapshot_st_quality.csv")

def number(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None

def main():
    if not HISTORY.exists():
        raise SystemExit("Missing racer history")
    with HISTORY.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    required = {"snapshot_start_timing", "snapshot_start_timing_source", "snapshot_flying_flag"}
    if not rows or not required.issubset(rows[0]):
        raise SystemExit("Racer history does not contain separated ST/F marker fields")
    groups = defaultdict(list)
    totals = {"history_rows": len(rows), "snapshot_observed_rows": 0, "valid_numeric_st_rows": 0, "flying_marker_rows": 0, "missing_st_rows": 0, "out_of_range_numeric_rows": 0, "negative_numeric_rows": 0}
    for row in rows:
        raw = (row.get("snapshot_start_timing_source") or "").strip().upper()
        value = number(row.get("snapshot_start_timing"))
        flag = str(row.get("snapshot_flying_flag") or "").strip()
        observed = bool(raw or value is not None or flag)
        if not observed:
            continue
        totals["snapshot_observed_rows"] += 1
        if flag == "1" or raw.startswith("F"):
            totals["flying_marker_rows"] += 1
        elif value is None:
            totals["missing_st_rows"] += 1
        elif value < 0:
            totals["negative_numeric_rows"] += 1
        elif value > 1.0:
            totals["out_of_range_numeric_rows"] += 1
        else:
            totals["valid_numeric_st_rows"] += 1
            course = str(row.get("snapshot_course_number") or row.get("entry_number") or "unknown")
            groups[course].append(value)
    if totals["negative_numeric_rows"]:
        raise SystemExit("Negative F-coded value leaked into numeric snapshot ST")
    if totals["out_of_range_numeric_rows"]:
        raise SystemExit("Out-of-range numeric snapshot ST found; review source parsing")
    course_rows = []
    for course in sorted(groups, key=lambda x: (not x.isdigit(), int(x) if x.isdigit() else x)):
        values = groups[course]
        course_rows.append({"course": course, "valid_numeric_st_rows": len(values), "mean_numeric_st": round(statistics.mean(values), 4), "min_numeric_st": round(min(values), 4), "max_numeric_st": round(max(values), 4)})
    summary = {"research_only": True, "does_not_change_live_predictions": True, "strictly_pre_deadline_snapshot_source": True, "flying_start_marker_separated_from_numeric_st": True, "numeric_st_range_seconds": [0, 1.0], **totals, "course_numeric_st_summary": course_rows, "caveats": ["F.XX is retained as a separate flying-start flag and excluded from numeric ST means.", "Only timestamp-validated pre-deadline snapshot fields are analyzed.", "Late start timings above 0.30 seconds are retained; the audit only flags values above 1.00 seconds.", "This audit does not change production prediction features or ticket construction."]}
    JSON_OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=["course", "valid_numeric_st_rows", "mean_numeric_st", "min_numeric_st", "max_numeric_st"])
        writer.writeheader()
        writer.writerows(course_rows)
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
