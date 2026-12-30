#!/usr/bin/env python3
"""Research-only, leakage-safe exhibition ablation for course-aware six-ticket scoring.

Compares the same races and same six-ticket generator with exhibition time on/off.
Course-order and prior racer/course win-rate weights are selected on earlier dates
only, then frozen for the chronological holdout. No live prediction files change.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

import second_gen_backtest as engine

HISTORY = Path("data/racer_history.csv")
RESULTS = Path("data/race_results.csv")
OUT = Path("data/course_exhibition_ablation_validation.json")
START_DATE = "2026-12-02"
COURSE_WEIGHTS = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0)
RATE_WEIGHTS = (0.0, 0.5, 1.0, 1.5, 2.0)
BASE = [
    ("national_win_rate", True, 2, 6),
    ("local_win_rate", True, 1, 6),
    ("motor_top_2_percent", True, 2, 6),
    ("average_start_timing", False, 1, 6),
]


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def valid_course(value):
    n = engine.number(value)
    return int(n) if n is not None and int(n) in range(1, 7) else None


def make_score(boats, course_order_weight=0.0, course_rate_weight=0.0,
               include_exhibition=True):
    scores = {str(i): 0.0 for i in range(1, 7)}
    metrics = list(BASE)
    if include_exhibition:
        metrics.append(("second_gen_exhibition_time", False, 2, 6))
    used = 0
    for field, higher, weight, minimum in metrics:
        points = engine.rank_points(boats, field, higher, weight, minimum)
        if points:
            used += 1
            for lane, value in points.items():
                scores[lane] += value

    courses = {lane: boat.get("_target_course") for lane, boat in boats.items()}
    complete = (all(courses.values()) and
                set(courses.values()) == set(range(1, 7)))
    if course_order_weight and complete:
        order = sorted(courses, key=lambda lane: (courses[lane], int(lane)))
        for index, lane in enumerate(order):
            scores[lane] += (6 - index) * course_order_weight
        used += 1

    rates = {lane: boat.get("_prior_course_win_rate")
             for lane, boat in boats.items()}
    if course_rate_weight and all(value is not None for value in rates.values()):
        order = sorted(rates, key=lambda lane: (-rates[lane], int(lane)))
        for index, lane in enumerate(order):
            scores[lane] += (6 - index) * course_rate_weight
        used += 1

    if used < 3:
        return None
    top4 = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = []
    from itertools import permutations
    for first, second, third in permutations(top4, 3):
        total = scores[first] * 3 + scores[second] * 2 + scores[third]
        combos.append((total, first, second, third))
    combos.sort(key=lambda item: (-item[0], int(item[1]),
                                  int(item[2]), int(item[3])))
    main = combos[:3]
    axis = main[0][1]
    main_set = {"-".join(item[1:]) for item in main}
    backup = []
    for item in combos:
        combo = "-".join(item[1:])
        if item[1] == axis or combo in main_set:
            continue
        backup.append(item)
        if len(backup) == 3:
            break
    tickets = ["-".join(item[1:]) for item in main + backup]
    if len(tickets) != 6 or len(set(tickets)) != 6:
        return None
    return tickets


def metric(rows):
    n = len(rows)
    hits = [row for row in rows if row["hit"]]
    stake = n * 600
    returned = sum(row["payout"] for row in hits)
    return {
        "races": n,
        "hits": len(hits),
        "hit_rate_percent": round(100 * len(hits) / n, 2) if n else 0.0,
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if stake else 0.0,
    }


def evaluate(rows, cw, rw, include_exhibition):
    scored = []
    for row in rows:
        tickets = make_score(row["boats"], cw, rw, include_exhibition)
        if tickets is None:
            raise RuntimeError("A race fell out of the frozen paired sample")
        scored.append({"hit": row["actual"] in tickets,
                       "payout": row["payout"]})
    return metric(scored)


def main():
    history = read(HISTORY)
    results = read(RESULTS)
    payouts = {key(row): (row.get("winning_combination", ""),
                          engine.number(row.get("payout_yen")))
               for row in results if row.get("date")}

    by_date = defaultdict(list)
    for row in history:
        if row.get("date"):
            by_date[row["date"]].append(row)

    racer_course = defaultdict(lambda: [0, 0])
    records = []
    for date in sorted(by_date):
        todays = by_date[date]
        races = defaultdict(list)
        for row in todays:
            races[key(row)].append(row)

        if date >= START_DATE:
            for race_key, field in races.items():
                if len(field) != 6:
                    continue
                actual, payout = payouts.get(race_key, ("", None))
                if not actual or payout is None or payout <= 0:
                    continue
                boats = {}
                courses = []
                for row in field:
                    lane = engine.lane_key(row.get("entry_number"))
                    racer = engine.lane_key(row.get("racer_number"))
                    course = valid_course(row.get("snapshot_course_number"))
                    if course is None:
                        course = None
                    if lane not in {"1", "2", "3", "4", "5", "6"} or not racer:
                        boats = {}
                        break
                    prior = racer_course[(racer, course)] if course else [0, 0]
                    boat = dict(row)
                    boat["second_gen_exhibition_time"] = engine.number(
                        row.get("snapshot_exhibition_time"))
                    boat["_target_course"] = course
                    boat["_prior_course_win_rate"] = (
                        (prior[1] + 2.0) / (prior[0] + 12.0)
                        if course else None)
                    boats[lane] = boat
                    courses.append(course)
                if len(boats) != 6:
                    continue
                # Require eligibility in both modes to guarantee identical races.
                if (make_score(boats, include_exhibition=True) is None or
                        make_score(boats, include_exhibition=False) is None):
                    continue
                records.append({
                    "date": date, "key": race_key, "boats": boats,
                    "actual": actual, "payout": int(payout),
                    "complete_course": (len(courses) == 6 and
                        all(courses) and set(courses) == set(range(1, 7))),
                })

        # Add the entire target date only after all same-day features are frozen.
        for row in todays:
            racer = engine.lane_key(row.get("racer_number"))
            course = valid_course(row.get("snapshot_course_number"))
            if course is None:
                course = valid_course(row.get("entry_number"))
            place = engine.number(row.get("place_number"))
            if racer and course and place is not None and 1 <= place <= 6:
                stat = racer_course[(racer, course)]
                stat[0] += 1
                stat[1] += int(place == 1)

    dates = sorted({row["date"] for row in records})
    if len(dates) < 4:
        raise SystemExit("Insufficient calendar dates for chronological split")
    cut = max(1, min(len(dates) - 1, int(len(dates) * 0.70)))
    train_dates, test_dates = set(dates[:cut]), set(dates[cut:])
    train = [r for r in records if r["date"] in train_dates and r["complete_course"]]
    test = [r for r in records if r["date"] in test_dates and r["complete_course"]]
    if len(train) < 300 or len(test) < 200:
        raise SystemExit(f"Insufficient complete-course sample: train={len(train)}, test={len(test)}")

    results_out = {}
    for include_exhibition, name in ((True, "exhibition_on"),
                                     (False, "exhibition_off")):
        best_course = None
        for cw in COURSE_WEIGHTS:
            score = evaluate(train, cw, 0.0, include_exhibition)
            candidate = (score["roi_percent"], score["hit_rate_percent"], -cw)
            if best_course is None or candidate > best_course[0]:
                best_course = (candidate, cw, score)

        best_combo = None
        for cw in COURSE_WEIGHTS:
            for rw in RATE_WEIGHTS:
                if cw == 0 and rw == 0:
                    continue
                score = evaluate(train, cw, rw, include_exhibition)
                candidate = (score["roi_percent"], score["hit_rate_percent"],
                             -(cw + rw))
                if best_combo is None or candidate > best_combo[0]:
                    best_combo = (candidate, cw, rw, score)

        results_out[name] = {
            "baseline": {"test": evaluate(test, 0.0, 0.0, include_exhibition)},
            "course_order": {
                "selected_weight": best_course[1],
                "train": best_course[2],
                "test": evaluate(test, best_course[1], 0.0, include_exhibition),
            },
            "course_and_history": {
                "selected_course_order_weight": best_combo[1],
                "selected_prior_course_rate_weight": best_combo[2],
                "train": best_combo[3],
                "test": evaluate(test, best_combo[1], best_combo[2],
                                 include_exhibition),
            },
        }

    output = {
        "status": "completed",
        "research_only": True,
        "live_model_changed_false": True,
        "strict_prior_calendar_date_features": True,
        "same_race_sample_for_exhibition_ablation": True,
        "whole_date_chronological_split": True,
        "weights_selected_on_train_only": True,
        "date_range": [dates[0], dates[-1]],
        "train_dates": sorted(train_dates),
        "test_dates": sorted(test_dates),
        "train_races": len(train),
        "test_races": len(test),
        "paired_races": len(records),
        "test_incomplete_course_excluded": sum(
            1 for r in records if r["date"] in test_dates and not r["complete_course"]),
        "results": results_out,
        "caveats": [
            "Research scoring uses the existing second-generation rank_points and six-ticket ordering.",
            "The same complete-course holdout races are used for exhibition-on and exhibition-off.",
            "Course weights are selected only on earlier dates and frozen on the later holdout.",
            "Hypothetical stake is six tickets x 100 yen; payout is counted once per winning combination.",
            "Short current-history window and non-positive holdout ROI do not support production adoption.",
        ],
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
