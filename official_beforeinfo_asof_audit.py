#!/usr/bin/env python3
"""Research-only, prediction-time-safe audit for official beforeinfo snapshots.

Only snapshots captured at or before each saved prediction's generated_at are
eligible. This script never changes the live prediction model.
"""
import csv
import json
import os
from collections import defaultdict
from datetime import datetime, timezone, timedelta

DATA_DIR = "data"
SNAPSHOT_FILE = os.path.join(DATA_DIR, "official_beforeinfo_snapshots.jsonl")
PREDICTION_FILE = os.path.join(DATA_DIR, "predictions.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
OUTPUT_FILE = os.path.join(DATA_DIR, "official_beforeinfo_asof_audit.json")
JST = timezone(timedelta(hours=9))


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def parse_time(value):
    if not value:
        return None
    value = str(value).strip()
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.replace(tzinfo=JST) if parsed.tzinfo is None else parsed
    except ValueError:
        return None


def key(date, stadium, race):
    return str(date), str(stadium), str(race)


def number(value):
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def competition_ranks(items, field):
    valid = [dict(item) for item in items if number(item.get(field)) is not None]
    for item in valid:
        item["rank"] = 1 + sum(
            number(other[field]) < number(item[field]) for other in valid
        )
    return valid


def load_races():
    races = {}
    for filename in sorted(os.listdir(DATA_DIR)):
        if not (filename.endswith(".json") and filename[:8].isdigit()):
            continue
        path = os.path.join(DATA_DIR, filename)
        try:
            with open(path, encoding="utf-8") as stream:
                data = json.load(stream)
        except (OSError, json.JSONDecodeError):
            continue
        for stadium, stadium_data in (data.get("programs", {}).get("stadiums") or {}).items():
            for race_no, race in (stadium_data.get("races") or {}).items():
                races[key(race.get("date"), stadium, race_no)] = race
    return races


def wilson_interval(successes, total, z=1.96):
    """95% Wilson score interval for a binomial proportion."""
    if total <= 0:
        return None
    p = successes / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    margin = z * ((p * (1 - p) / total + z * z / (4 * total * total)) ** 0.5) / denominator
    return [round(max(0.0, center - margin), 5), round(min(1.0, center + margin), 5)]


def summarize_rank(rows, field, course=None):
    grouped = defaultdict(list)
    for race in rows:
        for boat in race[field]:
            if course is None or boat.get("course") == course:
                grouped[boat["rank"]].append(boat)
    output = {}
    for rank, boats in sorted(grouped.items()):
        count = len(boats)
        wins = sum(boat["finish"] == 1 for boat in boats)
        top3 = sum(boat["finish"] <= 3 for boat in boats)
        output[str(rank)] = {
            "boats": count,
            "wins": wins,
            "win_rate": round(wins / count, 5) if count else None,
            "win_rate_wilson_95": wilson_interval(wins, count),
            "top3_rate": round(top3 / count, 5) if count else None,
            "top3_rate_wilson_95": wilson_interval(top3, count),
            "mean_finish": round(sum(b["finish"] for b in boats) / count, 4) if count else None,
        }
    return output


def summarize_boats(boats):
    count = len(boats)
    wins = sum(boat["finish"] == 1 for boat in boats)
    top3 = sum(boat["finish"] <= 3 for boat in boats)
    return {
        "boats": count,
        "wins": wins,
        "win_rate": round(wins / count, 5) if count else None,
        "win_rate_wilson_95": wilson_interval(wins, count),
        "top3_rate": round(top3 / count, 5) if count else None,
        "top3_rate_wilson_95": wilson_interval(top3, count),
        "mean_finish": round(sum(b["finish"] for b in boats) / count, 4) if count else None,
    }



def summarize_capture_quality(snapshots):
    captures = [pair for race_rows in snapshots.values() for pair in race_rows]
    captures.sort(key=lambda pair: pair[0])
    race_rows = []
    gaps = []
    first_complete_minutes_left = []
    by_date = defaultdict(lambda: {"snapshots": 0, "races": set(), "complete": 0})
    by_stadium = defaultdict(lambda: {"snapshots": 0, "races": set(), "complete": 0})
    for race_key, pairs in snapshots.items():
        ordered = sorted(pairs, key=lambda pair: pair[0])
        race_rows.append(ordered)
        complete_seen = False
        for index, (captured, item) in enumerate(ordered):
            date_stats = by_date[str(item.get("date") or race_key[0])]
            date_stats["snapshots"] += 1
            date_stats["races"].add("|".join(race_key))
            stadium_stats = by_stadium[str(item.get("stadium_number") or race_key[1])]
            stadium_stats["snapshots"] += 1
            stadium_stats["races"].add("|".join(race_key))
            complete = bool(item.get("all_six_exhibition_times")
                            and item.get("all_six_start_timings"))
            if complete:
                date_stats["complete"] += 1
                stadium_stats["complete"] += 1
                if not complete_seen:
                    first_complete_minutes_left.append(number(item.get("minutes_left")))
                    complete_seen = True
        for previous, current in zip(ordered, ordered[1:]):
            gaps.append((current[0] - previous[0]).total_seconds() / 60)
    capture_counts = defaultdict(int)
    for pairs in race_rows:
        capture_counts[str(len(pairs))] += 1

    def stats(values):
        values = sorted(value for value in values if value is not None)
        if not values:
            return {"count": 0, "mean": None, "median": None, "min": None, "max": None}
        middle = len(values) // 2
        median = values[middle] if len(values) % 2 else (values[middle - 1] + values[middle]) / 2
        return {
            "count": len(values), "mean": round(sum(values) / len(values), 2),
            "median": round(median, 2), "min": round(values[0], 2), "max": round(values[-1], 2),
        }

    return {
        "snapshot_rows": len(captures),
        "unique_races": len(race_rows),
        "captures_per_race": dict(sorted(capture_counts.items(), key=lambda item: int(item[0]))),
        "repeat_interval_minutes": stats(gaps),
        "first_complete_capture_minutes_before_deadline": stats(first_complete_minutes_left),
        "by_date": {
            date: {
                "snapshot_rows": item["snapshots"], "unique_races": len(item["races"]),
                "complete_snapshots": item["complete"],
            }
            for date, item in sorted(by_date.items())
        },
        "by_stadium": {
            stadium: {
                "snapshot_rows": item["snapshots"], "unique_races": len(item["races"]),
                "complete_snapshots": item["complete"],
            }
            for stadium, item in sorted(by_stadium.items(), key=lambda pair: int(pair[0]))
        },
    }


def summarize_combined_signal(rows, course=None):
    groups = defaultdict(list)
    for race in rows:
        st_by_lane = {boat["lane"]: boat for boat in race["st_rank"]}
        time_by_lane = {boat["lane"]: boat for boat in race["time_rank"]}
        for lane, st_boat in st_by_lane.items():
            time_boat = time_by_lane.get(lane)
            if not time_boat:
                continue
            if course is not None and st_boat.get("course") != course:
                continue
            st_top = st_boat["rank"] <= 2
            time_top = time_boat["rank"] <= 2
            group = ("both_top" if st_top and time_top else
                     "time_only" if time_top else
                     "st_only" if st_top else "neither_top")
            groups[group].append({"finish": st_boat["finish"]})
    return {name: summarize_boats(groups.get(name, []))
            for name in ("both_top", "time_only", "st_only", "neither_top")}


def summarize_time_st_cross(complete_normal):
    groups = defaultdict(list)
    for race in complete_normal:
        st_by_lane = {boat["lane"]: boat for boat in race["st_rank"]}
        for time_boat in race["time_rank"]:
            st_boat = st_by_lane.get(time_boat["lane"])
            if not st_boat:
                continue
            time_band = "top2" if time_boat["rank"] <= 2 else ("middle2" if time_boat["rank"] <= 4 else "bottom2")
            st_band = "top2" if st_boat["rank"] <= 2 else ("middle2" if st_boat["rank"] <= 4 else "bottom2")
            groups[(str(st_boat["course"]), time_band, st_band)].append(st_boat["finish"])

    output = {}
    for course in range(1, 7):
        course_data = {}
        for time_band in ("top2", "middle2", "bottom2"):
            for st_band in ("top2", "middle2", "bottom2"):
                finishes = groups.get((str(course), time_band, st_band), [])
                if not finishes:
                    continue
                count = len(finishes)
                course_data[f"time_{time_band}__st_{st_band}"] = {
                    "boats": count,
                    "wins": sum(finish == 1 for finish in finishes),
                    "top3": sum(finish <= 3 for finish in finishes),
                    "win_rate": round(sum(finish == 1 for finish in finishes) / count, 4),
                    "win_rate_wilson_95": wilson_interval(sum(finish == 1 for finish in finishes), count),
                    "top3_rate": round(sum(finish <= 3 for finish in finishes) / count, 4),
                    "top3_rate_wilson_95": wilson_interval(sum(finish <= 3 for finish in finishes), count),
                    "mean_finish": round(sum(finishes) / count, 3),
                }
        output[str(course)] = course_data
    return output


def summarize_time_st_cross_by_stadium(complete_normal):
    grouped = defaultdict(list)
    for race in complete_normal:
        grouped[str(race["key"][1])].append(race)
    output = {}
    for stadium, races in sorted(grouped.items(), key=lambda item: int(item[0])):
        output[stadium] = {
            "races": len(races),
            "course_cross": summarize_time_st_cross(races),
        }
    return output


def summarize_exhibition_exceptions(rows):
    fast_but_unplaced = []
    slow_but_placed = []
    for race in rows:
        st_by_lane = {boat["lane"]: boat for boat in race["st_rank"]}
        time_by_lane = {boat["lane"]: boat for boat in race["time_rank"]}
        for lane, time_boat in time_by_lane.items():
            st_boat = st_by_lane.get(lane)
            if not st_boat:
                continue
            item = {
                "date": race["key"][0], "stadium_number": race["key"][1],
                "race_number": race["key"][2], "lane": lane,
                "course": st_boat["course"], "exhibition_time_rank": time_boat["rank"],
                "exhibition_st_rank": st_boat["rank"], "finish": st_boat["finish"],
            }
            if time_boat["rank"] <= 2 and st_boat["finish"] >= 4:
                fast_but_unplaced.append(item)
            if time_boat["rank"] >= 4 and st_boat["finish"] <= 3:
                slow_but_placed.append(item)
    def distributions(items, field):
        counts = defaultdict(int)
        for item in items:
            counts[str(item[field])] += 1
        return dict(sorted(counts.items(), key=lambda pair: int(pair[0])))

    def summarize_group(items):
        by_course = distributions(items, "course")
        by_st_rank = distributions(items, "exhibition_st_rank")
        by_finish = distributions(items, "finish")
        by_course_st = defaultdict(int)
        for item in items:
            by_course_st[f'{item["course"]}-{item["exhibition_st_rank"]}'] += 1
        return {
            "count": len(items),
            "by_course": by_course,
            "by_exhibition_st_rank": by_st_rank,
            "by_finish": by_finish,
            "by_course_and_exhibition_st_rank": dict(sorted(by_course_st.items())),
            "examples": items[:30],
        }

    return {
        "fast_exhibition_time_but_finish_4_to_6": summarize_group(fast_but_unplaced),
        "lower_exhibition_time_rank_but_finish_top3": summarize_group(slow_but_placed),
        "definition": "Descriptive outlier groups: exhibition time rank 1-2 with finish 4-6, and exhibition time rank 4-6 with finish 1-3. Distributions show course, exhibition ST rank and finish; these are investigation targets, not causal labels.",
    }



def summarize_prediction_alignment(prediction_map, snapshots):
    """Quantify whether the first official capture preceded each saved prediction."""
    asof_ages = []
    post_prediction_delays = []
    post_prediction_complete_delays = []
    post_prediction_complete_minutes_left = []
    matched = 0
    asof_count = 0
    post_only_count = 0
    for race_key, (generated, _prediction) in prediction_map.items():
        candidates = snapshots.get(race_key, [])
        if not candidates:
            continue
        matched += 1
        ordered = sorted(candidates, key=lambda pair: pair[0])
        first_capture = ordered[0][0]
        eligible = [captured for captured, _item in ordered if captured <= generated]
        if eligible:
            asof_count += 1
            asof_ages.append((generated - max(eligible)).total_seconds() / 60)
        else:
            post_only_count += 1
            post_prediction_delays.append((first_capture - generated).total_seconds() / 60)

        for captured, item in ordered:
            if captured <= generated:
                continue
            boats = item.get("boats") or {}
            if set(boats) != {"1", "2", "3", "4", "5", "6"}:
                continue
            if not all(
                boat.get("start_timing_flag") == "NORMAL"
                and number(boat.get("start_timing_value")) is not None
                and number(boat.get("exhibition_time")) is not None
                for boat in boats.values()
            ):
                continue
            post_prediction_complete_delays.append((captured - generated).total_seconds() / 60)
            post_prediction_complete_minutes_left.append(number(item.get("minutes_left")))
            break

    def stats(values):
        values = sorted(values)
        if not values:
            return {"count": 0, "mean": None, "median": None, "min": None, "max": None}
        middle = len(values) // 2
        median = values[middle] if len(values) % 2 else (values[middle - 1] + values[middle]) / 2
        return {
            "count": len(values), "mean": round(sum(values) / len(values), 2),
            "median": round(median, 2), "min": round(values[0], 2),
            "max": round(values[-1], 2),
        }

    bands = {
        "0_to_1_min": sum(0 <= value < 1 for value in post_prediction_delays),
        "1_to_3_min": sum(1 <= value < 3 for value in post_prediction_delays),
        "3_to_5_min": sum(3 <= value < 5 for value in post_prediction_delays),
        "5_to_10_min": sum(5 <= value < 10 for value in post_prediction_delays),
        "10_min_or_more": sum(value >= 10 for value in post_prediction_delays),
    }
    return {
        "matched_prediction_races": matched,
        "races_with_snapshot_asof_prediction": asof_count,
        "races_with_only_post_prediction_snapshots": post_only_count,
        "latest_asof_snapshot_age_minutes": stats(asof_ages),
        "first_post_prediction_snapshot_delay_minutes": stats(post_prediction_delays),
        "first_post_prediction_snapshot_delay_bands": bands,
        "races_with_complete_normal_snapshot_after_prediction": len(post_prediction_complete_delays),
        "first_complete_normal_snapshot_after_prediction_delay_minutes": stats(post_prediction_complete_delays),
        "minutes_left_at_first_complete_normal_snapshot_after_prediction": stats(post_prediction_complete_minutes_left),
        "interpretation": "A post-prediction capture is excluded from prediction-time features; negative leakage is never introduced.",
    }


def main():
    predictions = read_csv(PREDICTION_FILE)
    results = {key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
               for r in read_csv(RESULT_FILE)}
    prediction_map = {}
    for prediction in predictions:
        k = key(prediction.get("date"), prediction.get("stadium_number"), prediction.get("race_number"))
        generated = parse_time(prediction.get("generated_at"))
        if generated and (k not in prediction_map or generated > prediction_map[k][0]):
            prediction_map[k] = (generated, prediction)

    snapshots = defaultdict(list)
    if os.path.exists(SNAPSHOT_FILE):
        with open(SNAPSHOT_FILE, encoding="utf-8") as stream:
            for line in stream:
                try:
                    item = json.loads(line)
                    k = key(item.get("date"), item.get("stadium_number"), item.get("race_number"))
                    captured = parse_time(item.get("captured_at"))
                    if captured:
                        snapshots[k].append((captured, item))
                except (json.JSONDecodeError, TypeError):
                    continue

    races = load_races()
    matched = 0
    asof_available = 0
    after_prediction_only = 0
    complete_normal = []
    excluded = defaultdict(int)
    exclusion_details = defaultdict(int)
    for k, (generated, prediction) in prediction_map.items():
        candidates = snapshots.get(k, [])
        if not candidates:
            continue
        matched += 1
        eligible = [(captured, item) for captured, item in candidates if captured <= generated]
        if not eligible:
            after_prediction_only += 1
            continue
        asof_available += 1
        captured, snapshot = max(eligible, key=lambda pair: pair[0])
        boats = snapshot.get("boats") or {}
        if len(boats) != 6 or set(boats) != {"1", "2", "3", "4", "5", "6"}:
            excluded["incomplete_six_boat_snapshot"] += 1
            continue
        # Keep the legacy combined exclusion count, but split the underlying
        # causes so capture-quality work can target F/L flags vs absent values.
        flagged_st = [boat for boat in boats.values()
                      if boat.get("start_timing_flag") != "NORMAL"]
        missing_numeric_st = [boat for boat in boats.values()
                              if number(boat.get("start_timing_value")) is None]
        missing_exhibition_time = [boat for boat in boats.values()
                                   if number(boat.get("exhibition_time")) is None]
        for boat in boats.values():
            flag = str(boat.get("start_timing_flag") or "UNKNOWN").upper()
            if flag != "NORMAL":
                exclusion_details[f"exhibition_st_flag_{flag.lower()}_boat_observations"] += 1
        exclusion_details["missing_numeric_exhibition_st_boat_observations"] += len(missing_numeric_st)
        exclusion_details["missing_exhibition_time_boat_observations"] += len(missing_exhibition_time)
        if flagged_st:
            exclusion_details["races_with_flagged_exhibition_st"] += 1
        if missing_numeric_st:
            exclusion_details["races_with_missing_numeric_exhibition_st"] += 1
        if missing_exhibition_time:
            exclusion_details["races_with_missing_exhibition_time"] += 1
        if flagged_st or missing_numeric_st or missing_exhibition_time:
            excluded["flagged_or_missing_exhibition_metric"] += 1
            continue
        race = races.get(k)
        actual = (race or {}).get("result", {}).get("racers") or {}
        if set(actual) != {"1", "2", "3", "4", "5", "6"}:
            excluded["missing_six_result_boats"] += 1
            continue
        finishes = {}
        for lane, boat in actual.items():
            finish = number(boat.get("place_number"))
            if finish not in (1, 2, 3, 4, 5, 6):
                break
            finishes[lane] = int(finish)
        if len(finishes) != 6:
            excluded["nonstandard_finish_code"] += 1
            continue
        if sorted(finishes.values()) != [1, 2, 3, 4, 5, 6]:
            excluded["duplicate_or_missing_finish_position"] += 1
            continue
        st_items, time_items = [], []
        for lane, boat in boats.items():
            st_items.append({"lane": int(lane), "course": int(actual[lane].get("course_number") or lane),
                             "value": number(boat["start_timing_value"]), "finish": finishes[lane]})
            time_items.append({"lane": int(lane), "course": int(actual[lane].get("course_number") or lane),
                               "value": number(boat["exhibition_time"]), "finish": finishes[lane]})
        st_rank = competition_ranks(st_items, "value")
        time_rank = competition_ranks(time_items, "value")
        complete_normal.append({
            "key": list(k), "generated_at": generated.isoformat(),
            "snapshot_at": captured.isoformat(), "snapshot_age_seconds": int((generated-captured).total_seconds()),
            "prediction": prediction, "result": results.get(k, {}),
            "st_rank": st_rank, "time_rank": time_rank,
        })

    settled = [race for race in complete_normal if race["result"].get("winning_combination")]
    main_hits = backup_hits = any_hits = returned = main_returned = backup_returned = 0
    for race in settled:
        result = race["result"]
        winning = result.get("winning_combination", "")
        payout = number(result.get("payout_yen")) or 0
        main = [x for x in (race["prediction"].get("main_candidates") or "").split(";") if x]
        backup = [x for x in (race["prediction"].get("backup_candidates") or "").split(";") if x]
        main_hit, backup_hit = winning in main, winning in backup
        main_hits += int(main_hit)
        backup_hits += int(backup_hit)
        any_hits += int(main_hit or backup_hit)
        main_returned += payout if main_hit else 0
        backup_returned += payout if backup_hit else 0
        returned += payout if main_hit or backup_hit else 0

    stake = len(settled) * 600
    output = {
        "research_only": True,
        "live_prediction_model_changed": False,
        "timestamp_policy": "Use only the latest official snapshot captured at or before prediction.generated_at; all naive timestamps are interpreted as JST.",
        "capture_quality": summarize_capture_quality(snapshots),
        "prediction_snapshot_alignment": summarize_prediction_alignment(prediction_map, snapshots),
        "counts": {
            "prediction_races": len(prediction_map), "races_with_any_snapshot": matched,
            "races_with_snapshot_asof_prediction": asof_available,
            "races_with_only_post_prediction_snapshots": after_prediction_only,
            "complete_six_boat_normal_st_races": len(complete_normal),
            "settled_complete_races": len(settled),
            "excluded_after_asof_snapshot": dict(sorted(excluded.items())),
            "exhibition_metric_exclusion_detail": dict(sorted(exclusion_details.items())),
        },
        "exhibition_start_timing_rank": summarize_rank(complete_normal, "st_rank"),
        "exhibition_time_rank": summarize_rank(complete_normal, "time_rank"),
        "exhibition_start_timing_rank_by_course": {
            str(course): summarize_rank(complete_normal, "st_rank", course)
            for course in range(1, 7)
        },
        "exhibition_time_rank_by_course": {
            str(course): summarize_rank(complete_normal, "time_rank", course)
            for course in range(1, 7)
        },
        "exhibition_time_outlier_analysis": summarize_exhibition_exceptions(complete_normal),
        "exhibition_time_and_st_cross_by_course": summarize_time_st_cross(complete_normal),
        "exhibition_time_and_st_cross_by_stadium": summarize_time_st_cross_by_stadium(complete_normal),
        "combined_exhibition_signals_top2": summarize_combined_signal(complete_normal),
        "combined_exhibition_signals_top2_by_course": {
            str(course): summarize_combined_signal(complete_normal, course)
            for course in range(1, 7)
        },
        "existing_prediction_performance_on_settled_complete_subset": {
            "races": len(settled), "main_hits": main_hits, "backup_hits": backup_hits,
            "any_hits": any_hits, "hit_rate_percent": round(any_hits / len(settled) * 100, 2) if settled else None,
            "assumed_stake_yen": stake, "main_return_yen": main_returned,
            "backup_return_yen": backup_returned, "total_return_yen": returned,
            "profit_yen": returned - stake,
            "roi_percent": round(returned / stake * 100, 2) if stake else None,
            "assumption": "race_results.csv payout_yen is the return for a 100-yen unit; the winning combination is counted once at that recorded amount. The assumed stake is 600 yen per race for six picks at 100 yen each. Historical simulation, not a purchase record.",
        },
        "race_details": [{
            "date": race["key"][0], "stadium_number": race["key"][1], "race_number": race["key"][2],
            "generated_at": race["generated_at"], "snapshot_at": race["snapshot_at"],
            "winning_combination": race["result"].get("winning_combination", ""),
            "payout_yen": race["result"].get("payout_yen", ""),
            "st_rank_by_lane": {str(x["lane"]): x["rank"] for x in race["st_rank"]},
            "time_rank_by_lane": {str(x["lane"]): x["rank"] for x in race["time_rank"]},
        } for race in settled],
        "limitations": [
            "Small sample; descriptive only and not evidence of causality.",
            "Only six-boat races with all six normal exhibition ST values and standard finish positions are included in rank comparisons.",
            "No exhibition ST feature is added to the live prediction model.",
        ],
    }
    with open(OUTPUT_FILE, "w", encoding="utf-8") as stream:
        json.dump(output, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps(output["counts"], ensure_ascii=False))


if __name__ == "__main__":
    main()
