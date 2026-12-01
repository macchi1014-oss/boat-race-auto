#!/usr/bin/env python3
"""Leakage-safe hierarchical prior-date ST validation. Research only."""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/racer_history.csv")
OUTPUT = Path("data/second_gen_hierarchical_st_validation.json")
FEATURES = Path("data/second_gen_hierarchical_st_features.csv")
THRESHOLDS = (1, 3, 5, 10)
PRIOR_STRENGTH = 5.0
MIN_ST, MAX_ST = 0.001, 1.0


def num(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def summarize(items):
    n = len(items)
    return {
        "races": n,
        "winner_top1_percent": round(100 * sum(x["top1"] for x in items) / n, 2) if n else None,
        "winner_top3_percent": round(100 * sum(x["top3"] for x in items) / n, 2) if n else None,
        "mean_winner_rank": round(statistics.mean(x["rank"] for x in items), 3) if n else None,
    }


def rank(candidates, winner, key):
    ordered = sorted(candidates, key=lambda x: (x[key], x["racer_number"]))
    pos = next((i + 1 for i, x in enumerate(ordered) if x["racer_number"] == winner), None)
    return None if pos is None else {"rank": pos, "top1": int(pos == 1), "top3": int(pos <= 3)}


def band(n):
    if n == 0: return "0"
    if n < 5: return "1-4"
    if n < 10: return "5-9"
    if n < 30: return "10-29"
    return "30+"


def main():
    if not INPUT.exists():
        raise SystemExit("racer_history.csv is missing")
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    by_date = defaultdict(list)
    for row in rows:
        if row.get("date"):
            by_date[row["date"]].append(row)

    # Each store contains only results from dates strictly before the target date.
    racer_venue_course = defaultdict(list)
    racer_course = defaultdict(list)
    racer_all = defaultdict(list)
    population = []
    methods = defaultdict(list)
    source_counts = defaultdict(lambda: defaultdict(int))
    sample_groups = defaultdict(lambda: defaultdict(list))
    feature_rows = []
    target_races = 0
    dates = sorted(by_date)

    for date in dates:
        today = by_date[date]
        pop_mean = statistics.mean(population) if population else 0.17
        pop_std = statistics.pstdev(population) if len(population) >= 2 else 0.04
        races = defaultdict(list)
        for row in today:
            races[(str(row.get("stadium_number", "")), str(row.get("race_number", "")))].append(row)

        # Freeze the entire date's features before scoring any result from that date.
        for (venue, race_no), participants in sorted(races.items()):
            target_races += 1
            candidates = []
            for row in participants:
                racer = str(row.get("racer_number", "")).strip()
                course_num = num(row.get("snapshot_course_number"))
                course_source = "snapshot_course_number"
                if course_num is None or not 1 <= course_num <= 6:
                    course_num = num(row.get("entry_number"))
                    course_source = "entry_number_fallback"
                course = str(int(course_num)) if course_num is not None and 1 <= course_num <= 6 else ""

                levels = [
                    ("racer_venue_course", racer_venue_course[(racer, venue, course)] if course else []),
                    ("racer_course_all_venues", racer_course[(racer, course)] if course else []),
                    ("racer_all", racer_all[racer]),
                    ("population", population),
                ]
                item = {
                    "date": date, "stadium_number": venue, "race_number": race_no,
                    "racer_number": racer, "name": row.get("name", ""),
                    "feature_course": course, "feature_course_source": course_source,
                }
                for threshold in THRESHOLDS:
                    chosen_name, chosen_values = "population", population
                    for level_name, values in levels:
                        if level_name == "population" or len(values) >= threshold:
                            chosen_name, chosen_values = level_name, values
                            break
                    n = len(chosen_values)
                    mean = statistics.mean(chosen_values) if n else pop_mean
                    std = statistics.pstdev(chosen_values) if n >= 2 else pop_std
                    shrunk_mean = (sum(chosen_values) + PRIOR_STRENGTH * pop_mean) / (n + PRIOR_STRENGTH)
                    shrunk_std = (std * n + PRIOR_STRENGTH * pop_std) / (n + PRIOR_STRENGTH)
                    prefix = f"t{threshold}_"
                    item[prefix + "source"] = chosen_name
                    item[prefix + "samples"] = n
                    item[prefix + "st_mean"] = round(shrunk_mean, 6)
                    item[prefix + "st_stddev"] = round(shrunk_std, 6)
                item["feature_cutoff_rule"] = "strictly_before_target_date"
                candidates.append(item)
                feature_rows.append(item)

            winners = [r for r in participants if num(r.get("place_number")) == 1]
            if len(winners) == 1 and len(candidates) >= 3:
                winner = str(winners[0].get("racer_number", "")).strip()
                winner_item = next((x for x in candidates if x["racer_number"] == winner), None)
                if winner_item:
                    for threshold in THRESHOLDS:
                        prefix = f"t{threshold}_"
                        mean_key, std_key = prefix + "st_mean", prefix + "st_stddev"
                        scored = {
                            f"hierarchical_t{threshold}_mean": rank(candidates, winner, mean_key),
                            f"hierarchical_t{threshold}_consistency": rank(candidates, winner, std_key),
                        }
                        combined = [{**x, "combined": 0.7*x[mean_key] + 0.3*x[std_key]} for x in candidates]
                        scored[f"hierarchical_t{threshold}_combined"] = rank(combined, winner, "combined")
                        if all(scored.values()):
                            for method, value in scored.items():
                                methods[method].append(value)
                            source_counts[str(threshold)][winner_item[prefix + "source"]] += 1
                            sample_groups[f"{threshold}:{band(winner_item[prefix + 'samples'])}"][f"hierarchical_t{threshold}_combined"].append(
                                scored[f"hierarchical_t{threshold}_combined"])

        # Reveal outcomes only after every race on this date has been evaluated.
        for row in today:
            racer = str(row.get("racer_number", "")).strip()
            st = num(row.get("result_start_timing"))
            place = num(row.get("place_number"))
            course_num = num(row.get("course_number"))
            venue = str(row.get("stadium_number", ""))
            if not racer or st is None or not MIN_ST <= st <= MAX_ST or place is None or not 1 <= place <= 6:
                continue
            racer_all[racer].append(st)
            population.append(st)
            if course_num is not None and 1 <= course_num <= 6:
                course = str(int(course_num))
                racer_course[(racer, course)].append(st)
                racer_venue_course[(racer, venue, course)].append(st)

    FEATURES.parent.mkdir(exist_ok=True)
    fields = list(feature_rows[0]) if feature_rows else ["date", "stadium_number", "race_number", "racer_number"]
    with FEATURES.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(feature_rows)

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_date_only": True,
        "same_day_results_excluded": True,
        "pre_race_course_only": True,
        "source_rows": len(rows),
        "target_dates": len(dates),
        "target_races": target_races,
        "thresholds": list(THRESHOLDS),
        "evaluated_races_same_candidate_set": len(next(iter(methods.values()))) if methods else 0,
        "prior_strength": PRIOR_STRENGTH,
        "comparisons": {name: summarize(values) for name, values in sorted(methods.items())},
        "selected_history_source_counts_by_threshold": {
            threshold: dict(sorted(counts.items())) for threshold, counts in sorted(source_counts.items())
        },
        "combined_performance_by_threshold_and_winner_sample_band": {
            key: summarize(values) for key, values in sorted(sample_groups.items())
        },
        "hierarchy": [
            "same racer + same venue + pre-race course",
            "same racer + same course across venues",
            "same racer across courses and venues",
            "historical population baseline",
        ],
        "caveats": [
            "Ranking diagnostic only; not a trifecta ROI test.",
            "Target course uses a pre-race snapshot, with entry number as fallback; actual course is used only for historical updates after the date is scored.",
            "Threshold comparisons use the same paired race set; sparse strata remain uncertain.",
            "Combined score uses exploratory fixed weights 0.7 mean plus 0.3 standard deviation.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["evaluated_races_same_candidate_set"]:
        raise SystemExit("No paired races available for hierarchical ST validation")


if __name__ == "__main__":
    main()
