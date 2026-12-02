#!/usr/bin/env python3
"""Research-only comparison of pre-race course order against lane-1 and current axis.

Uses only timestamp-validated snapshot_course_number from racer_history.csv.
Finishing position is used only as the outcome label. No live predictions change.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
RERANK = Path("data/second_gen_winner_rerank_forward_validation.csv")
RERANK_SUMMARY = Path("data/second_gen_winner_rerank_forward_validation.json")
OUT = Path("data/second_gen_course_lane_baseline_audit.json")


def num(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def wilson(successes, total, z=1.96):
    if not total:
        return None
    p = successes / total
    den = 1 + z*z/total
    center = (p + z*z/(2*total))/den
    margin = z*math.sqrt((p*(1-p)+z*z/(4*total))/total)/den
    return [round(100*(center-margin), 2), round(100*(center+margin), 2)]


def metrics(rows):
    n = len(rows)
    if not n:
        return {"races": 0}
    output = {"races": n}
    for key in ("lane1", "course1", "current_axis"):
        hits = sum(r[key] == r["winner"] for r in rows)
        output[key] = {
            "top1_percent": round(100*hits/n, 2),
            "top1_hits": hits,
            "top1_wilson_95_percent": wilson(hits, n),
        }
    for key in ("course_order", "current_top4"):
        hits = sum(r["winner"] in r[key] for r in rows)
        output[key] = {"top4_percent": round(100*hits/n, 2), "top4_hits": hits}
    return output


def main():
    for path in (HISTORY, RERANK, RERANK_SUMMARY):
        if not path.exists():
            raise SystemExit(f"Missing required input: {path}")
    summary = json.loads(RERANK_SUMMARY.read_text(encoding="utf-8"))
    train_dates, test_dates = set(summary["train_dates"]), set(summary["test_dates"])
    current = {}
    for row in read_csv(RERANK):
        key = (row["date"], str(row["stadium_number"]), str(row["race_number"]))
        current[key] = row

    groups = defaultdict(list)
    for row in read_csv(HISTORY):
        key = (row.get("date", ""), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        if all(key):
            groups[key].append(row)

    train, test = [], []
    excluded = {"not_six_racers": 0, "missing_or_duplicate_course": 0,
                "missing_winner": 0, "missing_current_axis": 0}
    venue_test = defaultdict(list)
    for key, entrants in groups.items():
        if len(entrants) != 6:
            excluded["not_six_racers"] += 1
            continue
        course_by_lane = {}
        for row in entrants:
            lane = str(row.get("entry_number", "")).strip()
            course = num(row.get("snapshot_course_number"))
            if course is None:
                course = num(row.get("race_preview_course_number"))
            if not lane or course is None or course not in range(1, 7):
                course_by_lane = {}
                break
            course_by_lane[lane] = int(course)
        if len(course_by_lane) != 6 or set(course_by_lane.values()) != set(range(1, 7)):
            excluded["missing_or_duplicate_course"] += 1
            continue
        winners = [str(row.get("entry_number", "")).strip() for row in entrants
                   if num(row.get("place_number")) == 1]
        if len(winners) != 1:
            excluded["missing_winner"] += 1
            continue
        pred = current.get(key)
        if not pred or not pred.get("current_axis"):
            excluded["missing_current_axis"] += 1
            continue
        course_order = sorted(course_by_lane, key=lambda lane: (course_by_lane[lane], int(lane)))
        current_top4 = [x.strip() for x in (pred.get("current_top4") or "").split(";") if x.strip()]
        row = {
            "date": key[0], "venue": key[1], "winner": winners[0],
            "lane1": "1",
            "course1": next(lane for lane, course in course_by_lane.items() if course == 1),
            "current_axis": str(pred["current_axis"]),
            "course_order": course_order[:4],
            "current_top4": current_top4,
        }
        if key[0] in train_dates:
            train.append(row)
        elif key[0] in test_dates:
            test.append(row)
            venue_test[key[1]].append(row)

    if not train or not test:
        raise SystemExit("Course/lane baseline audit has an empty chronological split")
    venue_summary = {
        venue: metrics(rows) for venue, rows in sorted(venue_test.items(), key=lambda x: int(x[0]))
    }
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_deadline_snapshot_course_only": True,
        "outcomes_used_only_as_labels": True,
        "train_dates": sorted(train_dates),
        "test_dates": sorted(test_dates),
        "train": metrics(train),
        "test": metrics(test),
        "test_by_venue": venue_summary,
        "excluded_race_counts": excluded,
        "caveats": [
            "Course-1 and lane-1 are simple reference baselines, not optimized models.",
            "The course-only top-four order is the six snapshot course numbers sorted ascending.",
            "The holdout is short and course-complete races are a selected subset; results are exploratory.",
            "Only timestamp-validated pre-deadline snapshot_course_number is used as a predictor.",
        ],
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["test"]["races"] != summary["selected_test_metrics"]["eligible_races"]:
        raise SystemExit("Eligible course race count does not match the forward-validation audit")


if __name__ == "__main__":
    main()
