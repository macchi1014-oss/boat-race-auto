#!/usr/bin/env python3
"""Research-only analysis linking winning racers, actual courses and technique codes.

Technique codes are kept as raw source values; no undocumented code-to-label
mapping is guessed. A race-level technique is attributed to the race winner,
not to every participant. No live prediction code is changed.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/racer_history.csv")
RACE_OUTPUT = Path("data/second_gen_race_flow_tendencies.csv")
RACER_OUTPUT = Path("data/second_gen_racer_technique_profiles.csv")
SUMMARY = Path("data/second_gen_race_flow_summary.json")


def read_rows():
    if not SOURCE.exists():
        raise SystemExit("racer_history.csv is missing.")
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def lane(value):
    try:
        number = int(float(value))
        return str(number) if 1 <= number <= 6 else ""
    except (TypeError, ValueError):
        return ""


def st_value(row):
    try:
        value = float(row.get("result_start_timing", ""))
        return value if 0 < value <= 1 else None
    except (TypeError, ValueError):
        return None


def main():
    rows = read_rows()
    races = defaultdict(list)
    for row in rows:
        key = (row.get("date", ""), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        if all(key):
            races[key].append(row)

    race_fields = [
        "date", "stadium_number", "race_number", "technique_code",
        "winner_racer_number", "winner_name", "winner_entry", "winner_course",
        "winner_result_st", "second_racer_number", "second_course", "second_result_st",
        "third_racer_number", "third_course", "third_result_st",
        "winner_was_inside_course", "winner_entry_to_course_change",
    ]
    race_rows = []
    racer_groups = defaultdict(list)
    technique_counts = defaultdict(int)
    missing_technique_races = 0
    valid_races = 0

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
        finishers.sort(key=lambda item: item[0])
        winner, second, third = [item[1] for item in finishers[:3]]
        technique = str(winner.get("technique_number", "")).strip()
        if not technique:
            missing_technique_races += 1
        else:
            technique_counts[technique] += 1
        valid_races += 1
        entry = lane(winner.get("entry_number"))
        course = lane(winner.get("course_number"))
        race_rows.append({
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "technique_code": technique,
            "winner_racer_number": winner.get("racer_number", ""),
            "winner_name": winner.get("name", ""),
            "winner_entry": entry, "winner_course": course,
            "winner_result_st": st_value(winner) if st_value(winner) is not None else "",
            "second_racer_number": second.get("racer_number", ""),
            "second_course": lane(second.get("course_number")),
            "second_result_st": st_value(second) if st_value(second) is not None else "",
            "third_racer_number": third.get("racer_number", ""),
            "third_course": lane(third.get("course_number")),
            "third_result_st": st_value(third) if st_value(third) is not None else "",
            "winner_was_inside_course": int(bool(course) and int(course) <= 2),
            "winner_entry_to_course_change": int(bool(entry and course) and entry != course),
        })
        if technique:
            racer_groups[(winner.get("racer_number", ""), winner.get("name", ""),
                          course, technique)].append(winner)

    racer_fields = [
        "racer_number", "name", "winner_course", "technique_code",
        "wins_with_technique", "average_winner_st", "first_date", "last_date",
    ]
    racer_rows = []
    for (number, name, course, technique), winners in sorted(racer_groups.items()):
        sts = [st_value(row) for row in winners]
        sts = [value for value in sts if value is not None]
        dates = sorted(row.get("date", "") for row in winners)
        racer_rows.append({
            "racer_number": number, "name": name, "winner_course": course,
            "technique_code": technique, "wins_with_technique": len(winners),
            "average_winner_st": round(sum(sts) / len(sts), 4) if sts else "",
            "first_date": dates[0] if dates else "",
            "last_date": dates[-1] if dates else "",
        })

    RACE_OUTPUT.parent.mkdir(exist_ok=True)
    for path, fields, data in (
        (RACE_OUTPUT, race_fields, race_rows),
        (RACER_OUTPUT, racer_fields, racer_rows),
    ):
        with path.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(data)

    winner_courses = defaultdict(int)
    for row in race_rows:
        if row["winner_course"]:
            winner_courses[row["winner_course"]] += 1
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "history_rows": len(rows),
        "valid_races_with_top_three": valid_races,
        "races_missing_technique_code": missing_technique_races,
        "technique_code_counts": dict(sorted(technique_counts.items())),
        "winner_course_counts": dict(sorted(winner_courses.items())),
        "winner_technique_profile_rows": len(racer_rows),
        "interpretation_rule": "Race-level technique is associated only with the winner. It is not copied as a personal action label onto all six racers.",
        "caveat": "Technique codes are raw source codes; labels are intentionally not inferred. Descriptive counts do not establish causation or predictive value. Use prior-date-only features for prediction and validate out of sample.",
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Race-flow tendency analysis: {valid_races} races, {len(racer_rows)} winner-technique profiles")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
