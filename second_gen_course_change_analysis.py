#!/usr/bin/env python3
"""Research-only descriptive analysis of racer entry-to-course changes.

Uses data/racer_history.csv, whose pre-race fields originate from timestamp-
validated snapshots. Actual course and finishing result are retrospective.
Never changes live predictions.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/racer_history.csv")
OUT = Path("data/second_gen_course_change_analysis.csv")
RACER_OUT = Path("data/second_gen_racer_course_changes.csv")
RACER_DIRECTION_OUT = Path("data/second_gen_racer_course_directions.csv")
ELIGIBILITY_OUT = Path("data/second_gen_racer_course_direction_eligibility.csv")
SUMMARY = Path("data/second_gen_course_change_analysis.json")
FIELDS = [
    "group_type", "racer_number", "name", "entry_course", "actual_course",
    "change_direction", "starts", "changed_starts", "wins", "seconds", "thirds",
    "win_rate_percent", "top_2_percent", "top_3_percent", "average_finish",
    "average_result_st", "result_st_stddev", "sample_reliability"
]

def num(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None

def reliability(n):
    if n < 5: return "参考値"
    if n < 10: return "低"
    if n < 30: return "中"
    return "高"

def summarize(key, rows, group_type):
    places = [int(num(r.get("place_number"))) for r in rows
              if num(r.get("place_number")) is not None and 1 <= num(r.get("place_number")) <= 6]
    if not places:
        return None
    sts = [num(r.get("result_start_timing")) for r in rows]
    sts = [x for x in sts if x is not None and 0 < x <= 1]
    racer, name, entry, actual, direction = key
    n = len(places)
    return {
        "group_type": group_type, "racer_number": racer, "name": name,
        "entry_course": entry, "actual_course": actual, "change_direction": direction,
        "starts": n, "changed_starts": sum(entry != actual for _ in places),
        "wins": sum(p == 1 for p in places), "seconds": sum(p == 2 for p in places),
        "thirds": sum(p == 3 for p in places),
        "win_rate_percent": round(100 * sum(p == 1 for p in places) / n, 2),
        "top_2_percent": round(100 * sum(p <= 2 for p in places) / n, 2),
        "top_3_percent": round(100 * sum(p <= 3 for p in places) / n, 2),
        "average_finish": round(statistics.mean(places), 3),
        "average_result_st": round(statistics.mean(sts), 4) if sts else "",
        "result_st_stddev": round(statistics.pstdev(sts), 4) if len(sts) >= 2 else "",
        "sample_reliability": reliability(n),
    }

def main():
    if not INPUT.exists():
        raise SystemExit("racer_history.csv is missing; run racer_history.py first.")
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        history = list(csv.DictReader(f))
    if not history:
        raise SystemExit("racer_history.csv is empty.")
    aggregate, racer_groups, racer_direction_groups = defaultdict(list), defaultdict(list), defaultdict(list)
    valid_rows = 0
    for row in history:
        entry_n, actual_n = num(row.get("entry_number")), num(row.get("course_number"))
        place = num(row.get("place_number"))
        if entry_n is None or actual_n is None or place is None or not (1 <= entry_n <= 6 and 1 <= actual_n <= 6 and 1 <= place <= 6):
            continue
        entry, actual = str(int(entry_n)), str(int(actual_n))
        if actual == entry:
            direction = "unchanged"
        elif actual < entry:
            direction = "inner_shift"
        else:
            direction = "outer_shift"
        key = ("", "", entry, actual, direction)
        aggregate[key].append(row)
        racer_key = (str(row.get("racer_number", "")), str(row.get("name", "")), entry, actual, direction)
        racer_groups[racer_key].append(row)
        racer_direction_key = (str(row.get("racer_number", "")), str(row.get("name", "")), "ALL", "ALL", direction)
        racer_direction_groups[racer_direction_key].append(row)
        valid_rows += 1

    rows = []
    for key, items in aggregate.items():
        item = summarize(key, items, "transition")
        if item: rows.append(item)
    racer_rows = []
    for key, items in racer_groups.items():
        item = summarize(key, items, "racer_transition")
        if item: racer_rows.append(item)
    rows.sort(key=lambda x: (x["entry_course"], x["actual_course"]))
    racer_rows.sort(key=lambda x: (x["racer_number"], x["entry_course"], x["actual_course"]))
    racer_direction_rows = []
    for key, items in racer_direction_groups.items():
        item = summarize(key, items, "racer_direction")
        if item:
            item["changed_starts"] = item["starts"] if key[4] != "unchanged" else 0
            racer_direction_rows.append(item)
    racer_direction_rows.sort(key=lambda x: (x["racer_number"], x["change_direction"]))

    def overall(direction):
        items = [r for r in history
                 if num(r.get("entry_number")) is not None and num(r.get("course_number")) is not None
                 and 1 <= num(r.get("place_number") or 0) <= 6
                 and ((num(r.get("course_number")) == num(r.get("entry_number")) and direction == "unchanged")
                      or (num(r.get("course_number")) < num(r.get("entry_number")) and direction == "inner_shift")
                      or (num(r.get("course_number")) > num(r.get("entry_number")) and direction == "outer_shift"))]
        result = summarize(("", "", "ALL", "ALL", direction), items, direction) if items else None
        if result:
            result["changed_starts"] = result["starts"] if direction != "unchanged" else 0
        return result

    OUT.parent.mkdir(exist_ok=True)
    for path, data in ((OUT, rows), (RACER_OUT, racer_rows), (RACER_DIRECTION_OUT, racer_direction_rows)):
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(data)

    directions = {k: overall(k) for k in ("unchanged", "inner_shift", "outer_shift")}
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_descriptive": True,
        "source": "data/racer_history.csv; pre-race attributes are from timestamp-validated snapshots; course/outcome fields are retrospective",
        "valid_history_rows": valid_rows,
        "transition_groups": len(rows),
        "racer_transition_profiles": len(racer_rows),
        "racer_direction_profiles": len(racer_direction_rows),
        "racer_direction_profile_reliability": {
            direction: {
                "profiles": sum(r["change_direction"] == direction for r in racer_direction_rows),
                "at_least_5_starts": sum(r["change_direction"] == direction and r["starts"] >= 5 for r in racer_direction_rows),
                "at_least_10_starts": sum(r["change_direction"] == direction and r["starts"] >= 10 for r in racer_direction_rows),
                "at_least_30_starts": sum(r["change_direction"] == direction and r["starts"] >= 30 for r in racer_direction_rows),
            } for direction in ("unchanged", "inner_shift", "outer_shift")
        },
        "by_direction": directions,
        "caveat": "進入コース変更と成績の回顧的な記述統計。選手・会場・番組・枠番の偏りや交絡があり、因果関係や予測効果を示さない。少数標本の率は不安定。本番予想には未使用。",
    }
    # Explicit eligibility layer for future forward-only testing. This is NOT
    # permission to use the profile in live predictions.
    eligibility_rows = []
    for profile in racer_direction_rows:
        n = profile["starts"]
        if n < 5:
            tier = "reference_only"
        elif n < 10:
            tier = "low_sample"
        elif n < 30:
            tier = "provisional_forward_test"
        else:
            tier = "forward_test_candidate"
        eligibility_rows.append({
            "racer_number": profile["racer_number"],
            "name": profile["name"],
            "change_direction": profile["change_direction"],
            "starts": n,
            "wins": profile["wins"],
            "win_rate_percent": profile["win_rate_percent"],
            "top_2_percent": profile["top_2_percent"],
            "top_3_percent": profile["top_3_percent"],
            "average_finish": profile["average_finish"],
            "average_result_st": profile["average_result_st"],
            "sample_tier": tier,
            "minimum_starts_for_forward_test_candidate": 30,
            "live_prediction_feature_allowed": "false",
            "forward_validation_required": "true",
        })
    eligibility_fields = [
        "racer_number", "name", "change_direction", "starts", "wins",
        "win_rate_percent", "top_2_percent", "top_3_percent",
        "average_finish", "average_result_st", "sample_tier",
        "minimum_starts_for_forward_test_candidate",
        "live_prediction_feature_allowed", "forward_validation_required",
    ]
    with ELIGIBILITY_OUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=eligibility_fields)
        writer.writeheader()
        writer.writerows(eligibility_rows)

    summary["direction_profile_eligibility"] = {
        tier: sum(r["sample_tier"] == tier for r in eligibility_rows)
        for tier in ("reference_only", "low_sample", "provisional_forward_test", "forward_test_candidate")
    }
    summary["eligibility_policy"] = {
        "forward_test_candidate_minimum_starts": 30,
        "live_prediction_feature_allowed": False,
        "forward_validation_required": True,
        "note": "30走以上は将来の前向き検証候補を示すだけで、本番予想への採用許可ではない。",
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    if valid_rows == 0 or not rows or not racer_rows or not racer_direction_rows or not eligibility_rows:
        raise SystemExit("Course-change analysis produced no valid transition data.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Saved {len(rows)} transition groups, {len(racer_rows)} racer-transition profiles, and {len(eligibility_rows)} eligibility profiles.")

if __name__ == "__main__":
    main()
