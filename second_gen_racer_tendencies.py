#!/usr/bin/env python3
"""Research-only racer tendency diagnostics from timestamp-validated race history.

This is retrospective descriptive analysis, not a live prediction feature.
It never changes main.py or the live prediction output.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/racer_history.csv")
OUTPUT = Path("data/second_gen_racer_tendencies.csv")
SUMMARY = Path("data/second_gen_racer_tendencies_summary.json")

FIELDS = [
    "racer_number", "name", "scope", "stadium_number", "course_number",
    "starts", "first_count", "second_count", "third_count",
    "win_rate_percent", "top_2_percent", "top_3_percent",
    "average_finish", "average_result_st", "result_st_stddev",
    "fast_st_under_015_rate_percent", "average_pre_race_st",
    "average_exhibition_time", "course_change_count",
    "course_change_rate_percent", "sample_reliability",
    "first_date", "last_date",
]


def number(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def read_history():
    if not INPUT.exists():
        raise SystemExit("racer_history.csv is missing; run racer_history.py first.")
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def reliability(n):
    if n < 5:
        return "参考値"
    if n < 10:
        return "低"
    if n < 30:
        return "中"
    return "高"


def profile(key, rows):
    rows = sorted(rows, key=lambda r: (r.get("date", ""), r.get("stadium_number", ""), r.get("race_number", "")))
    places = [int(number(r.get("place_number"))) for r in rows
              if number(r.get("place_number")) is not None
              and 1 <= number(r.get("place_number")) <= 6]
    sts = [number(r.get("result_start_timing")) for r in rows]
    sts = [x for x in sts if x is not None and 0 < x <= 1]
    pre_st = [number(r.get("snapshot_start_timing")) for r in rows]
    pre_st = [x for x in pre_st if x is not None and 0 < x <= 1]
    exhibition = [number(r.get("snapshot_exhibition_time")) for r in rows]
    exhibition = [x for x in exhibition if x is not None and 0 < x <= 20]
    changes = 0
    change_samples = 0
    for row in rows:
        entry, course = number(row.get("entry_number")), number(row.get("course_number"))
        if entry is not None and course is not None:
            change_samples += 1
            changes += int(entry != course)

    starts = len(places)
    if not starts:
        return None
    racer_number, name, scope, stadium, course = key
    return {
        "racer_number": racer_number,
        "name": name,
        "scope": scope,
        "stadium_number": stadium,
        "course_number": course,
        "starts": starts,
        "first_count": sum(p == 1 for p in places),
        "second_count": sum(p == 2 for p in places),
        "third_count": sum(p == 3 for p in places),
        "win_rate_percent": round(sum(p == 1 for p in places) / starts * 100, 2),
        "top_2_percent": round(sum(p <= 2 for p in places) / starts * 100, 2),
        "top_3_percent": round(sum(p <= 3 for p in places) / starts * 100, 2),
        "average_finish": round(statistics.mean(places), 3),
        "average_result_st": round(statistics.mean(sts), 4) if sts else "",
        "result_st_stddev": round(statistics.pstdev(sts), 4) if len(sts) >= 2 else "",
        "fast_st_under_015_rate_percent": round(sum(x < 0.15 for x in sts) / len(sts) * 100, 2) if sts else "",
        "average_pre_race_st": round(statistics.mean(pre_st), 4) if pre_st else "",
        "average_exhibition_time": round(statistics.mean(exhibition), 3) if exhibition else "",
        "course_change_count": changes,
        "course_change_rate_percent": round(changes / change_samples * 100, 2) if change_samples else "",
        "sample_reliability": reliability(starts),
        "first_date": rows[0].get("date", ""),
        "last_date": rows[-1].get("date", ""),
    }


def main():
    history = read_history()
    if not history:
        raise SystemExit("racer_history.csv is empty.")
    groups = defaultdict(list)
    racer_names = {}
    for row in history:
        racer = str(row.get("racer_number", "")).strip()
        if not racer:
            continue
        name = str(row.get("name", "")).strip()
        racer_names[racer] = name or racer_names.get(racer, "")
        course = str(row.get("course_number", "")).strip()
        stadium = str(row.get("stadium_number", "")).strip()
        groups[(racer, name, "overall", "ALL", "ALL")].append(row)
        groups[(racer, name, "course", "ALL", course)].append(row)
        groups[(racer, name, "venue_course", stadium, course)].append(row)

    profiles = []
    for key, rows in groups.items():
        item = profile(key, rows)
        if item:
            profiles.append(item)
    profiles.sort(key=lambda r: (r["racer_number"], r["scope"], r["stadium_number"], r["course_number"]))

    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(profiles)

    by_scope = {}
    for scope in ("overall", "course", "venue_course"):
        items = [r for r in profiles if r["scope"] == scope]
        by_scope[scope] = {
            "profile_count": len(items),
            "sample_reliability_counts": {
                level: sum(r["sample_reliability"] == level for r in items)
                for level in ("参考値", "低", "中", "高")
            },
        }
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "source": "data/racer_history.csv; only rows created from timestamp-validated pre-deadline snapshots",
        "history_rows": len(history),
        "unique_racers": len(racer_names),
        "profile_rows": len(profiles),
        "scopes": by_scope,
        "metrics": [
            "finish-position rates", "average finish", "result ST mean and variability",
            "pre-race snapshot ST", "pre-race snapshot exhibition time",
            "entry-to-actual-course change rate",
        ],
        "caveat": "回顧的な選手傾向の記述統計。標本数・会場・コース構成の偏りがあり、単独で予想根拠や本番採用判断に使わない。予測利用にはレース日より前の履歴だけを使う時系列検証が必要。",
    }
    if len(profiles) != len({(r["racer_number"], r["scope"], r["stadium_number"], r["course_number"]) for r in profiles}):
        raise SystemExit("Duplicate racer tendency profile keys detected.")
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Racer tendency diagnostics: {len(racer_names)} racers, {len(profiles)} profiles")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
