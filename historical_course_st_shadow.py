#!/usr/bin/env python3
"""Two-year strictly chronological racer-profile shadow evaluation.

2024 result archives build prior racer histories. 2025 programs/previews form
predictions; 2025 results are added to history only after that calendar date
has been fully predicted and are used only as evaluation labels.
"""
import concurrent.futures
import csv
import json
import random
import time
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import requests
import historical_archive_shadow as base

OUT = Path("data/historical_course_st_shadow")
OUT.mkdir(parents=True, exist_ok=True)
API = "https://boatraceopenapi.github.io"
HEADERS = {"User-Agent": "boat-race-auto-racer-profile-research/1.0"}
WEIGHTS = (0.25, 0.50, 0.75, 1.00)
STAKE = 600  # hypothetical six-ticket stake; no live purchases
HISTORY_START = date(2024, 1, 1)
TARGET_START = date(2025, 1, 1)
TARGET_END = date(2026, 12, 6)
ALL_DATES = [(HISTORY_START + timedelta(days=i)).isoformat()
             for i in range((TARGET_END - HISTORY_START).days + 1)]
TARGET_DATES = [d for d in ALL_DATES if d >= TARGET_START.isoformat()]


def fetch_one(session, source, day):
    compact = day.replace("-", "")
    url = f"{API}/{source}/v3/{day[:4]}/{compact}.json"
    for attempt in range(4):
        try:
            response = session.get(url, headers=HEADERS, timeout=35)
            if response.status_code == 404:
                return None, "not_found"
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict) or not isinstance(payload.get(source), list):
                raise ValueError(f"Unexpected {source} payload")
            return payload[source], None
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            if attempt == 3:
                return None, error
            time.sleep(1 + attempt * 1.5)


def fetch_day(day):
    sources = ("results",) if day < TARGET_START.isoformat() else ("programs", "previews", "results")
    session = requests.Session()
    payload, errors = {}, {}
    for source in sources:
        rows, error = fetch_one(session, source, day)
        if error:
            errors[source] = error
        else:
            payload[source] = rows
    session.close()
    return day, payload, errors


def index(rows):
    return {(str(r.get("date", "")), str(r.get("stadium_number", "")), str(r.get("number", ""))): r
            for r in rows if isinstance(r, dict)}


def update_history(result_rows, history, result_date):
    for race in result_rows:
        for boat in (race.get("boats") or []):
            racer = str(boat.get("racer_number") or "").strip()
            place = base.number(boat.get("racer_place_number"))
            if not racer or place is None or not 1 <= place <= 6:
                continue
            course = str(boat.get("racer_course_number") or "").strip()
            if course not in {"1", "2", "3", "4", "5", "6"}:
                course = ""
            st = base.number(boat.get("racer_start_timing"))
            record = history[racer]
            record["records"].append({"date": result_date, "course": course, "place": place, "st": st})
            record["starts"] += 1
            record["wins"] += int(place == 1)
            record["top2"] += int(place <= 2)
            record["finish_sum"] += int(place)
            if course:
                record["course_starts"][course] += 1
                record["course_wins"][course] += int(place == 1)
            if st is not None and 0 < st <= 1:
                record["st_sum"] += st
                record["st_count"] += 1


def profile_for(history, racer, course, as_of_date):
    record = history.get(racer)
    if not record or record["starts"] <= 0:
        return None
    starts = record["starts"]
    course_starts = record["course_starts"].get(course, 0)
    course_wins = record["course_wins"].get(course, 0)
    cutoff90 = (date.fromisoformat(as_of_date) - timedelta(days=90)).isoformat()
    cutoff180 = (date.fromisoformat(as_of_date) - timedelta(days=180)).isoformat()
    recent90 = [x for x in record["records"] if cutoff90 <= x["date"] < as_of_date]
    recent180 = [x for x in record["records"] if cutoff180 <= x["date"] < as_of_date]
    def recent_metrics(items):
        if not items:
            return {"win": None, "top2": None, "finish": None, "starts": 0}
        n = len(items)
        return {
            "win": (sum(x["place"] == 1 for x in items) + 1.5) / (n + 9.0),
            "top2": (sum(x["place"] <= 2 for x in items) + 3.0) / (n + 9.0),
            "finish": (sum(x["place"] for x in items) + 9.0 * 3.5) / (n + 9.0),
            "starts": n,
        }
    r90, r180 = recent_metrics(recent90), recent_metrics(recent180)
    valid_overall_st = [x["st"] for x in record["records"]
                        if x["st"] is not None and 0 < x["st"] <= 1]
    course_st_values = [x["st"] for x in record["records"]
                        if course in {"1", "2", "3", "4", "5", "6"}
                        and x["course"] == course and x["st"] is not None
                        and 0 < x["st"] <= 1]
    course_st_count = len(course_st_values)
    overall_st_prior = (sum(valid_overall_st) / len(valid_overall_st)
                        if valid_overall_st else 0.17)
    # Shrink sparse course-specific ST toward this racer's overall historical ST.
    course_st_mean = (
        (sum(course_st_values) + 5.0 * overall_st_prior) / (course_st_count + 5.0)
        if course_st_count else None
    )
    return {
        "overall_win": (record["wins"] + 3.0) / (starts + 18.0),
        "entry_win": (course_wins + 2.0) / (course_starts + 12.0),
        "top2": (record["top2"] + 6.0) / (starts + 18.0),
        "avg_finish": (record["finish_sum"] + 18.0 * 3.5) / (starts + 18.0),
        "st_mean": (record["st_sum"] + 20.0 * 0.17) / (record["st_count"] + 20.0),
        "starts": starts,
        "course_starts": course_starts,
        "course_st_count": course_st_count,
        "course_st_mean": course_st_mean,
        "recent90_win": r90["win"], "recent90_top2": r90["top2"],
        "recent90_finish": r90["finish"], "recent90_starts": r90["starts"],
        "recent180_win": r180["win"], "recent180_top2": r180["top2"],
        "recent180_finish": r180["finish"], "recent180_starts": r180["starts"],
        "course_win": (course_wins + 1.0) / (course_starts + 6.0),
    }


