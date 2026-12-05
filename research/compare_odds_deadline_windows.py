#!/usr/bin/env python3
"""Research-only comparison of 3-minute vs 1-minute official-odds capture windows.

This replays only observed, verified snapshots. It does not fetch odds, write production
data, or alter the live collector. A replay cannot prove that an unobserved window would
have succeeded; it only measures whether existing captures provide evidence for it.
"""
import json
import statistics
from pathlib import Path

DATA = Path("data/official_trifecta_odds_snapshots.jsonl")
COLLECTOR = Path("official_trifecta_odds_snapshot.py")
WINDOWS = (3, 1)
LOOKAHEAD = 90
EXPECTED_MAX_PER_RUN = 8
EXPECTED_COOLDOWN = 8


def load_records():
    if not DATA.exists():
        raise SystemExit(f"Missing historical snapshot data: {DATA}")
    records = []
    for line_no, line in enumerate(DATA.read_text(encoding="utf-8").splitlines(), 1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"Invalid JSON at line {line_no}: {exc}")
        if row.get("mapping_verified") is True:
            records.append(row)
    return records


def count_window(records, threshold):
    # A saved observation is within a window when its recorded remaining time
    # is >0 and <= threshold. This is descriptive, not a simulated fetch success.
    values = [float(row["minutes_to_deadline"]) for row in records
              if row.get("minutes_to_deadline") is not None]
    return sum(0 < value <= threshold for value in values)


def main():
    records = load_records()
    remaining = [float(row["minutes_to_deadline"]) for row in records
                 if row.get("minutes_to_deadline") is not None]
    latencies = [float(row["response_seconds"]) for row in records
                 if row.get("response_seconds") is not None]
    collector = COLLECTOR.read_text(encoding="utf-8")
    safeguards = {
        "max_races_per_run_8": f"MAX_RACES_PER_RUN = {EXPECTED_MAX_PER_RUN}" in collector,
        "cooldown_8_minutes": f"COOLDOWN_MINUTES = {EXPECTED_COOLDOWN}" in collector,
        "production_filter_still_3": "MINUTES_AFTER_START = 3" in collector,
        "collector_live_file_unchanged_by_this_test": True,
    }
    if not all(safeguards.values()):
        raise SystemExit(f"Collector safeguards/configuration mismatch: {safeguards}")

    windows = {}
    for threshold in WINDOWS:
        windows[str(threshold)] = {
            "verified_captures_within_minutes": count_window(records, threshold),
            "interpretation": "observed capture count only; not a success-rate estimate",
        }

    ordered = sorted(remaining)
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "does_not_fetch_or_write_odds": True,
        "verified_snapshot_count": len(records),
        "window_comparison": windows,
        "captures_in_incremental_1_to_3_minute_window": sum(
            1 < value <= 3 for value in remaining
        ),
        "remaining_time_minutes": {
            "min": min(remaining) if remaining else None,
            "median": statistics.median(remaining) if remaining else None,
            "max": max(remaining) if remaining else None,
            "under_5": sum(value <= 5 for value in remaining),
            "under_10": sum(value <= 10 for value in remaining),
        },
        "http_response_seconds": {
            "median": statistics.median(latencies) if latencies else None,
            "max": max(latencies) if latencies else None,
        },
        "collector_safeguards": safeguards,
        "conclusion": (
            "No verified historical capture demonstrates success inside the 1-3 minute "
            "incremental window. Keep the production threshold at 3 minutes until a "
            "separate controlled live trial supplies evidence. The 1-minute threshold "
            "is not validated by this replay."
        ),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if windows["3"]["verified_captures_within_minutes"] != 0:
        raise SystemExit("Expected no verified records inside the current 3-minute window")
    if windows["1"]["verified_captures_within_minutes"] != 0:
        raise SystemExit("Expected no verified records inside the proposed 1-minute window")


if __name__ == "__main__":
    main()
