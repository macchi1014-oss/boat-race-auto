#!/usr/bin/env python3
"""Research-only exact six-ticket comparison of course signals.

All racer/course ability features use rows strictly before the target calendar date.
Current-race snapshot course is used only as a pre-race input; finish and payout
are labels only. No live prediction files or main.py are modified.
"""
import csv, json, math, statistics
from collections import defaultdict
from itertools import permutations
from pathlib import Path

import second_gen_backtest as engine

HISTORY = Path("data/racer_history.csv")
RESULTS = Path("data/race_results.csv")
OUT_JSON = Path("data/course_signal_ticket_validation.json")
OUT_CSV = Path("data/course_signal_ticket_validation.csv")
START_DATE = "2026-12-02"
BASE = [
    ("national_win_rate", True, 2, 6),
    ("local_win_rate", True, 1, 6),
    ("motor_top_2_percent", True, 2, 6),
    ("average_start_timing", False, 1, 6),
    ("second_gen_exhibition_time", False, 2, 6),
]
COURSE_WEIGHTS = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0)
RATE_WEIGHTS = (0.0, 0.5, 1.0, 1.5, 2.0)


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def key(r):
    return (r.get("date", ""), str(r.get("stadium_number", "")), str(r.get("race_number", "")))


def valid_course(v):
    try:
        x = int(float(v))
        return x if 1 <= x <= 6 else None
    except (TypeError, ValueError):
        return None


def make_score(boats, course_order_weight=0.0, course_rate_weight=0.0):
    scores = {str(i): 0.0 for i in range(1, 7)}
    used = 0
    for field, higher, weight, minimum in BASE:
        pts = engine.rank_points(boats, field, higher, weight, minimum)
        if pts:
            used += 1
            for lane, value in pts.items():
                scores[lane] += value
    course_values = {lane: b.get("_target_course") for lane, b in boats.items()}
    complete = all(course_values.values()) and set(course_values.values()) == set(range(1, 7))
    if course_order_weight and complete:
        order = sorted(course_values, key=lambda lane: (course_values[lane], int(lane)))
        for idx, lane in enumerate(order):
            scores[lane] += (6 - idx) * course_order_weight
        used += 1
    if course_rate_weight:
        values = {lane: b.get("_prior_course_win_rate") for lane, b in boats.items()}
        if all(v is not None for v in values.values()):
            ordered = sorted(values, key=lambda lane: (-values[lane], int(lane)))
            for idx, lane in enumerate(ordered):
                scores[lane] += (6 - idx) * course_rate_weight
            used += 1
    if used < 3:
        return None
    top4 = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = [(scores[a]*3 + scores[b]*2 + scores[c], a, b, c)
              for a, b, c in permutations(top4, 3)]
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    main = combos[:3]
    main_first = main[0][1]
    main_keys = {tuple(x[1:]) for x in main}
    backup = [x for x in combos if x[1] != main_first and tuple(x[1:]) not in main_keys][:3]
    if len(main) != 3 or len(backup) != 3:
        return None
    tickets = ["-".join(x[1:]) for x in main + backup]
    if len(set(tickets)) != 6:
        return None
    return {"tickets": tickets, "top1": top4[0], "top4": top4}


def metric(rows):
    n = len(rows)
    if not n:
        return {"races": 0, "hits": 0, "hit_rate_percent": None, "stake_yen": 0,
                "return_yen": 0, "profit_yen": 0, "roi_percent": None,
                "high_payout_hits": 0}
    hits = sum(r["hit"] for r in rows)
    ret = sum(r["payout"] for r in rows if r["hit"])
    stake = n * 600
    return {"races": n, "hits": hits, "hit_rate_percent": round(100*hits/n, 2),
            "stake_yen": stake, "return_yen": ret, "profit_yen": ret-stake,
            "roi_percent": round(100*ret/stake, 2),
            "high_payout_hits": sum(r["hit"] and r["payout"] >= 10000 for r in rows)}


