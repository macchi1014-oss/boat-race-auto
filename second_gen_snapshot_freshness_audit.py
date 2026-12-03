#!/usr/bin/env python3
"""Research-only audit of pre-deadline snapshot freshness and field coverage."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/racer_history.csv")
OUT_JSON = Path("data/second_gen_snapshot_freshness_audit.json")
OUT_CSV = Path("data/second_gen_snapshot_freshness_audit.csv")
LIMITS = (5, 10, 20, 30, 60)


def main():
    if not SOURCE.exists():
        raise SystemExit("racer_history.csv is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    races = defaultdict(list)
    for row in rows:
        key = (row["date"], row["stadium_number"], row["race_number"])
        races[key].append(row)

    details = []
    for key, boats in sorted(races.items()):
        by_entry = {str(boat.get("entry_number", "")).strip(): boat for boat in boats}
        six_entries = all(str(n) in by_entry for n in range(1, 7))
        six_boats = [by_entry[str(n)] for n in range(1, 7)] if six_entries else []
        ages = []
        for boat in six_boats:
            try:
                value = float(boat.get("snapshot_minutes_before_deadline", ""))
                if value > 0:
                    ages.append(value)
            except (TypeError, ValueError):
                pass
        # Use the OLDEST of the six entrant snapshots: every boat must meet
        # the freshness cutoff for the race to qualify.
        age = max(ages) if len(ages) == 6 else None
        details.append({
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "result_boats": len(boats), "snapshot_boats": len(ages),
            "stalest_boat_snapshot_age_minutes": round(age, 2) if age is not None else "",
            "has_six_snapshot_boats": int(six_entries and len(ages) == 6),
            "has_six_exhibition_times": int(six_entries and sum(bool(x.get("snapshot_exhibition_time")) for x in six_boats) == 6),
            "has_six_snapshot_courses": int(six_entries and sum(bool(x.get("snapshot_course_number")) for x in six_boats) == 6),
            "has_six_snapshot_start_timings": int(six_entries and sum(bool(x.get("snapshot_start_timing")) for x in six_boats) == 6),
        })

    summaries = []
    for limit in LIMITS:
        eligible = [r for r in details if r["stalest_boat_snapshot_age_minutes"] != ""
                    and float(r["stalest_boat_snapshot_age_minutes"]) <= limit
                    and r["has_six_snapshot_boats"]]
        summaries.append({
            "max_age_minutes": limit,
            "races_with_six_snapshot_boats": len(eligible),
            "six_exhibition_time_races": sum(r["has_six_exhibition_times"] for r in eligible),
            "six_course_races": sum(r["has_six_snapshot_courses"] for r in eligible),
            "six_numeric_st_races": sum(r["has_six_snapshot_start_timings"] for r in eligible),
        })

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_deadline_snapshots_only": True,
        "age_is_minutes_before_deadline": True,
        "history_rows": len(rows),
        "race_count": len(details),
        "races_with_six_snapshot_boats": sum(r["has_six_snapshot_boats"] for r in details),
        "races_with_no_snapshot_boats": sum(r["snapshot_boats"] == 0 for r in details),
        "freshness_thresholds": summaries,
        "caveat": "A race is counted only when all six result entrants have a timestamp-valid snapshot. This is a coverage audit, not a profitability backtest."
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = list(details[0]) if details else []
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(details)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
