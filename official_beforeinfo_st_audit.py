#!/usr/bin/env python3
"""Research-only audit: compare exhibition ST with actual-race ST/results."""
import json
import os
import random
from collections import defaultdict
from datetime import datetime
from statistics import median, pstdev

DATA_DIR = "data"
SNAPSHOT_FILE = os.path.join(DATA_DIR, "official_beforeinfo_snapshots.jsonl")
OUTPUT_FILE = os.path.join(DATA_DIR, "official_beforeinfo_st_audit.json")


def load_daily_program(date):
    path = os.path.join(DATA_DIR, date.replace("-", "") + ".json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as stream:
        return json.load(stream).get("programs", {}).get("stadiums", {})


def num(value):
    try:
        return float(value) if value is not None and value != "" else None
    except (TypeError, ValueError):
        return None


def parse_st(raw, fallback=None):
    """Return absolute ST magnitude and independent NORMAL/F/L/UNKNOWN flag."""
    source = str(raw or "").strip().upper()
    if source.startswith("F"):
        value = num(fallback)
        return (abs(value) if value is not None else None), "F"
    if source.startswith("L"):
        return None, "L"
    value = num(fallback)
    if value is None:
        return None, "UNKNOWN"
    return abs(value), "NORMAL"


def mean(values):
    return round(sum(values) / len(values), 5) if values else None


def summarize(rows):
    n = len(rows)
    deltas = [
        x["actual_st"] - x["exhibition_st"]
        for x in rows
        if x["actual_flag"] == "NORMAL" and x["flag"] == "NORMAL"
        and x["actual_st"] is not None and x["exhibition_st"] is not None
    ]
    return {
        "boats": n,
        "top3_rate": round(sum(x["finish"] <= 3 for x in rows) / n, 5) if n else None,
        "win_rate": round(sum(x["finish"] == 1 for x in rows) / n, 5) if n else None,
        "mean_finish": mean([x["finish"] for x in rows]),
        "mean_exhibition_st": mean([x["exhibition_st"] for x in rows if x["flag"] == "NORMAL" and x["exhibition_st"] is not None]),
        "mean_actual_st_normal_only": mean([x["actual_st"] for x in rows if x["actual_flag"] == "NORMAL" and x["actual_st"] is not None]),
        "actual_f_count": sum(x["actual_flag"] == "F" for x in rows),
        "actual_l_count": sum(x["actual_flag"] == "L" for x in rows),
        "paired_normal_st_delta_mean": mean(deltas),
        "paired_normal_st_delta_median": round(median(deltas), 5) if deltas else None,
        "paired_normal_st_delta_stddev": round(pstdev(deltas), 5) if len(deltas) >= 2 else None,
        "paired_normal_st_delta_samples": len(deltas),
    }


def assign_exhibition_st_ranks(race_rows):
    """Competition ranks: equal hundredth-second ST values share the same rank."""
    valid = [x for x in race_rows if x["flag"] == "NORMAL" and x["exhibition_st"] is not None]
    for item in valid:
        item["exhibition_st_rank"] = 1 + sum(
            other["exhibition_st"] < item["exhibition_st"] for other in valid
        )
    return valid


def exhibition_flag_stratified_summaries(rows, field):
    """Summarize exhibition NORMAL/F/L outcomes by actual course or entry lane."""
    grouped = defaultdict(list)
    for item in rows:
        value = item.get(field)
        if value is None:
            continue
        try:
            value = int(value)
        except (TypeError, ValueError):
            continue
        if field == "course" and not 1 <= value <= 6:
            continue
        grouped[(item["flag"], str(value))].append(item)
    return {
        f"{flag}_{field}_{value}": {"flag": flag, field: int(value), **summarize(items)}
        for (flag, value), items in sorted(grouped.items())
    }


def flag_observation_counts(rows, field=None):
    """Count actual NORMAL/F/L transitions, retaining disqualification codes."""
    grouped = defaultdict(list)
    for item in rows:
        key = (item["flag"], item["actual_flag"])
        if field is not None:
            try:
                value = int(item.get(field))
            except (TypeError, ValueError):
                continue
            if field == "actual_course" and not 1 <= value <= 6:
                continue
            key += (str(value),)
        grouped[key].append(item)
    output = {}
    for key, items in sorted(grouped.items()):
        exhibition_flag, actual_flag = key[:2]
        name = f"{exhibition_flag}_to_{actual_flag}"
        if field is not None:
            name += f"_{field}_{key[2]}"
        output[name] = {
            "exhibition_flag": exhibition_flag,
            "actual_flag": actual_flag,
            "observations": len(items),
            "finish_codes": dict(sorted(
                (str(code), sum(x["finish_code"] == code for x in items))
                for code in {x["finish_code"] for x in items}
            )),
        }
    return output


def actual_flag_stratified_summaries(rows, field):
    """Summarize actual-race NORMAL/F/L outcomes by actual course or entry lane."""
    grouped = defaultdict(list)
    for item in rows:
        value = item.get(field)
        if value is None:
            continue
        try:
            value = int(value)
        except (TypeError, ValueError):
            continue
        if field == "actual_course" and not 1 <= value <= 6:
            continue
        grouped[(item["actual_flag"], str(value))].append(item)
    return {
        f"{flag}_{field}_{value}": {"actual_flag": flag, field: int(value), **summarize(items)}
        for (flag, value), items in sorted(grouped.items())
    }


def exhibition_to_actual_flag_summaries(rows):
    """Cross-tab exhibition flag against actual-race flag without numeric ST coercion."""
    grouped = defaultdict(list)
    for item in rows:
        grouped[(item["flag"], item["actual_flag"])].append(item)
    return {
        f"{exhibition_flag}_to_{actual_flag}": {
            "exhibition_flag": exhibition_flag,
            "actual_flag": actual_flag,
            **summarize(items),
        }
        for (exhibition_flag, actual_flag), items in sorted(grouped.items())
    }


def rank_outcomes(rows):
    outcomes = {}
    ranks = sorted({int(x["exhibition_st_rank"]) for x in rows if x.get("exhibition_st_rank") is not None})
    for rank in ranks:
        selected = [x for x in rows if x.get("exhibition_st_rank") == rank]
        n = len(selected)
        outcomes[str(rank)] = {
            "boats": n,
            "win_rate": round(sum(x["finish"] == 1 for x in selected) / n, 5) if n else None,
            "top2_rate": round(sum(x["finish"] <= 2 for x in selected) / n, 5) if n else None,
            "top3_rate": round(sum(x["finish"] <= 3 for x in selected) / n, 5) if n else None,
            "mean_finish": mean([x["finish"] for x in selected]),
            "mean_exhibition_st": mean([x["exhibition_st"] for x in selected]),
        }
    return outcomes


def clustered_rank_bootstrap(rows, repetitions=1000, seed=20261205):
    """Race-cluster bootstrap CIs for rank win/top3 rates; descriptive, not causal."""
    clusters = defaultdict(list)
    for item in rows:
        clusters[(item["date"], item["stadium"], item["race"])].append(item)
    keys = sorted(clusters)
    if len(keys) < 2:
        return {"cluster_count": len(keys), "repetitions": 0, "by_rank": {}}
    rng = random.Random(seed)
    ranks = sorted({int(x["exhibition_st_rank"]) for x in rows})
    samples = {rank: {"win": [], "top3": []} for rank in ranks}
    for _ in range(repetitions):
        draw = [keys[rng.randrange(len(keys))] for _ in keys]
        for rank in ranks:
            selected = [boat for key in draw for boat in clusters[key]
                        if int(boat["exhibition_st_rank"]) == rank]
            if selected:
                samples[rank]["win"].append(sum(x["finish"] == 1 for x in selected) / len(selected))
                samples[rank]["top3"].append(sum(x["finish"] <= 3 for x in selected) / len(selected))
    def interval(values):
        if not values:
            return None
        values.sort()
        return [round(values[int(0.025 * (len(values) - 1))], 5),
                round(values[int(0.975 * (len(values) - 1))], 5)]
    return {
        "cluster_count": len(keys),
        "repetitions": repetitions,
        "by_rank": {
            str(rank): {
                "win_rate_95ci": interval(values["win"]),
                "top3_rate_95ci": interval(values["top3"]),
                "bootstrap_valid_reps": len(values["win"]),
            } for rank, values in samples.items()
        },
    }


def paired_rank_comparison(rows, rank_a=1, rank_b=2, repetitions=1000, seed=20261206):
    """Paired race-level outcome differences (rank_b minus rank_a), with race bootstrap CIs."""
    races = defaultdict(lambda: defaultdict(list))
    for item in rows:
        races[(item["date"], item["stadium"], item["race"])][int(item["exhibition_st_rank"])].append(item)
    pairs = []
    for key, ranks in races.items():
        if rank_a not in ranks or rank_b not in ranks:
            continue
        def rates(items):
            n = len(items)
            return {
                "win": sum(x["finish"] == 1 for x in items) / n,
                "top2": sum(x["finish"] <= 2 for x in items) / n,
                "top3": sum(x["finish"] <= 3 for x in items) / n,
            }
        a, b = rates(ranks[rank_a]), rates(ranks[rank_b])
        pairs.append({metric: b[metric] - a[metric] for metric in ("win", "top2", "top3")})
    if not pairs:
        return {"rank_a": rank_a, "rank_b": rank_b, "paired_races": 0, "differences": {}}
    rng = random.Random(seed)
    output = {}
    for metric in ("win", "top2", "top3"):
        values = [p[metric] for p in pairs]
        boot = []
        for _ in range(repetitions):
            boot.append(sum(values[rng.randrange(len(values))] for _ in values) / len(values))
        boot.sort()
        output[metric] = {
            "mean_difference": round(sum(values) / len(values), 5),
            "ci95": [round(boot[int(0.025 * (len(boot)-1))], 5),
                     round(boot[int(0.975 * (len(boot)-1))], 5)],
            "positive_race_fraction": round(sum(x > 0 for x in values) / len(values), 5),
        }
    return {"rank_a": rank_a, "rank_b": rank_b, "paired_races": len(pairs),
            "bootstrap_repetitions": repetitions, "differences_rank_b_minus_rank_a": output}



def exhibition_st_gap_outcomes(rows, close_max=0.01, moderate_max=0.03):
    """Evaluate fastest-vs-second-fastest exhibition ST gap in complete six-boat races.

    Gap buckets are predeclared in seconds: close <=0.01, moderate <=0.03,
    wide >0.03. Tied ST values remain tied; no lane-based tie-break is applied.
    """
    races = defaultdict(list)
    for item in rows:
        races[(item["date"], item["stadium"], item["race"])].append(item)

    grouped = defaultdict(lambda: {
        "races": 0, "gaps": [], "fastest": [], "second": [],
        "top_two": [], "winner_in_top_two": 0,
    })
    for race_rows in races.values():
        if len(race_rows) != 6 or {x["lane"] for x in race_rows} != {1, 2, 3, 4, 5, 6}:
            continue
        if any(x["flag"] != "NORMAL" or x["exhibition_st"] is None
               for x in race_rows):
            continue
        ordered = sorted(x["exhibition_st"] for x in race_rows)
        gap = round(ordered[1] - ordered[0], 5)
        bucket = ("close" if gap <= close_max else
                  "moderate" if gap <= moderate_max else "wide")
        fastest = [x for x in race_rows if x["exhibition_st"] == ordered[0]]
        second = [x for x in race_rows if x["exhibition_st"] == ordered[1]]
        top_two = list({id(x): x for x in fastest + second}.values())
        group = grouped[bucket]
        group["races"] += 1
        group["gaps"].append(gap)
        group["fastest"].extend(fastest)
        group["second"].extend(second)
        group["top_two"].extend(top_two)
        if any(x["finish"] == 1 for x in top_two):
            group["winner_in_top_two"] += 1

    def outcome(items):
        n = len(items)
        return {
            "boats": n,
            "win_rate": round(sum(x["finish"] == 1 for x in items) / n, 5) if n else None,
            "top2_rate": round(sum(x["finish"] <= 2 for x in items) / n, 5) if n else None,
            "top3_rate": round(sum(x["finish"] <= 3 for x in items) / n, 5) if n else None,
            "mean_finish": mean([x["finish"] for x in items]),
        }

    return {
        "thresholds_seconds": {"close_max": close_max, "moderate_max": moderate_max},
        "tie_policy": "Equal exhibition ST values share the same time; no lane tie-break.",
        "by_gap": {
            bucket: {
                "races": data["races"],
                "mean_fastest_second_gap": mean(data["gaps"]),
                "fastest_time_group": outcome(data["fastest"]),
                "second_time_group": outcome(data["second"]),
                "fastest_two_time_groups": outcome(data["top_two"]),
                "winner_in_fastest_two_rate": round(
                    data["winner_in_top_two"] / data["races"], 5
                ) if data["races"] else None,
            }
            for bucket, data in sorted(grouped.items())
        },
    }



def exhibition_st_gap_paired_bootstrap(rows, repetitions=2000, seed=20261207):
    """Race-cluster bootstrap of second-time-group minus fastest-group rates per gap bucket."""
    races = defaultdict(list)
    for item in rows:
        races[(item["date"], item["stadium"], item["race"])].append(item)
    paired = defaultdict(list)
    for race_rows in races.values():
        if len(race_rows) != 6 or {x["lane"] for x in race_rows} != {1, 2, 3, 4, 5, 6}:
            continue
        if any(x["flag"] != "NORMAL" or x["exhibition_st"] is None
               for x in race_rows):
            continue
        ordered = sorted(x["exhibition_st"] for x in race_rows)
        gap = round(ordered[1] - ordered[0], 5)
        bucket = ("close" if gap <= 0.01 else
                  "moderate" if gap <= 0.03 else "wide")
        fastest = [x for x in race_rows if x["exhibition_st"] == ordered[0]]
        second = [x for x in race_rows if x["exhibition_st"] == ordered[1]]
        def rates(group):
            n = len(group)
            return {
                metric: sum(test(x) for x in group) / n
                for metric, test in (
                    ("win", lambda x: x["finish"] == 1),
                    ("top2", lambda x: x["finish"] <= 2),
                    ("top3", lambda x: x["finish"] <= 3),
                )
            }
        a, b = rates(fastest), rates(second)
        paired[bucket].append({metric: b[metric] - a[metric]
                               for metric in ("win", "top2", "top3")})

    rng = random.Random(seed)
    output = {}
    for bucket, observations in sorted(paired.items()):
        n = len(observations)
        metrics = {}
        for metric in ("win", "top2", "top3"):
            values = [x[metric] for x in observations]
            boot = [
                sum(values[rng.randrange(n)] for _ in range(n)) / n
                for _ in range(repetitions)
            ]
            boot.sort()
            metrics[metric] = {
                "second_minus_fastest_mean_difference": round(sum(values) / n, 5),
                "ci95": [
                    round(boot[int(0.025 * (repetitions - 1))], 5),
                    round(boot[int(0.975 * (repetitions - 1))], 5),
                ],
                "fraction_races_second_group_higher": round(
                    sum(x > 0 for x in values) / n, 5
                ),
            }
        output[bucket] = {
            "paired_races": n,
            "bootstrap_repetitions": repetitions,
            "differences": metrics,
        }
    return output



def exhibition_st_gap_stratified_outcomes(rows, field, close_max=0.01, moderate_max=0.03):
    """Break down each race-level ST-gap bucket by actual course or stadium."""
    races = defaultdict(list)
    for item in rows:
        races[(item["date"], item["stadium"], item["race"])].append(item)
    grouped = defaultdict(list)
    race_counts = defaultdict(set)
    for key, race_rows in races.items():
        if len(race_rows) != 6 or {x["lane"] for x in race_rows} != {1, 2, 3, 4, 5, 6}:
            continue
        if any(x["flag"] != "NORMAL" or x["exhibition_st"] is None for x in race_rows):
            continue
        ordered = sorted(x["exhibition_st"] for x in race_rows)
        gap = round(ordered[1] - ordered[0], 5)
        bucket = ("close" if gap <= close_max else
                  "moderate" if gap <= moderate_max else "wide")
        for item in race_rows:
            value = item.get(field)
            if value is None:
                continue
            try:
                value = int(value)
            except (TypeError, ValueError):
                continue
            if field == "course" and not 1 <= value <= 6:
                continue
            grouped[(bucket, value)].append(item)
            race_counts[(bucket, value)].add(key)
    return {
        f"{bucket}_{field}_{value}": {
            "gap_bucket": bucket,
            field: value,
            "races": len(race_counts[(bucket, value)]),
            **summarize(items),
        }
        for (bucket, value), items in sorted(grouped.items())
    }



def exhibition_st_gap_stadium_outcomes(rows, close_max=0.01, moderate_max=0.03):
    """Summarize fastest/second ST groups within each venue and gap bucket."""
    races = defaultdict(list)
    for item in rows:
        races[(item["date"], item["stadium"], item["race"])].append(item)
    grouped = defaultdict(lambda: {
        "races": 0, "fastest": [], "second": [], "top_two": [],
        "winner_in_top_two": 0,
    })
    for key, race_rows in races.items():
        if len(race_rows) != 6 or {x["lane"] for x in race_rows} != {1, 2, 3, 4, 5, 6}:
            continue
        if any(x["flag"] != "NORMAL" or x["exhibition_st"] is None for x in race_rows):
            continue
        ordered = sorted(x["exhibition_st"] for x in race_rows)
        gap = round(ordered[1] - ordered[0], 5)
        bucket = ("close" if gap <= close_max else
                  "moderate" if gap <= moderate_max else "wide")
        fastest = [x for x in race_rows if x["exhibition_st"] == ordered[0]]
        second = [x for x in race_rows if x["exhibition_st"] == ordered[1]]
        top_two = list({id(x): x for x in fastest + second}.values())
        group = grouped[(int(key[1]), bucket)]
        group["races"] += 1
        group["fastest"].extend(fastest)
        group["second"].extend(second)
        group["top_two"].extend(top_two)
        group["winner_in_top_two"] += int(any(x["finish"] == 1 for x in top_two))

    def outcome(items):
        n = len(items)
        return {
            "boats": n,
            "win_rate": round(sum(x["finish"] == 1 for x in items) / n, 5) if n else None,
            "top2_rate": round(sum(x["finish"] <= 2 for x in items) / n, 5) if n else None,
            "top3_rate": round(sum(x["finish"] <= 3 for x in items) / n, 5) if n else None,
            "mean_finish": mean([x["finish"] for x in items]),
        }

    return {
        f"stadium_{stadium}_{bucket}": {
            "stadium": stadium,
            "gap_bucket": bucket,
            "races": data["races"],
            "fastest_time_group": outcome(data["fastest"]),
            "second_time_group": outcome(data["second"]),
            "fastest_two_time_groups": outcome(data["top_two"]),
            "winner_in_fastest_two_rate": round(
                data["winner_in_top_two"] / data["races"], 5
            ) if data["races"] else None,
        }
        for (stadium, bucket), data in sorted(grouped.items())
    }


def main():
    if not os.path.exists(SNAPSHOT_FILE):
        print("No official snapshots; skipping audit.")
        return
    latest = {}
    with open(SNAPSHOT_FILE, encoding="utf-8") as stream:
        for line in stream:
            try:
                item = json.loads(line)
                key = (item.get("date"), str(item.get("stadium_number")), str(item.get("race_number")))
                if all(key) and (key not in latest or item.get("captured_at", "") > latest[key].get("captured_at", "")):
                    latest[key] = item
            except (json.JSONDecodeError, TypeError):
                continue

    rows = []
    flag_observations = []
    race_count = 0
    for (date, stadium, race_no), snapshot in latest.items():
        race = (load_daily_program(date).get(stadium, {}).get("races", {}) or {}).get(race_no)
        if not race:
            continue
        actual = (race.get("result") or {}).get("racers") or {}
        racers = race.get("racers") or {}
        preview = (race.get("preview") or {}).get("racers") or {}
        race_rows = []
        for lane, snap_boat in (snapshot.get("boats") or {}).items():
            result_boat = actual.get(str(lane)) or {}
            program_boat = racers.get(str(lane)) or {}
            preview_boat = preview.get(str(lane)) or {}
            finish = num(result_boat.get("place_number"))
            exhibition_raw = snap_boat.get("start_timing_source")
            exhibition_value = snap_boat.get("start_timing_value", snap_boat.get("start_timing"))
            exhibition_st, exhibition_flag = parse_st(exhibition_raw, exhibition_value)
            actual_st, actual_flag = parse_st(
                result_boat.get("start_timing_source"),
                result_boat.get("start_timing")
            )
            if actual_flag in ("NORMAL", "F", "L"):
                flag_observations.append({
                    "date": date, "stadium": int(stadium), "race": int(race_no),
                    "lane": int(lane), "flag": exhibition_flag, "actual_flag": actual_flag,
                    "finish_code": finish, "actual_course": num(result_boat.get("course_number")),
                })
            # Exclude disqualification/absence codes from finish-position metrics only.
            if finish is None or finish not in (1, 2, 3, 4, 5, 6):
                continue
            item = {
                "date": date, "stadium": int(stadium), "race": int(race_no),
                "lane": int(lane), "racer_number": program_boat.get("number"),
                "flag": exhibition_flag, "actual_flag": actual_flag,
                "finish": int(finish), "exhibition_st": exhibition_st,
                "actual_st": actual_st, "exhibition_time": num(snap_boat.get("exhibition_time")),
                "course": num(snap_boat.get("course_number")),
                "actual_course": num(result_boat.get("course_number")),
                "preview_st": num(preview_boat.get("start_timing")),
            }
            rows.append(item)
            race_rows.append(item)
        if len(race_rows) >= 4:
            race_count += 1

    groups = defaultdict(list)
    actual_groups = defaultdict(list)
    lane_groups = defaultdict(list)
    racer_groups = defaultdict(list)
    racer_course_groups = defaultdict(list)
    for item in rows:
        groups[item["flag"]].append(item)
        actual_groups[item["actual_flag"]].append(item)
        lane_groups[str(item["lane"])].append(item)
        if item["racer_number"] is not None:
            racer_key = str(item["racer_number"])
            racer_groups[racer_key].append(item)
            if item["course"] is not None:
                racer_course_groups[(racer_key, str(int(item["course"])))].append(item)

    racer_date_counts = defaultdict(set)
    racer_race_counts = defaultdict(set)
    for item in rows:
        if item["racer_number"] is None:
            continue
        racer_key = str(item["racer_number"])
        racer_date_counts[racer_key].add(item["date"])
        racer_race_counts[racer_key].add((item["date"], item["stadium"], item["race"]))
    racer_profile_coverage = {
        "boats_with_racer_number": sum(item["racer_number"] is not None for item in rows),
        "boats_missing_racer_number": sum(item["racer_number"] is None for item in rows),
        "unique_racers": len(racer_race_counts),
        "snapshot_dates": len({item["date"] for item in rows}),
        "max_races_per_racer_in_current_audit": max((len(v) for v in racer_race_counts.values()), default=0),
        "racers_with_2_or_more_races": sum(len(v) >= 2 for v in racer_race_counts.values()),
        "racers_with_3_or_more_races": sum(len(v) >= 3 for v in racer_race_counts.values()),
        "racers_with_5_or_more_races": sum(len(v) >= 5 for v in racer_race_counts.values()),
    }

    rank_rows = []
    by_race = defaultdict(list)
    for item in rows:
        by_race[(item["date"], item["stadium"], item["race"])].append(item)
    rank_eligible_races = 0
    rank_excluded_incomplete_races = 0
    rank_exclusion_reasons = defaultdict(int)
    for race_rows in by_race.values():
        # Never calculate within-race ranks from a partial field: a missing boat
        # would make every following exhibition rank artificially improve.
        lanes = {item["lane"] for item in race_rows}
        complete_field = (
            len(race_rows) == 6 and lanes == {1, 2, 3, 4, 5, 6}
            and all(item["flag"] == "NORMAL" and item["exhibition_st"] is not None
                    for item in race_rows)
        )
        if not complete_field:
            rank_excluded_incomplete_races += 1
            if len(race_rows) != 6 or lanes != {1, 2, 3, 4, 5, 6}:
                rank_exclusion_reasons["missing_or_duplicate_lane_result_rows"] += 1
            missing_exhibition = sum(
                item["flag"] != "NORMAL" or item["exhibition_st"] is None
                for item in race_rows
            )
            if missing_exhibition:
                rank_exclusion_reasons["missing_or_flagged_exhibition_st"] += 1
            if any(item["actual_flag"] != "NORMAL" or item["actual_st"] is None
                   for item in race_rows):
                rank_exclusion_reasons["missing_or_flagged_actual_st"] += 1
            continue
        rank_eligible_races += 1
        valid = assign_exhibition_st_ranks(race_rows)
        for item in valid:
            if item["actual_flag"] == "NORMAL" and item["actual_st"] is not None:
                rank_rows.append(item)

    exhibition_rank_outcomes = rank_outcomes(rank_rows)
    rank_course_groups = defaultdict(list)
    for item in rank_rows:
        if item["course"] is not None and 1 <= int(item["course"]) <= 6:
            key = (str(int(item["course"])), str(int(item["exhibition_st_rank"])))
            rank_course_groups[key].append(item)
    exhibition_st_course_outcomes = {
        f"course_{course}_rank_{rank}": {
            "course": int(course), "exhibition_st_rank": int(rank),
            **rank_outcomes(value)[rank]
        }
        for (course, rank), value in sorted(rank_course_groups.items())
    }

    output = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "generated_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "matched_races": race_count,
        "matched_boats": len(rows),
        "racer_profile_coverage": racer_profile_coverage,
        "exhibition_flag_groups": {key: summarize(value) for key, value in sorted(groups.items())},
        "exhibition_flag_by_course": exhibition_flag_stratified_summaries(rows, "course"),
        "exhibition_flag_by_entry_lane": exhibition_flag_stratified_summaries(rows, "lane"),
        "exhibition_to_actual_flag": exhibition_to_actual_flag_summaries(rows),
        "actual_flag_observations_including_disqualifications": flag_observation_counts(flag_observations),
        "actual_flag_observations_by_course": flag_observation_counts(flag_observations, "actual_course"),
        "actual_flag_observations_by_entry_lane": flag_observation_counts(flag_observations, "lane"),
        "actual_start_flag_groups": {key: summarize(value) for key, value in sorted(actual_groups.items())},
        "actual_flag_by_course": actual_flag_stratified_summaries(rows, "actual_course"),
        "actual_flag_by_entry_lane": actual_flag_stratified_summaries(rows, "lane"),
        "lane_groups": {key: summarize(value) for key, value in sorted(lane_groups.items())},
        "valid_normal_exhibition_and_actual_st_rank_samples": len(rank_rows),
        "rank_eligible_complete_six_boat_races": rank_eligible_races,
        "rank_excluded_incomplete_or_missing_exhibition_races": rank_excluded_incomplete_races,
        "rank_exclusion_reason_race_counts": dict(sorted(rank_exclusion_reasons.items())),
        "exhibition_st_rank_winner_counts": {
            str(rank): sum(x["exhibition_st_rank"] == rank and x["finish"] == 1 for x in rank_rows)
            for rank in range(1, 7)
        },
        "exhibition_st_rank_outcomes": exhibition_rank_outcomes,
        "exhibition_st_rank_cluster_bootstrap": clustered_rank_bootstrap(rank_rows),
        "exhibition_st_rank_1_vs_2_paired": paired_rank_comparison(rank_rows),
        "exhibition_st_gap_outcomes": exhibition_st_gap_outcomes(rows),
        "exhibition_st_gap_by_course": exhibition_st_gap_stratified_outcomes(rows, "course"),
        "exhibition_st_gap_by_stadium": exhibition_st_gap_stadium_outcomes(rows),
        "exhibition_st_gap_paired_bootstrap": exhibition_st_gap_paired_bootstrap(rows),
        "exhibition_st_course_outcomes": exhibition_st_course_outcomes,
        "racer_samples_min_3": {
            key: summarize(value) for key, value in sorted(racer_groups.items()) if len(value) >= 3
        },
        "racer_profiles_min_5": {
            key: summarize(value) for key, value in sorted(racer_groups.items()) if len(value) >= 5
        },
        "racer_course_profiles_min_3": {
            f"{racer}:{course}": summarize(value)
            for (racer, course), value in sorted(racer_course_groups.items()) if len(value) >= 3
        },
        "limitations": [
            "Only latest official pre-deadline snapshot per race is used.",
            "Exhibition F/L and actual-race F/L are parsed separately.",
            "F/L observations are never treated as numeric normal ST.",
            "Only finish positions 1-6 are included; absence/withdrawal codes are excluded.",
            "Descriptive associations are not causal and are not used by live predictions."
        ]
    }
    with open(OUTPUT_FILE, "w", encoding="utf-8") as stream:
        json.dump(output, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({
        "matched_races": race_count, "matched_boats": len(rows),
        "exhibition_flags": {key: value["boats"] for key, value in output["exhibition_flag_groups"].items()},
        "actual_flags": {key: value["boats"] for key, value in output["actual_start_flag_groups"].items()},
        "rank_samples": len(rank_rows)
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
