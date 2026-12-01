#!/usr/bin/env python3
"""Research-only cross-tab of winning technique codes, winning course and winner ST.

Technique codes are retained as raw source codes. No code-to-label mapping is
assumed. All course/ST fields describe completed races and are labels only;
this script does not create prediction features or modify live predictions.
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

SOURCE = Path("data/racer_history.csv")
OUT_CSV = Path("data/second_gen_race_flow_cross_analysis.csv")
OUT_JSON = Path("data/second_gen_race_flow_cross_analysis.json")


def lane(value):
    try:
        n = int(float(value))
        return str(n) if 1 <= n <= 6 else ""
    except (TypeError, ValueError):
        return ""


def number(value):
    try:
        x = float(value)
        return x if 0 < x <= 1 else None
    except (TypeError, ValueError):
        return None


def st_band(value):
    if value is None:
        return "欠損"
    if value < 0.12:
        return "0.12未満"
    if value < 0.16:
        return "0.12-0.16"
    if value < 0.20:
        return "0.16-0.20"
    return "0.20以上"


def main():
    if not SOURCE.exists():
        raise SystemExit("data/racer_history.csv is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    races = defaultdict(list)
    for row in rows:
        key = (row.get("date", ""), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        if all(key):
            races[key].append(row)

    cross = Counter()
    course_totals = Counter()
    technique_totals = Counter()
    st_cross = Counter()
    inside_technique = Counter()
    sequence_cross = Counter()
    missing_technique = 0
    missing_winner_course = 0
    missing_winner_st = 0
    valid = 0
    race_segment = Counter()
    venue_technique = Counter()

    for key, participants in sorted(races.items()):
        finishers = []
        for row in participants:
            try:
                place = int(float(row.get("place_number", "")))
            except (TypeError, ValueError):
                continue
            if place in (1, 2, 3):
                finishers.append((place, row))
        if len(finishers) < 3:
            continue
        finishers.sort(key=lambda x: x[0])
        winner, second, third = [x[1] for x in finishers[:3]]
        valid += 1
        code = str(winner.get("technique_number", "")).strip()
        course = lane(winner.get("course_number"))
        st = number(winner.get("result_start_timing"))
        if not code:
            missing_technique += 1
            code = "欠損"
        else:
            technique_totals[code] += 1
        if not course:
            missing_winner_course += 1
            course = "欠損"
        else:
            course_totals[course] += 1
        if st is None:
            missing_winner_st += 1
        band = st_band(st)
        cross[(course, code)] += 1
        st_cross[(code, band)] += 1
        if course in {"1", "2"}:
            inside_technique[("内(1-2)", code)] += 1
        elif course in {"3", "4", "5", "6"}:
            inside_technique[("外(3-6)", code)] += 1
        second_course = lane(second.get("course_number")) or "欠損"
        third_course = lane(third.get("course_number")) or "欠損"
        sequence_cross[(course, second_course, third_course)] += 1
        race_no = int(key[2]) if key[2].isdigit() else 0
        segment = "R1-R4" if 1 <= race_no <= 4 else "R5-R8" if 5 <= race_no <= 8 else "R9-R12" if 9 <= race_no <= 12 else "other"
        race_segment[(segment, code)] += 1
        venue_technique[(key[1], code)] += 1

    output_rows = []
    for (course, code), count in sorted(cross.items()):
        denom = sum(n for (c, _), n in cross.items() if c == course)
        output_rows.append({
            "table": "winner_course_x_technique",
            "group_a": course, "group_b": code, "group_c": "",
            "count": count, "group_a_total": denom,
            "within_group_percent": round(100 * count / denom, 2) if denom else 0,
        })
    for (code, band), count in sorted(st_cross.items()):
        denom = technique_totals.get(code, 0) if code != "欠損" else missing_technique
        output_rows.append({
            "table": "technique_x_winner_st_band",
            "group_a": code, "group_b": band, "group_c": "",
            "count": count, "group_a_total": denom,
            "within_group_percent": round(100 * count / denom, 2) if denom else 0,
        })
    for (direction, code), count in sorted(inside_technique.items()):
        denom = sum(n for (d, _), n in inside_technique.items() if d == direction)
        output_rows.append({
            "table": "inside_outside_x_technique",
            "group_a": direction, "group_b": code, "group_c": "",
            "count": count, "group_a_total": denom,
            "within_group_percent": round(100 * count / denom, 2) if denom else 0,
        })
    for (segment, code), count in sorted(race_segment.items()):
        denom = sum(n for (s, _), n in race_segment.items() if s == segment)
        output_rows.append({
            "table": "race_segment_x_technique",
            "group_a": segment, "group_b": code, "group_c": "",
            "count": count, "group_a_total": denom,
            "within_group_percent": round(100 * count / denom, 2) if denom else 0,
        })
    for (course, second_course, third_course), count in sorted(sequence_cross.items()):
        output_rows.append({
            "table": "top3_course_sequence",
            "group_a": course, "group_b": second_course, "group_c": third_course,
            "count": count, "group_a_total": valid,
            "within_group_percent": round(100 * count / valid, 2) if valid else 0,
        })

    OUT_CSV.parent.mkdir(exist_ok=True)
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "table", "group_a", "group_b", "group_c", "count",
            "group_a_total", "within_group_percent"])
        writer.writeheader()
        writer.writerows(output_rows)

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "retrospective_labels_only": True,
        "technique_codes_are_raw_unmapped_values": True,
        "history_rows": len(rows),
        "valid_races_with_top_three": valid,
        "missing_technique_races": missing_technique,
        "missing_winner_course_races": missing_winner_course,
        "missing_winner_st_races": missing_winner_st,
        "winner_course_counts": dict(sorted(course_totals.items())),
        "winner_technique_code_counts": dict(sorted(technique_totals.items())),
        "winner_course_by_technique": {
            course: {code: cross[(course, code)] for c, code in sorted(cross) if c == course}
            for course in sorted(course_totals)
        },
        "technique_by_winner_st_band": {
            code: {band: st_cross[(code, band)] for c, band in sorted(st_cross) if c == code}
            for code in sorted(technique_totals)
        },
        "inside_outside_by_technique": {
            direction: {code: inside_technique[(direction, code)]
                        for d, code in sorted(inside_technique) if d == direction}
            for direction in ("内(1-2)", "外(3-6)")
            if any(d == direction for d, _ in inside_technique)
        },
        "race_segment_by_technique": {
            segment: {code: race_segment[(segment, code)]
                      for s, code in sorted(race_segment) if s == segment}
            for segment in ("R1-R4", "R5-R8", "R9-R12", "other")
            if any(s == segment for s, _ in race_segment)
        },
        "top3_course_sequence_count": len(sequence_cross),
        "csv_rows": len(output_rows),
        "caveats": [
            "Technique, actual course and result ST are known only after the race; they are labels for descriptive analysis, never pre-race predictors.",
            "Raw technique codes are not translated into labels because their mapping has not been independently verified.",
            "Cross-tab differences may reflect venue, class, entry order and racer selection confounding; they do not establish causation.",
            "Small cells must not be treated as reliable tendencies or deployed in live predictions."
        ]
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    if valid <= 0 or sum(course_totals.values()) + missing_winner_course != valid:
        raise SystemExit("Race count reconciliation failed")
    if sum(technique_totals.values()) + missing_technique != valid:
        raise SystemExit("Technique count reconciliation failed")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