def average_rank(values, higher):
    observed = [(lane, value) for lane, value in values.items() if value is not None]
    if not observed:
        return {}
    observed.sort(key=lambda x: x[1], reverse=higher)
    points = {}
    i = 0
    while i < len(observed):
        j = i + 1
        while j < len(observed) and observed[j][1] == observed[i][1]:
            j += 1
        avg = sum(len(observed) - rank for rank in range(i, j)) / (j - i)
        for lane, _ in observed[i:j]:
            points[lane] = avg
        i = j
    return points


def profile_scores(records):
    config = {
        "overall_win": (0.30, True),
        "entry_win": (0.25, True),
        "top2": (0.20, True),
        "avg_finish": (0.15, False),
        "st_mean": (0.10, False),
    }
    lanes = list(map(str, range(1, 7)))
    neutral = (len(lanes) + 1) / 2
    scores = {lane: 0.0 for lane in lanes}
    for field, (weight, higher) in config.items():
        points = average_rank(
            {lane: (records[lane].get(field) if records[lane] else None)
             for lane in lanes},
            higher,
        )
        for lane in lanes:
            scores[lane] += weight * points.get(lane, neutral)
    return scores



def feature_rank_points(profiles, fields, minimum_starts=3):
    lanes = list(map(str, range(1, 7)))
    scores = {lane: 0.0 for lane in lanes}
    used = 0
    for field, higher in fields:
        values = {}
        for lane in lanes:
            p = profiles.get(lane)
            if not p:
                values[lane] = None
                continue
            key = ("course_st_count" if field.startswith("course_st") else
                   "recent90_starts" if field.startswith("recent90") else
                   "recent180_starts" if field.startswith("recent180") else "course_starts")
            values[lane] = p.get(field) if p.get(key, 0) >= minimum_starts else None
        observed = sum(value is not None for value in values.values())
        points = average_rank(values, higher)
        if points and observed:
            neutral = (observed + 1.0) / 2.0
            used += 1
            for lane in lanes:
                scores[lane] += points.get(lane, neutral) - neutral
    if used:
        return {lane: scores[lane] / used for lane in lanes}
    return {lane: 0.0 for lane in lanes}


def build_race_boats(program, preview):
    pboats = {str(b.get("racer_boat_number")): b for b in (program.get("boats") or [])
              if b.get("racer_boat_number") is not None}
    vboats = {str(b.get("racer_boat_number")): b for b in (preview.get("boats") or [])
              if b.get("racer_boat_number") is not None}
    if set(pboats) != set(map(str, range(1, 7))):
        return None
    boats, racer_ids, courses = {}, {}, {}
    for lane in map(str, range(1, 7)):
        p, v = pboats[lane], vboats.get(lane) or {}
        racer = str(p.get("racer_number") or "").strip()
        if not racer:
            return None
        course = str(v.get("racer_course_number") or "").strip()
        # Never substitute the boat lane for an unknown actual course.
        # Entry/course changes make lane != course possible; unknown stays blank.
        if course not in {"1", "2", "3", "4", "5", "6"}:
            course = ""
        exhibition = base.number(v.get("racer_exhibition_time"))
        if exhibition == 0:
            exhibition = None
        preview_st = base.number(v.get("racer_start_timing"))
        if preview_st is not None and not (0 < preview_st <= 1):
            preview_st = None
        boats[lane] = {
            "national_win_rate": p.get("racer_national_top_1_percent"),
            "local_win_rate": p.get("racer_local_top_1_percent"),
            "motor_top_2_percent": p.get("racer_assigned_motor_top_2_percent"),
            "average_start_timing": p.get("racer_average_start_timing"),
            "exhibition_time": exhibition,
            "preview_start_timing": preview_st,
        }
        racer_ids[lane] = racer
        courses[lane] = course
    if len(set(racer_ids.values())) != 6:
        return None
    return boats, racer_ids, courses


