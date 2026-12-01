#!/usr/bin/env python3
"""Research-only audit: compare timestamped pre-deadline snapshot ST with actual result ST.

This is a retrospective measurement-quality audit, not a predictor. Result ST is
used only as the evaluation target. No live prediction fields are changed.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/racer_history.csv")
OUT_JSON = Path("data/second_gen_snapshot_st_accuracy.json")
OUT_CSV = Path("data/second_gen_snapshot_st_accuracy.csv")
MIN_ST = 0.0
MAX_ST = 1.0


def num(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def corr(xs, ys):
    if len(xs) < 2:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx <= 0 or vy <= 0:
        return None
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(vx * vy), 4)


def summarize(rows, predictor):
    pairs = []
    for row in rows:
        x, y = num(row.get(predictor)), num(row.get("result_start_timing"))
        if x is None or y is None or not (MIN_ST <= x <= MAX_ST and MIN_ST <= y <= MAX_ST):
            continue
        pairs.append((x, y))
    if not pairs:
        return {"samples": 0, "coverage_percent": 0.0}
    xs, ys = zip(*pairs)
    errors = [x - y for x, y in pairs]
    return {
        "samples": len(pairs),
        "mae_seconds": round(statistics.mean(abs(e) for e in errors), 5),
        "rmse_seconds": round(math.sqrt(statistics.mean(e * e for e in errors)), 5),
        "bias_seconds_snapshot_minus_result": round(statistics.mean(errors), 5),
        "correlation": corr(list(xs), list(ys)),
        "within_0_02_seconds_percent": round(100 * sum(abs(e) <= 0.02 for e in errors) / len(errors), 2),
        "within_0_05_seconds_percent": round(100 * sum(abs(e) <= 0.05 for e in errors) / len(errors), 2),
    }


def main():
    if not SOURCE.exists():
        raise SystemExit("racer_history.csv is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        history = list(csv.DictReader(handle))
    total = len(history)
    snapshot_rows = [r for r in history if r.get("snapshot_captured_at", "").strip()]
    valid_snapshot = [
        r for r in snapshot_rows
        if num(r.get("snapshot_start_timing")) is not None
        and MIN_ST <= num(r.get("snapshot_start_timing")) <= MAX_ST
    ]
    paired = [
        r for r in valid_snapshot
        if num(r.get("result_start_timing")) is not None
        and MIN_ST <= num(r.get("result_start_timing")) <= MAX_ST
    ]
    by_lane = defaultdict(list)
    by_actual_course = defaultdict(list)
    by_time_bucket = defaultdict(list)
    for row in paired:
        by_lane[str(row.get("entry_number", ""))].append(row)
        course = str(row.get("course_number", "")).strip()
        if course in {"1", "2", "3", "4", "5", "6"}:
            by_actual_course[course].append(row)
        minutes = num(row.get("snapshot_minutes_before_deadline"))
        if minutes is not None and minutes > 0:
            bucket = "0-10分前" if minutes <= 10 else "10-20分前" if minutes <= 20 else "20-30分前" if minutes <= 30 else "30分超前"
            by_time_bucket[bucket].append(row)

    output_rows = []
    for group_type, groups in (("entry_lane", by_lane), ("actual_course_retrospective", by_actual_course), ("snapshot_timing", by_time_bucket)):
        for key, items in sorted(groups.items()):
            result = summarize(items, "snapshot_start_timing")
            output_rows.append({
                "group_type": group_type, "group": key, **result
            })

    overall = summarize(paired, "snapshot_start_timing")
    average_baseline = summarize(paired, "average_start_timing")
    result = {
        "status": "completed" if paired else "insufficient_data",
        "research_only": True,
        "does_not_change_live_predictions": True,
        "pre_deadline_snapshot_predictor_only": True,
        "result_st_used_only_as_evaluation_target": True,
        "source_rows": total,
        "rows_with_timestamped_snapshot": len(snapshot_rows),
        "rows_with_valid_snapshot_st": len(valid_snapshot),
        "paired_snapshot_and_result_st_rows": len(paired),
        "snapshot_st_coverage_of_history_percent": round(100 * len(valid_snapshot) / total, 2) if total else 0,
        "paired_coverage_of_history_percent": round(100 * len(paired) / total, 2) if total else 0,
        "snapshot_st_vs_result_st": overall,
        "official_average_st_vs_result_st_reference": average_baseline,
        "by_entry_lane": {k: summarize(v, "snapshot_start_timing") for k, v in sorted(by_lane.items())},
        "by_actual_course_retrospective_only": {k: summarize(v, "snapshot_start_timing") for k, v in sorted(by_actual_course.items())},
        "by_snapshot_timing_bucket": {k: summarize(v, "snapshot_start_timing") for k, v in sorted(by_time_bucket.items())},
        "caveats": [
            "Snapshot ST is measured only when it came from a timestamped pre-deadline snapshot.",
            "Result ST is used only as the retrospective evaluation target, never as a same-race predictor.",
            "The comparison does not prove that snapshot ST improves trifecta ROI.",
            "Rows may be clustered by racer, venue, and race; uncertainty and sample composition matter.",
            "This audit does not alter main.py or live predictions."
        ]
    }
    OUT_JSON.parent.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        fields = ["group_type", "group", "samples", "mae_seconds", "rmse_seconds",
                  "bias_seconds_snapshot_minus_result", "correlation",
                  "within_0_02_seconds_percent", "within_0_05_seconds_percent"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
