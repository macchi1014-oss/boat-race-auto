#!/usr/bin/env python3
"""Leakage-safe racer pattern features using dates strictly before each target race.

Research only. For every target date, all features are built from earlier dates;
same-day results are not visible to any race on that date. No live prediction
files or main.py logic are changed.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/racer_history.csv")
FEATURES = Path("data/second_gen_prior_racer_features.csv")
SUMMARY = Path("data/second_gen_prior_racer_validation.json")
PRIOR_STRENGTH = 8.0
GLOBAL_WIN_PRIOR = 1.0 / 6.0


def num(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def load():
    if not SOURCE.exists():
        raise SystemExit("data/racer_history.csv is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return [r for r in rows if r.get("date") and r.get("racer_number")]


def reliability(n):
    if n < 5:
        return "参考値"
    if n < 10:
        return "低"
    if n < 30:
        return "中"
    return "高"


def metric(ranked, winner_number):
    if not ranked:
        return None
    rank = next((i + 1 for i, r in enumerate(ranked)
                 if r["racer_number"] == winner_number), None)
    if rank is None:
        return None
    return {"winner_rank": rank, "top1": int(rank == 1),
            "top3": int(rank <= 3), "candidate_count": len(ranked)}


def experience_band(starts):
    if starts == 0:
        return "0"
    if starts < 5:
        return "1-4"
    if starts < 10:
        return "5-9"
    if starts < 30:
        return "10-29"
    return "30+"


def summarize(values):
    n = len(values)
    return {
        "races": n,
        "winner_top1_percent": round(100 * sum(x["top1"] for x in values) / n, 2) if n else None,
        "winner_top3_percent": round(100 * sum(x["top3"] for x in values) / n, 2) if n else None,
        "mean_winner_rank": round(statistics.mean(x["winner_rank"] for x in values), 3) if n else None,
    }


def main():
    rows = load()
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)

    # State is updated only after every race on a date has been featured.
    overall = defaultdict(lambda: {"starts": 0, "wins": 0, "sts": []})
    course = defaultdict(lambda: {"starts": 0, "wins": 0})
    technique_wins = defaultdict(lambda: defaultdict(int))
    feature_rows = []
    paired = {"course_shrunk_win_rate": [], "overall_shrunk_win_rate": []}
    by_winner_experience = defaultdict(lambda: {
        "course_shrunk_win_rate": [], "overall_shrunk_win_rate": []
    })
    evaluated_races = 0
    target_races = 0
    dates = sorted(by_date)

    for date in dates:
        today = by_date[date]
        races = defaultdict(list)
        for row in today:
            races[(row.get("stadium_number", ""), row.get("race_number", ""))].append(row)

        for (stadium, race_no), participants in sorted(races.items()):
            target_races += 1
            candidates = []
            for row in participants:
                racer = str(row["racer_number"])
                actual_lane = str(row.get("course_number", "")).strip()
                # The target race's actual course is known only after the race.
                # Use the deadline snapshot course; entry number is the safe fallback.
                lane = str(row.get("snapshot_course_number", "")).strip()
                lane_source = "deadline_snapshot"
                if lane not in {"1", "2", "3", "4", "5", "6"}:
                    lane = str(row.get("entry_number", "")).strip()
                    lane_source = "entry_number_fallback"
                o = overall[racer]
                c = course[(racer, lane)]
                overall_rate = (o["wins"] + PRIOR_STRENGTH * GLOBAL_WIN_PRIOR) / (o["starts"] + PRIOR_STRENGTH)
                course_rate = (c["wins"] + PRIOR_STRENGTH * overall_rate) / (c["starts"] + PRIOR_STRENGTH)
                sts = o["sts"]
                tech_total = sum(technique_wins[racer].values())
                top_tech = ""
                top_tech_share = ""
                if tech_total:
                    top_tech, top_count = sorted(
                        technique_wins[racer].items(),
                        key=lambda item: (-item[1], item[0])
                    )[0]
                    top_tech_share = round(top_count / tech_total, 4)
                item = {
                    "date": date, "stadium_number": stadium,
                    "race_number": race_no, "racer_number": racer,
                    "name": row.get("name", ""), "feature_course": lane,
                    "feature_course_source": lane_source, "actual_course": actual_lane,
                    "actual_finish": row.get("place_number", ""),
                    "prior_overall_starts": o["starts"],
                    "prior_overall_wins": o["wins"],
                    "prior_course_starts": c["starts"],
                    "prior_course_wins": c["wins"],
                    "prior_overall_win_rate_shrunk": round(overall_rate, 6),
                    "prior_course_win_rate_shrunk": round(course_rate, 6),
                    "prior_result_st_mean": round(statistics.mean(sts), 4) if sts else "",
                    "prior_result_st_stddev": round(statistics.pstdev(sts), 4) if len(sts) >= 2 else "",
                    "prior_technique_wins": tech_total,
                    "prior_most_common_winning_technique_code": top_tech,
                    "prior_most_common_technique_share": top_tech_share,
                    "sample_reliability": reliability(c["starts"]),
                    "feature_cutoff_rule": "strictly_before_target_date",
                }
                candidates.append(item)
                feature_rows.append(item)

            winners = [r for r in participants if num(r.get("place_number")) == 1]
            if len(winners) == 1 and len(candidates) >= 3:
                winner_number = str(winners[0]["racer_number"])
                by_course = sorted(candidates, key=lambda r: (-r["prior_course_win_rate_shrunk"], r["racer_number"]))
                by_overall = sorted(candidates, key=lambda r: (-r["prior_overall_win_rate_shrunk"], r["racer_number"]))
                mc = metric(by_course, winner_number)
                mo = metric(by_overall, winner_number)
                if mc and mo:
                    paired["course_shrunk_win_rate"].append(mc)
                    paired["overall_shrunk_win_rate"].append(mo)
                    winner_feature = next(x for x in candidates if x["racer_number"] == winner_number)
                    band = experience_band(int(winner_feature["prior_course_starts"]))
                    by_winner_experience[band]["course_shrunk_win_rate"].append(mc)
                    by_winner_experience[band]["overall_shrunk_win_rate"].append(mo)
                    evaluated_races += 1

        # Reveal today's results only after feature generation for the entire date.
        for row in today:
            racer = str(row["racer_number"])
            place = num(row.get("place_number"))
            if place is None or not 1 <= place <= 6:
                continue
            overall[racer]["starts"] += 1
            if place == 1:
                overall[racer]["wins"] += 1
                code = str(row.get("technique_number", "")).strip()
                if code:
                    technique_wins[racer][code] += 1
            st = num(row.get("result_start_timing"))
            if st is not None and 0 < st <= 1:
                overall[racer]["sts"].append(st)
            lane = str(row.get("course_number", "")).strip()
            if lane:
                course[(racer, lane)]["starts"] += 1
                if place == 1:
                    course[(racer, lane)]["wins"] += 1

    FEATURES.parent.mkdir(exist_ok=True)
    fields = list(feature_rows[0].keys()) if feature_rows else [
        "date", "stadium_number", "race_number", "racer_number",
        "feature_cutoff_rule"
    ]
    with FEATURES.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(feature_rows)

    comparisons = {}
    for name, values in paired.items():
        comparisons[name] = summarize(values)
        comparisons[name]["mean_candidate_count"] = round(
            statistics.mean(x["candidate_count"] for x in values), 3
        ) if values else None
    experience_comparisons = {
        band: {name: summarize(values) for name, values in methods.items()}
        for band, methods in sorted(by_winner_experience.items(),
                                    key=lambda item: (0, int(item[0])) if item[0].isdigit()
                                    else (1, item[0]))
    }
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_date_only": True,
        "same_day_results_excluded": True,
        "source_rows": len(rows),
        "target_dates": len(dates),
        "target_races": target_races,
        "feature_rows": len(feature_rows),
        "evaluated_races_same_candidate_set": evaluated_races,
        "prior_strength": PRIOR_STRENGTH,
        "global_win_rate_prior": GLOBAL_WIN_PRIOR,
        "comparisons": comparisons,
        "winner_prior_course_experience_bands": experience_comparisons,
        "experience_band_rule": "winner prior starts on the pre-race feature course: 0, 1-4, 5-9, 10-29, 30+",
        "features": [
            "prior overall and actual-course starts/wins",
            "Bayesian-shrunk overall and course-specific win rates",
            "prior result ST mean and standard deviation",
            "prior winning-technique code distribution (descriptive only)",
            "course-history sample reliability",
        ],
        "caveats": [
            "This is a ranking diagnostic, not a trifecta ROI test.",
            "Technique-code history is descriptive and is not included in either ranking score.",
            "Ties are resolved by racer number; no odds, motor, exhibition, or live model data are included.",
            "Historical associations do not establish causality or future predictive value.",
            "All features for a target date exclude every result from that same date.",
        ],
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if evaluated_races == 0:
        raise SystemExit("No races available for paired prior-date racer validation")


if __name__ == "__main__":
    main()