def base_scores(boats):
    metrics = [
        ("national_win_rate", True, 2),
        ("local_win_rate", True, 1),
        ("motor_top_2_percent", True, 2),
        ("average_start_timing", False, 1),
        ("exhibition_time", False, 2),
    ]
    scores = {str(i): 0.0 for i in range(1, 7)}
    used = 0
    for field, higher, weight in metrics:
        points = base.rank_points(boats, field, higher, weight)
        if points:
            used += 1
            for lane, value in points.items():
                scores[lane] += value
    return scores if used >= 3 else None


def partial_preview_st_points(boats, weight, minimum_coverage=4):
    """Rank available exhibition ST values; missing lanes receive neutral points."""
    observed = []
    for lane in map(str, range(1, 7)):
        value = base.number(boats[lane].get("preview_start_timing"))
        if value is not None and 0 < value <= 1:
            observed.append((lane, value))
    n = len(observed)
    if n < minimum_coverage:
        return {}
    observed.sort(key=lambda item: item[1])
    scale = 6.0 / n
    neutral = ((n + 1.0) / 2.0) * scale * weight
    points = {lane: neutral for lane in map(str, range(1, 7))}
    for rank, (lane, _) in enumerate(observed):
        points[lane] = (n - rank) * scale * weight
    return points


def make_secondary_tickets(scores, profile_scores, profiles, weight, pool_size=4,
                            selection_mode="top"):
    """Keep the baseline first-place axis; optionally diversify the six tickets."""
    pool = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:pool_size]
    if len(pool) != pool_size or pool_size < 4:
        return None
    combos = []
    for first, second, third in __import__("itertools").permutations(pool, 3):
        second_profile = profiles[second]
        third_profile = profiles[third]
        second_reliability = (second_profile["starts"] / (second_profile["starts"] + 2.0)
                              if second_profile else 0.0)
        third_reliability = (third_profile["starts"] / (third_profile["starts"] + 2.0)
                             if third_profile else 0.0)
        total = (
            scores[first] * 3
            + (scores[second] + weight * profile_scores[second] * second_reliability) * 2
            + scores[third] + weight * profile_scores[third] * third_reliability
        )
        combos.append((total, first, second, third))
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    baseline_axis = pool[0]

    def choose(items, diversity_key=None):
        if diversity_key is None:
            return items[:3]
        chosen, seen = [], set()
        for item in items:
            key = diversity_key(item)
            if key not in seen:
                chosen.append(item)
                seen.add(key)
                if len(chosen) == 3:
                    return chosen
        for item in items:
            if item not in chosen:
                chosen.append(item)
                if len(chosen) == 3:
                    break
        return chosen

    main_items = [x for x in combos if x[1] == baseline_axis]
    backup_items = [x for x in combos if x[1] != baseline_axis]
    main_key = (lambda x: x[2]) if selection_mode in {"diverse_second", "diverse_both"} else None
    backup_key = (lambda x: x[1]) if selection_mode in {"diverse_backup_axis", "diverse_both"} else None
    if selection_mode not in {"top", "diverse_second", "diverse_backup_axis", "diverse_both"}:
        raise ValueError(f"Unknown secondary ticket selection mode: {selection_mode}")
    main = ["-".join(x[1:]) for x in choose(main_items, main_key)]
    backup = ["-".join(x[1:]) for x in choose(backup_items, backup_key)]
    if len(main) != 3 or len(backup) != 3 or len(set(main + backup)) != 6:
        return None
    return {"main": main, "backup": backup}


def summarize(rows, hit_field="hit", return_field="return_yen"):
    n = len(rows)
    if not n:
        return {"races": 0, "hits": 0, "hit_rate_percent": None,
                "stake_yen": 0, "return_yen": 0, "profit_yen": 0, "roi_percent": None}
    hits = sum(int(r[hit_field]) for r in rows)
    returned = sum(int(r[return_field]) for r in rows)
    stake = n * STAKE
    return {"races": n, "hits": hits, "hit_rate_percent": round(100 * hits / n, 2),
            "stake_yen": stake, "return_yen": returned, "profit_yen": returned - stake,
            "roi_percent": round(100 * returned / stake, 2)}