def main():
    history, results = read(HISTORY), read(RESULTS)
    by_date = defaultdict(list)
    for r in history:
        if r.get("date"):
            by_date[r["date"]].append(r)
    payouts = {key(r): (r.get("winning_combination", ""), int(float(r.get("payout_yen") or 0)))
               for r in results if key(r)[0]}
    # Precompute prior racer/course records by walking calendar dates in order.
    racer_course = defaultdict(lambda: [0, 0])
    prior_by_race = {}
    for date in sorted(by_date):
        # Snapshot prior counts before adding any target-date results.
        todays = by_date[date]
        races = defaultdict(list)
        for row in todays:
            races[(date, str(row.get("stadium_number", "")), str(row.get("race_number", "")))].append(row)
        for k, field in races.items():
            if date < START_DATE or len(field) != 6:
                continue
            boats = {}
            courses = []
            for row in field:
                lane = str(row.get("entry_number", "")).strip()
                racer = str(row.get("racer_number", "")).strip()
                if lane not in {"1","2","3","4","5","6"} or not racer:
                    continue
                b = dict(row)
                b["second_gen_exhibition_time"] = engine.number(row.get("snapshot_exhibition_time"))
                c = valid_course(row.get("snapshot_course_number"))
                b["_target_course"] = c
                courses.append(c)
                if c:
                    n, w = racer_course[(racer, c)]
                    b["_prior_course_win_rate"] = (w + 2.0) / (n + 12.0)
                else:
                    b["_prior_course_win_rate"] = None
                boats[lane] = b
            if len(boats) != 6:
                continue
            actual, payout = payouts.get(k, ("", 0))
            if not actual or not payout:
                continue
            complete = len(courses) == 6 and set(courses) == set(range(1,7))
            prior_by_race[k] = {"boats": boats, "actual": actual, "payout": payout,
                                "complete": complete}
        # Add today's outcomes only after all races for this date have features frozen.
        for row in todays:
            racer = str(row.get("racer_number", "")).strip()
            c = valid_course(row.get("snapshot_course_number")) or valid_course(row.get("entry_number"))
            place = engine.number(row.get("place_number"))
            if racer and c and place is not None and 1 <= place <= 6:
                racer_course[(racer, c)][0] += 1
                racer_course[(racer, c)][1] += int(place == 1)

    # Important: features above were accumulated in a single pass, but target-date
    # predictions are generated immediately before updating that date's history.
    # This ensures no same-day outcomes leak into target features.
    dates = sorted({k[0] for k in prior_by_race})
    if len(dates) < 4:
        raise SystemExit(f"Insufficient dates for chronological split: {len(dates)}")
    cut = max(1, min(len(dates)-1, int(len(dates)*0.70)))
    train_dates, test_dates = set(dates[:cut]), set(dates[cut:])
    records = []
    for k, item in sorted(prior_by_race.items()):
        boats = item["boats"]
        base = make_score(boats)
        if base is None:
            continue
        complete = item["complete"]
        actual, payout = item["actual"], item["payout"]
        records.append({"key":k, "date":k[0], "complete":complete, "actual":actual,
                        "payout":payout, "base":base, "boats":boats})
    train_complete = [r for r in records if r["date"] in train_dates and r["complete"]]
    test_complete = [r for r in records if r["date"] in test_dates and r["complete"]]
    test_missing = [r for r in records if r["date"] in test_dates and not r["complete"]]
    if not train_complete or not test_complete:
        raise SystemExit(f"No complete-course train/test: train={len(train_complete)}, test={len(test_complete)}")

    # Select each signal weight on train only. Exact six-ticket hit/ROI is the
    # primary objective; hit rate breaks ties. Holdout is never used to tune.
    course_grid = []
    for cw in COURSE_WEIGHTS:
        scored = []
        for r in train_complete:
            p = make_score(r["boats"], course_order_weight=cw)
            scored.append({"hit": int(r["actual"] in p["tickets"]), "payout":r["payout"]})
        course_grid.append((metric(scored), cw))
    best_course = sorted(course_grid, key=lambda x: (-x[0]["roi_percent"], -x[0]["hit_rate_percent"], x[1]))[0][1]

    combo_grid = []
    for cw in COURSE_WEIGHTS:
        for rw in RATE_WEIGHTS:
            if cw == 0 and rw == 0:
                continue
            scored = []
            for r in train_complete:
                p = make_score(r["boats"], course_order_weight=cw, course_rate_weight=rw)
                scored.append({"hit": int(r["actual"] in p["tickets"]), "payout":r["payout"]})
            combo_grid.append((metric(scored), cw, rw))
    best_combo = sorted(combo_grid, key=lambda x: (-x[0]["roi_percent"], -x[0]["hit_rate_percent"], x[1]+x[2]))[0]

    variants = {"baseline": (0.0, 0.0), "course_order": (best_course, 0.0),
                "course_order_plus_prior_course_rate": (best_combo[1], best_combo[2])}
    results_out = {}
    detail_rows = []
    for name, (cw, rw) in variants.items():
        scored = []
        for r in test_complete:
            p = make_score(r["boats"], cw, rw)
            hit = int(r["actual"] in p["tickets"])
            scored.append({"hit":hit,"payout":r["payout"]})
            detail_rows.append({"date":r["date"],"stadium_number":r["key"][1],
                "race_number":r["key"][2],"variant":name,"tickets":";".join(p["tickets"]),
                "actual":r["actual"],"payout_yen":r["payout"],"hit":hit,
                "high_payout":int(r["payout"]>=10000),"course_complete":1})
        results_out[name] = metric(scored)
        results_out[name]["course_order_weight"] = cw
        results_out[name]["prior_course_rate_weight"] = rw
    # Missing-course races remain on the baseline; report their baseline performance.
    missing_scored = [{"hit":int(r["actual"] in r["base"]["tickets"]),"payout":r["payout"]}
                      for r in test_missing]
    results_out["missing_course_baseline_only"] = metric(missing_scored)
    result = {
        "status":"completed","research_only":True,"live_model_changed":False,
        "strict_prior_calendar_date_features":True,"whole_date_chronological_split":True,
        "target_course_from_pre_deadline_snapshot_only":True,
        "prior_course_history_fallback":"historical snapshot_course_number, otherwise historical entry_number",
        "target_race_actual_course_or_finish_not_used_as_predictor":True,
        "training_dates":sorted(train_dates),"test_dates":sorted(test_dates),
        "train_complete_course_races":len(train_complete),"test_complete_course_races":len(test_complete),
        "test_missing_or_incomplete_course_races":len(test_missing),
        "test_course_coverage_percent":round(100*len(test_complete)/max(1,len(test_complete)+len(test_missing)),2),
        "training_selected_course_order_weight":best_course,
        "training_selected_combined_weights":{"course_order":best_combo[1],"prior_course_rate":best_combo[2]},
        "training_best_course_order_metrics":course_grid[[x[1] for x in course_grid].index(best_course)][0],
        "training_best_combined_metrics":best_combo[0],
        "test_metrics":results_out,
        "caveats":[
            "Exact six-ticket comparison; 6 x 100 yen per race, payout counted once per winning ticket.",
            "Weights are selected on training dates only and frozen on the later holdout.",
            "Complete-course subset is selected and may not represent all races.",
            "Small holdout is exploratory; no production adoption until a larger independent sample.",
            "Course-rate prior is smoothed (wins+2)/(starts+12); historical missing snapshot courses fall back to historical entry number."
        ]
    }
    OUT_JSON.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with OUT_CSV.open("w",newline="",encoding="utf-8-sig") as f:
        fields=list(detail_rows[0]) if detail_rows else ["date","stadium_number","race_number","variant","tickets","actual","payout_yen","hit","high_payout","course_complete"]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(detail_rows)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