def main():
    downloaded, errors = {}, {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(fetch_day, day) for day in ALL_DATES]
        for future in concurrent.futures.as_completed(futures):
            day, payload, day_errors = future.result()
            downloaded[day] = payload
            if day_errors:
                errors[day] = day_errors

    history = defaultdict(lambda: {
        "starts": 0, "wins": 0, "top2": 0, "finish_sum": 0,
        "st_sum": 0.0, "st_count": 0,
        "course_starts": defaultdict(int), "course_wins": defaultdict(int),
        "records": [],
    })
    diagnostics = {"history_dates_ok": 0, "target_dates_ok": 0,
                   "history_result_races": 0, "target_paired_races": 0}
    # Seed racer tendencies from all 2024 results.
    for day in ALL_DATES:
        if day >= TARGET_START.isoformat():
            break
        payload = downloaded.get(day) or {}
        if "results" not in payload:
            continue
        diagnostics["history_dates_ok"] += 1
        diagnostics["history_result_races"] += len(payload["results"])
        update_history(payload["results"], history, day)

    output = []
    daily = {}
    for day in TARGET_DATES:
        payload = downloaded.get(day) or {}
        if not all(s in payload for s in ("programs", "previews", "results")):
            daily[day] = {"status": "incomplete_source", "errors": errors.get(day, {})}
            continue
        programs, previews, results = (index(payload[s]) for s in ("programs", "previews", "results"))
        date_rows = []
        skipped = defaultdict(int)
        for race_key in sorted(set(programs) & set(previews) & set(results)):
            built = build_race_boats(programs[race_key], previews[race_key])
            if built is None:
                skipped["invalid_boat_or_racer_ids"] += 1
                continue
            boats, racer_ids, courses = built
            scores = base_scores(boats)
            if scores is None:
                skipped["baseline_insufficient_metrics"] += 1
                continue

            # Strictly prior-date history only: history is not updated until all
            # predictions for this calendar date have been created.
            profiles = {
                lane: profile_for(history, racer_ids[lane], courses[lane], day)
                for lane in map(str, range(1, 7))
            }
            p_scores = profile_scores(profiles)
            variants = {"baseline": base.make_tickets(scores)}
            r90 = feature_rank_points(profiles, [("recent90_win", True), ("recent90_top2", True), ("recent90_finish", False)], 3)
            r180 = feature_rank_points(profiles, [("recent180_win", True), ("recent180_top2", True), ("recent180_finish", False)], 4)
            course = feature_rank_points(profiles, [("course_win", True)], 3)
            combined = {lane: 0.5 * r90[lane] + 0.5 * course[lane] for lane in map(str, range(1, 7))}
            for name, points in (("recent90", r90), ("recent180", r180), ("course", course), ("recent90_course", combined)):
                variants[name] = base.make_tickets({lane: scores[lane] + points[lane] for lane in map(str, range(1, 7))})
            for weight in WEIGHTS:
                adjusted = {}
                for lane in map(str, range(1, 7)):
                    profile = profiles[lane]
                    reliability = profile["starts"] / (profile["starts"] + 2.0) if profile else 0.0
                    adjusted[lane] = scores[lane] + weight * p_scores[lane] * reliability
                suffix = f"{int(weight * 100):03d}"
                variants[f"w{suffix}"] = base.make_tickets(adjusted)
                variants[f"sec{suffix}"] = make_secondary_tickets(scores, p_scores, profiles, weight)

            # Start-exhibition ST is a pre-race signal. Test it as an added
            # rank feature, with no outcome fields involved in ticket creation.
            for st_weight in (1, 2):
                st_points = base.rank_points(boats, "preview_start_timing", False, st_weight)
                adjusted_st = {
                    lane: scores[lane] + st_points.get(lane, 0.0)
                    for lane in map(str, range(1, 7))
                }
                variants[f"st{st_weight}"] = base.make_tickets(adjusted_st)
                partial_points = partial_preview_st_points(boats, st_weight, minimum_coverage=4)
                adjusted_partial = {
                    lane: scores[lane] + partial_points.get(lane, 0.0)
                    for lane in map(str, range(1, 7))
                }
                variants[f"stp{st_weight}"] = base.make_tickets(adjusted_partial)

            # Historical actual-race ST by the previewed course. The history
            # is strictly prior-calendar-date only and unknown courses stay missing.
            course_st_coverage = {}
            for minimum in (1, 3, 5):
                course_st_points = feature_rank_points(
                    profiles, [("course_st_mean", False)], minimum_starts=minimum
                )
                adjusted_course_st = {
                    lane: scores[lane] + course_st_points[lane]
                    for lane in map(str, range(1, 7))
                }
                variants[f"course_st_min{minimum}"] = base.make_tickets(adjusted_course_st)
                course_st_coverage[minimum] = sum(
                    1 for p in profiles.values()
                    if p and p.get("course_st_count", 0) >= minimum
                )
            course_st_points = feature_rank_points(
                profiles, [("course_st_mean", False)], minimum_starts=3
            )
            preview_points = base.rank_points(boats, "preview_start_timing", False, 1)
            adjusted_both_st = {
                lane: scores[lane] + course_st_points[lane] + preview_points.get(lane, 0.0)
                for lane in map(str, range(1, 7))
            }
            variants["course_st_min3_plus_preview_st1"] = base.make_tickets(adjusted_both_st)

            # Secondary-only challenger: preserve the baseline 1st-place axis,
            # then blend historical profile with course ST and/or preview ST
            # exclusively for 2nd/3rd ordering.
            preview_secondary = partial_preview_st_points(boats, 1, minimum_coverage=4)
            preview_mean = (sum(preview_secondary.values()) / 6.0
                            if preview_secondary else 0.0)
            preview_secondary = {
                lane: preview_secondary.get(lane, preview_mean) - preview_mean
                for lane in map(str, range(1, 7))
            }
            secondary_sources = {
                "profile_course_st": {
                    lane: 0.5 * p_scores[lane] + 0.5 * course_st_points[lane]
                    for lane in map(str, range(1, 7))
                },
                "profile_preview_st": {
                    lane: 0.5 * p_scores[lane] + 0.5 * preview_secondary[lane]
                    for lane in map(str, range(1, 7))
                },
                "profile_course_preview_st": {
                    lane: (p_scores[lane] + course_st_points[lane] +
                           preview_secondary[lane]) / 3.0
                    for lane in map(str, range(1, 7))
                },
            }
            # Expand the 2nd/3rd-place candidate pool to five or six boats.
            # The baseline first-place axis and six-ticket budget stay fixed.
            secondary_pool_sources = {
                **secondary_sources,
                **{
                    f"pool{pool_size}_{source_name}": source_scores
                    for pool_size in (5, 6)
                    for source_name, source_scores in secondary_sources.items()
                },
            }
            for source_name, source_scores in secondary_pool_sources.items():
                pool_size = int(source_name[4]) if source_name.startswith("pool") else 4
                for weight in WEIGHTS:
                    suffix = f"{int(weight * 100):03d}"
                    variants[f"sec_{source_name}_{suffix}"] = make_secondary_tickets(
                        scores, source_scores, profiles, weight, pool_size=pool_size
                    )
            # On the five-boat pool, compare diversity policies while keeping
            # the 3-main + 3-backup budget fixed.
            for source_name, source_scores in secondary_sources.items():
                for mode in ("diverse_second", "diverse_backup_axis", "diverse_both"):
                    for weight in WEIGHTS:
                        suffix = f"{int(weight * 100):03d}"
                        family = f"pool5_{source_name}_{mode}"
                        variants[f"sec_{family}_{suffix}"] = make_secondary_tickets(
                            scores, source_scores, profiles, weight,
                            pool_size=5, selection_mode=mode
                        )

            payouts = base.get_payouts(results[race_key])
            if not payouts:
                skipped["missing_or_void_trifecta_payout"] += 1
                continue
            diagnostics["target_paired_races"] += 1
            for variant, tickets in variants.items():
                if tickets is None:
                    skipped[f"{variant}_invalid_tickets"] += 1
                    continue
                row = {
                    "date": race_key[0], "stadium_number": race_key[1],
                    "race_number": race_key[2], "variant": variant,
                    "main_candidates": ";".join(tickets["main"]),
                    "backup_candidates": ";".join(tickets["backup"]),
                    **base.evaluate(tickets, payouts),
                    "profile_coverage_boats": sum(p is not None for p in profiles.values()),
                    "minimum_prior_starts": min(p["starts"] if p else 0 for p in profiles.values()),
                    "preview_st_coverage": sum(boats[lane]["preview_start_timing"] is not None for lane in boats),
                    "course_st_coverage_min1": course_st_coverage[1],
                    "course_st_coverage_min3": course_st_coverage[3],
                    "course_st_coverage_min5": course_st_coverage[5],
                    "six_unique": 1,
                }
                output.append(row)
                date_rows.append(row)

        # Update racer history only after every race on this date has been predicted.
        update_history(payload["results"], history, day)
        diagnostics["target_dates_ok"] += 1
        daily[day] = {
            "status": "ok",
            "program_races": len(programs),
            "preview_races": len(previews),
            "result_races": len(results),
            "paired_races": len({(r["stadium_number"], r["race_number"]) for r in date_rows
                                 if r["variant"] == "baseline"}),
            "skipped": dict(skipped),
        }

    if not output:
        raise SystemExit("No two-year racer-profile shadow races were evaluated.")
    variants = (["baseline", "recent90", "recent180", "course", "recent90_course"] +
                [name for w in WEIGHTS for name in (f"w{int(w * 100):03d}", f"sec{int(w * 100):03d}")] +
                ["st1", "st2", "stp1", "stp2",
                 "course_st_min1", "course_st_min3", "course_st_min5",
                 "course_st_min3_plus_preview_st1"] +
                [f"sec_{source}_{int(w * 100):03d}"
                 for source in ("profile_course_st",
                                "profile_preview_st", "profile_course_preview_st")
                 for w in WEIGHTS] +
                [f"sec_{source}_{int(w * 100):03d}"
                 for source in ("pool5_profile_course_st", "pool5_profile_preview_st",
                                "pool5_profile_course_preview_st",
                                "pool6_profile_course_st", "pool6_profile_preview_st",
                                "pool6_profile_course_preview_st")
                 for w in WEIGHTS])
    variants += [
        f"sec_pool5_{source}_{mode}_{int(w * 100):03d}"
        for source in ("profile_course_st", "profile_preview_st", "profile_course_preview_st")
        for mode in ("diverse_second", "diverse_backup_axis", "diverse_both")
        for w in WEIGHTS
    ]
    by_variant = {}
    for variant in variants:
        subset = [r for r in output if r["variant"] == variant]
        by_variant[variant] = summarize(subset)
        if len(subset) != diagnostics["target_paired_races"]:
            raise SystemExit(f"Unequal sample for {variant}: {len(subset)}")

    dates = sorted({r["date"] for r in output if r["variant"] == "baseline"})
    # Freeze all model/weight selection on 2025; 2026 is a fully later holdout.
    split = next((i for i, day in enumerate(dates) if day >= "2026-01-01"), len(dates))
    if split == 0 or split == len(dates):
        raise SystemExit("Need complete 2025 training and 2026 holdout date ranges")
    train_dates, test_dates = set(dates[:split]), set(dates[split:])
    train = [r for r in output if r["date"] in train_dates]
    test = [r for r in output if r["date"] in test_dates]
    # Select only among the four predeclared profile-strength weights.
    # Recent-form/course-only and exhibition-ST variants remain descriptive
    # shadow comparisons and cannot win the holdout selection by chance.
    selection_variants = [f"w{int(w * 100):03d}" for w in WEIGHTS]
    train_scores = {
        variant: summarize([r for r in train if r["variant"] == variant])
        for variant in selection_variants
    }
    def variant_strength(name):
        if name in {"recent90", "recent180", "course", "recent90_course"}:
            return 1
        if name.startswith("stp"):
            return int(name[3:])
        if name.startswith("st"):
            return int(name[2:])
        return int(name[-3:])

    selected = max(
        selection_variants,
        key=lambda v: (train_scores[v]["roi_percent"], -variant_strength(v))
    )
    test_summary = {
        variant: summarize([r for r in test if r["variant"] == variant])
        for variant in variants
    }

    # Fair chronological selection: choose each secondary-only feature blend
    # and its strength using 2025 ROI only, then evaluate once on 2026.
    secondary_only_report = {}
    secondary_sources_for_selection = (
        "profile_course_st", "profile_preview_st", "profile_course_preview_st",
        "pool5_profile_course_st", "pool5_profile_preview_st",
        "pool5_profile_course_preview_st",
        "pool6_profile_course_st", "pool6_profile_preview_st",
        "pool6_profile_course_preview_st",
        "pool5_profile_course_st_diverse_second",
        "pool5_profile_course_st_diverse_backup_axis",
        "pool5_profile_course_st_diverse_both",
        "pool5_profile_preview_st_diverse_second",
        "pool5_profile_preview_st_diverse_backup_axis",
        "pool5_profile_preview_st_diverse_both",
        "pool5_profile_course_preview_st_diverse_second",
        "pool5_profile_course_preview_st_diverse_backup_axis",
        "pool5_profile_course_preview_st_diverse_both",
    )
    for source_index, source_name in enumerate(secondary_sources_for_selection):
        candidate_names = [
            f"sec_{source_name}_{int(w * 100):03d}" for w in WEIGHTS
        ]
        train_scores_for_source = {
            name: summarize([r for r in train if r["variant"] == name])
            for name in candidate_names
        }
        chosen_name = max(
            candidate_names,
            key=lambda name: (
                train_scores_for_source[name]["roi_percent"],
                -int(name[-3:]),
            ),
        )
        base_rows = [r for r in test if r["variant"] == "baseline"]
        chosen_rows = [r for r in test if r["variant"] == chosen_name]
        key_fields = ("date", "stadium_number", "race_number")
        if [tuple(r[k] for k in key_fields) for r in base_rows] != [
            tuple(r[k] for k in key_fields) for r in chosen_rows
        ]:
            raise SystemExit(f"Secondary paired sample mismatch: {chosen_name}")

        daily_delta = defaultdict(lambda: [0, 0, 0, 0, 0])
        for base_row, chosen_row in zip(base_rows, chosen_rows):
            bucket = daily_delta[base_row["date"]]
            bucket[0] += int(chosen_row["return_yen"]) - int(base_row["return_yen"])
            bucket[1] += int(chosen_row["hit"]) - int(base_row["hit"])
            bucket[2] += int(chosen_row["main_hit"]) - int(base_row["main_hit"])
            bucket[3] += int(chosen_row["backup_hit"]) - int(base_row["backup_hit"])
            bucket[4] += 1
        day_values = [daily_delta[d] for d in sorted(daily_delta)]
        rng_secondary = random.Random(20261207 + source_index)
        boot = [[], [], [], []]
        n_days = len(day_values)
        for _ in range(2000):
            totals = [0, 0, 0, 0, 0]
            for _ in range(n_days):
                sample = day_values[rng_secondary.randrange(n_days)]
                for j in range(5):
                    totals[j] += sample[j]
            if totals[4]:
                boot[0].append(totals[0] / (totals[4] * STAKE) * 100)
                boot[1].append(totals[1] / totals[4] * 100)
                boot[2].append(totals[2] / totals[4] * 100)
                boot[3].append(totals[3] / totals[4] * 100)

        def secondary_percentile(values, probability):
            ordered = sorted(values)
            position = (len(ordered) - 1) * probability
            lower = int(position)
            upper = min(lower + 1, len(ordered) - 1)
            fraction = position - lower
            return round(ordered[lower] * (1 - fraction) +
                         ordered[upper] * fraction, 2)

        secondary_only_report[source_name] = {
            "selected_variant_on_2025_only": chosen_name,
            "train_results_by_strength": train_scores_for_source,
            "test_results_2026": summarize(chosen_rows),
            "paired_delta_vs_baseline": {
                "roi_percentage_points": round(
                    sum(x[0] for x in day_values) /
                    (sum(x[4] for x in day_values) * STAKE) * 100, 2
                ),
                "hit_rate_percentage_points": round(
                    sum(x[1] for x in day_values) /
                    sum(x[4] for x in day_values) * 100, 2
                ),
                "main_hit_rate_percentage_points": round(
                    sum(x[2] for x in day_values) /
                    sum(x[4] for x in day_values) * 100, 2
                ),
                "backup_hit_rate_percentage_points": round(
                    sum(x[3] for x in day_values) /
                    sum(x[4] for x in day_values) * 100, 2
                ),
                "bootstrap_95pct_ci_roi": [
                    secondary_percentile(boot[0], 0.025),
                    secondary_percentile(boot[0], 0.975),
                ],
                "bootstrap_95pct_ci_hit_rate": [
                    secondary_percentile(boot[1], 0.025),
                    secondary_percentile(boot[1], 0.975),
                ],
                "bootstrap_95pct_ci_main_hit_rate": [
                    secondary_percentile(boot[2], 0.025),
                    secondary_percentile(boot[2], 0.975),
                ],
                "bootstrap_95pct_ci_backup_hit_rate": [
                    secondary_percentile(boot[3], 0.025),
                    secondary_percentile(boot[3], 0.975),
                ],
                "bootstrap_replicates": 2000,
                "bootstrap_unit": "calendar_date_cluster",
                "bootstrap_cluster_count": n_days,
            },
        }

    baseline_test = [r for r in test if r["variant"] == "baseline"]
    selected_test = [r for r in test if r["variant"] == selected]
    paired = {
        "both_hit": sum(a["hit"] == 1 and b["hit"] == 1
                        for a, b in zip(baseline_test, selected_test)),
        "baseline_only_hit": sum(a["hit"] == 1 and b["hit"] == 0
                                 for a, b in zip(baseline_test, selected_test)),
        "selected_only_hit": sum(a["hit"] == 0 and b["hit"] == 1
                                 for a, b in zip(baseline_test, selected_test)),
        "both_miss": sum(a["hit"] == 0 and b["hit"] == 0
                         for a, b in zip(baseline_test, selected_test)),
        "incremental_return_yen": sum(
            int(b["return_yen"]) - int(a["return_yen"])
            for a, b in zip(baseline_test, selected_test)
        ),
    }
    # Paired bootstrap uncertainty for the training-selected variant.
    # Keep baseline/selected races paired, then aggregate by calendar day.
    rng = random.Random(20261205)
    if [
        (r["date"], r["stadium_number"], r["race_number"]) for r in baseline_test
    ] != [
        (r["date"], r["stadium_number"], r["race_number"]) for r in selected_test
    ]:
        raise SystemExit("Paired bootstrap requires identical race ordering")
    paired_deltas = [
        (a["date"], int(b["return_yen"]) - int(a["return_yen"]),
         int(b["hit"]) - int(a["hit"]))
        for a, b in zip(baseline_test, selected_test)
    ]
    # Resample whole calendar days, preserving within-day dependence.
    # Pre-aggregate each day so 2,000 replicates avoid repeatedly flattening
    # every race list; this is mathematically equivalent to summing its races.
    date_clusters = defaultdict(lambda: [0, 0, 0])
    for day, return_delta, hit_delta in paired_deltas:
        date_clusters[day][0] += return_delta
        date_clusters[day][1] += hit_delta
        date_clusters[day][2] += 1
    cluster_days = sorted(date_clusters)
    cluster_totals = [date_clusters[day] for day in cluster_days]
    bootstrap_roi_deltas = []
    bootstrap_hit_deltas = []
    if cluster_totals:
        n_days = len(cluster_totals)
        for _ in range(2000):
            total_return_delta = 0
            total_hit_delta = 0
            sample_races = 0
            for _ in range(n_days):
                day_total = cluster_totals[rng.randrange(n_days)]
                total_return_delta += day_total[0]
                total_hit_delta += day_total[1]
                sample_races += day_total[2]
            if not sample_races:
                continue
            bootstrap_roi_deltas.append(total_return_delta / (sample_races * STAKE) * 100)
            bootstrap_hit_deltas.append(total_hit_delta / sample_races * 100)
    def percentile(values, p):
        if not values:
            return None
        ordered = sorted(values)
        pos = (len(ordered) - 1) * p
        lo = int(pos)
        hi = min(lo + 1, len(ordered) - 1)
        frac = pos - lo
        return round(ordered[lo] * (1 - frac) + ordered[hi] * frac, 2)
    paired["roi_delta_percentage_points"] = round(
        sum(x[1] for x in paired_deltas) / len(paired_deltas) / STAKE * 100, 2
    ) if paired_deltas else None
    paired["hit_rate_delta_percentage_points"] = round(
        sum(x[2] for x in paired_deltas) / len(paired_deltas) * 100, 2
    ) if paired_deltas else None
    paired["bootstrap_95pct_ci_roi_delta_percentage_points"] = [
        percentile(bootstrap_roi_deltas, 0.025),
        percentile(bootstrap_roi_deltas, 0.975),
    ]
    paired["bootstrap_95pct_ci_hit_rate_delta_percentage_points"] = [
        percentile(bootstrap_hit_deltas, 0.025),
        percentile(bootstrap_hit_deltas, 0.975),
    ]
    paired["bootstrap_replicates"] = 2000
    paired["bootstrap_seed"] = 20261205
    paired["bootstrap_unit"] = "calendar_date_cluster"
    paired["bootstrap_cluster_count"] = len(cluster_days)

    by_quarter = {}
    for quarter in range(1, 5):
        months = range((quarter - 1) * 3 + 1, quarter * 3 + 1)
        subset = [r for r in output if int(r["date"][5:7]) in months]
        by_quarter[f"2025-Q{quarter}"] = {
            variant: summarize([r for r in subset if r["variant"] == variant])
            for variant in variants
        }

    output.sort(key=lambda r: (r["date"], int(r["stadium_number"]),
                               int(r["race_number"]), r["variant"]))
    csv_path = OUT / "historical_course_st_shadow.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)

    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_calendar_dates_only": True,
        "same_race_sample_for_all_variants": True,
        "secondary_only_variants_keep_baseline_first_place_axis": True,
        "secondary_only_course_st_preview_st_combinations_tested": True,
        "secondary_pool5_pool6_tested": True,
        "preview_start_timing_used_as_pre_race_feature": True,
        "partial_preview_st_ranking_minimum_four_boats": True,
        "recent_form_90_and_180_day_features": True,
        "course_aptitude_feature": True,
        "strict_prior_date_recent_form": True,
        "course_specific_actual_st_feature": True,
        "course_st_shrinkage_prior_strength": 5.0,
        "course_st_sample_thresholds_tested": [1, 3, 5],
        "unknown_preview_course_remains_missing": True,
        "history_source": "2024 daily results archives; target-day results are added only after that date's predictions",
        "target_period": ["2025-01-01", "2026-12-06"],
        "history_period": ["2024-01-01", "2024-12-31"],
        "stake_assumption": "600 yen per race (six tickets x 100 yen); hypothetical only",
        "history_diagnostics": diagnostics,
        "history_dates_with_results": diagnostics["history_dates_ok"],
        "target_dates_with_complete_sources": diagnostics["target_dates_ok"],
        "paired_races": diagnostics["target_paired_races"],
        "date_range": [dates[0], dates[-1]],
        "variants_full_year": by_variant,
        "chronological_holdout": {
            "selection_rule": "Select only among four predeclared profile-strength weights (0.25, 0.50, 0.75, 1.00) using 2025 calendar dates only; lower weight wins ties. Other exploratory variants cannot enter this selection.",
            "train_date_range": [dates[0], dates[split - 1]],
            "test_date_range": [dates[split], dates[-1]],
            "train_races": len([r for r in train if r["variant"] == "baseline"]),
            "test_races": len(baseline_test),
            "train_baseline": summarize([r for r in train if r["variant"] == "baseline"]),
            "train_weight_results": train_scores,
            "selected_weight": selected,
            "test_results": test_summary,
            "secondary_only_chronological_selection": secondary_only_report,
            "paired_outcomes": paired,
            "paired_bootstrap_unit": "calendar date cluster; baseline and selected variant resampled together",
        },
        "by_quarter": by_quarter,
        "daily_diagnostics": daily,
        "source_errors": errors,
        "caveats": [
            "Only official-style pre-race program fields and archived preview fields form predictions; result feeds are used only after prediction for labels and subsequent-date racer history.",
            "Archived preview values are final snapshots and may differ from the exact values visible at the deadline.",
            "Course-specific historical ST uses actual prior-race course and ST from results; the target course is the archived preview course, which may differ from the exact deadline value.",
            "Course ST mean is shrunk toward the racer's overall prior ST mean with prior strength 5; only earlier calendar dates are used.",
            "Course ST thresholds 1, 3, and 5 are exploratory; 2026 is the later holdout and must not be used to tune further.",
            "Racer history is limited to the 2024 result archive plus earlier calendar dates in the 2025-2026 target period; it is not a complete career-history database.",
            "Six tickets x 100 yen is a hypothetical accounting assumption, not a purchase record.",
            "Pool-size challengers widen only secondary candidates; baseline first-place axis and six tickets are retained.",
            "Profile weight is selected using 2025 only and evaluated on later 2026 dates; 2026 source coverage and archive preview snapshot limitations still apply.",
        ],
    }
    (OUT / "historical_course_st_shadow.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "history_diagnostics": diagnostics,
        "paired_races": diagnostics["target_paired_races"],
        "variants_full_year": by_variant,
        "chronological_holdout": report["chronological_holdout"],
        "by_quarter": by_quarter,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

# Research workflow validation fix trigger: no prediction logic change.
