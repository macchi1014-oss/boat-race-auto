#!/usr/bin/env python3
"""Evaluate the fixed 0.04-0.06 course-ST stability band as a research-only gate.

Uses frozen six-ticket shadow predictions. For races inside the predeclared
band, it selects the already-frozen speed+stability tickets; outside the band,
it keeps the baseline tickets. Production predictions are never modified.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import adaptive_profile_shadow as model

DATA = Path("data")
SHADOW = DATA / "course_st_stability_live_shadow.csv"
RESULTS = DATA / "race_results.csv"
OUT_CSV = DATA / "course_st_conditional_band_evaluation.csv"
OUT_JSON = DATA / "course_st_conditional_band_evaluation.json"
LOWER_SD = 0.04
UPPER_SD = 0.06
MIN_SD_BOATS = 3
MIN_OWN_ST = 3
PRIOR_DF = 5


def read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def valid_st(row):
    value = model.num(row.get("result_start_timing"))
    return value if value is not None and 0 < value <= 1 else None


def shrunk_sd(values, pooled_values):
    if len(values) < MIN_OWN_ST:
        return None
    mean = sum(values) / len(values)
    sample_var = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
    if len(pooled_values) < 2:
        return math.sqrt(max(0.0, sample_var))
    pooled_mean = sum(pooled_values) / len(pooled_values)
    pooled_var = sum((x - pooled_mean) ** 2 for x in pooled_values) / (len(pooled_values) - 1)
    posterior_var = (PRIOR_DF * pooled_var + (len(values) - 1) * sample_var) / (
        PRIOR_DF + len(values) - 1
    )
    return math.sqrt(max(0.0, posterior_var))


def get_course(race, lane):
    racers = race.get("racers") or {}
    preview = (race.get("preview") or {}).get("racers") or {}
    boat = racers.get(str(lane)) or {}
    preview_boat = preview.get(str(lane)) or {}
    racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
    course = str(preview_boat.get("course_number", "")).strip()
    if course not in {"1", "2", "3", "4", "5", "6"}:
        course = str(lane)
    return racer_id, course


def race_average_sd(race, target_date, history_by_racer, history_by_course):
    sds = {}
    counts = {}
    for lane in range(1, 7):
        racer_id, course = get_course(race, lane)
        if not racer_id:
            continue
        prior = [
            row for row in history_by_racer.get(racer_id, [])
            if str(row.get("date", "")) < target_date
            and str(row.get("course_number", "")).strip() == course
        ]
        own_st = [valid_st(row) for row in prior]
        own_st = [value for value in own_st if value is not None]
        pooled = [
            valid_st(row) for row in history_by_course.get(course, [])
            if str(row.get("date", "")) < target_date
        ]
        pooled = [value for value in pooled if value is not None]
        counts[str(lane)] = len(own_st)
        value = shrunk_sd(own_st, pooled)
        if value is not None:
            sds[str(lane)] = value
    if len(sds) < MIN_SD_BOATS:
        return None, len(sds), counts, sds
    return sum(sds.values()) / len(sds), len(sds), counts, sds


def split_tickets(row, prefix):
    main = model.split(row.get(prefix + "_main"))
    backup = model.split(row.get(prefix + "_backup"))
    tickets = main + backup
    if len(main) != 3 or len(backup) != 3 or len(set(tickets)) != 6:
        raise ValueError(f"Invalid frozen six-ticket set for {prefix}: "
                         f"{row.get('date')}/{row.get('stadium_number')}/{row.get('race_number')}")
    return tickets


def summarize(rows, hit_field):
    n = len(rows)
    hits = sum(int(row[hit_field]) for row in rows)
    returned = sum(int(row["payout_yen"]) for row in rows if int(row[hit_field]))
    returned_without_10k = sum(
        int(row["payout_yen"]) for row in rows
        if int(row[hit_field]) and int(row["payout_yen"]) < 10000
    )
    stake = n * 600
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2) if n else 0,
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if n else 0,
        "return_excluding_10000_yen_payouts": returned_without_10k,
        "roi_excluding_10000_yen_payouts_percent": (
            round(100 * returned_without_10k / stake, 2) if n else 0
        ),
    }


def main():
    history = model.read_csv(model.HISTORY)
    shadow = read_csv(SHADOW)
    results = model.read_csv(RESULTS)
    if not shadow:
        raise SystemExit("Frozen course-ST stability shadow predictions are missing.")

    history_by_racer = defaultdict(list)
    history_by_course = defaultdict(list)
    for row in history:
        date = str(row.get("date", ""))
        racer = str(row.get("racer_number", "")).strip()
        course = str(row.get("course_number", "")).strip()
        if date and racer:
            history_by_racer[racer].append(row)
        if date and course in {"1", "2", "3", "4", "5", "6"}:
            history_by_course[course].append(row)

    result_map = {
        model.key(row.get("date"), row.get("stadium_number"), row.get("race_number")): row
        for row in results
    }
    race_map = {}
    for path in sorted(DATA.glob("????????.json")):
        for date, venue, race_no, race in model.parse_races(path):
            race_map[model.key(date, venue, race_no)] = race

    output = []
    for source in shadow:
        race_key = model.key(source.get("date"), source.get("stadium_number"), source.get("race_number"))
        result = result_map.get(race_key)
        race = race_map.get(race_key)
        if not result or not race:
            continue
        winning = str(result.get("winning_combination", "")).strip()
        payout = model.num(result.get("payout_yen"))
        if not winning or payout is None:
            continue

        baseline = split_tickets(source, "baseline")
        speed = split_tickets(source, "course_speed")
        stability = split_tickets(source, "course_speed_stability")
        avg_sd, sd_boats, counts, sds = race_average_sd(
            race, race_key[0], history_by_racer, history_by_course
        )
        in_band = avg_sd is not None and LOWER_SD <= avg_sd < UPPER_SD
        baseline_hit = int(winning in set(baseline))
        speed_hit = int(winning in set(speed))
        stability_hit = int(winning in set(stability))
        conditional_hit = stability_hit if in_band else baseline_hit
        conditional_tickets = stability if in_band else baseline

        output.append({
            "date": race_key[0],
            "stadium_number": race_key[1],
            "race_number": race_key[2],
            "closed_at": source.get("closed_at", ""),
            "generated_at": source.get("generated_at", ""),
            "winning_combination": winning,
            "payout_yen": int(payout),
            "average_shrunk_course_st_sd": (
                round(avg_sd, 6) if avg_sd is not None else ""
            ),
            "sd_eligible_boats": sd_boats,
            "course_st_counts": ";".join(f"{lane}:{counts.get(lane, 0)}" for lane in map(str, range(1, 7))),
            "sd_by_lane": ";".join(
                f"{lane}:{sds[lane]:.6f}" for lane in sorted(sds, key=int)
            ),
            "band_applied": int(in_band),
            "baseline_hit": baseline_hit,
            "course_speed_hit": speed_hit,
            "course_speed_stability_hit": stability_hit,
            "conditional_band_hit": conditional_hit,
            "conditional_main": ";".join(conditional_tickets[:3]),
            "conditional_backup": ";".join(conditional_tickets[3:]),
        })

    output.sort(key=lambda row: (
        row["date"], int(row["stadium_number"]), int(row["race_number"])
    ))
    fields = [
        "date", "stadium_number", "race_number", "closed_at", "generated_at",
        "winning_combination", "payout_yen", "average_shrunk_course_st_sd",
        "sd_eligible_boats", "course_st_counts", "sd_by_lane", "band_applied",
        "baseline_hit", "course_speed_hit", "course_speed_stability_hit",
        "conditional_band_hit", "conditional_main", "conditional_backup",
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)

    in_band_rows = [row for row in output if int(row["band_applied"])]
    outside_rows = [row for row in output if not int(row["band_applied"])]
    by_date = {}
    for date in sorted({row["date"] for row in output}):
        subset = [row for row in output if row["date"] == date]
        by_date[date] = {
            "baseline": summarize(subset, "baseline_hit"),
            "conditional_band": summarize(subset, "conditional_band_hit"),
            "band_races": sum(int(row["band_applied"]) for row in subset),
        }

    summary = {
        "research_only": True,
        "production_predictions_changed": False,
        "source": "Frozen course_st_stability_live_shadow.csv predictions",
        "same_settled_race_sample_for_all_variants": True,
        "band_definition": "0.04 <= mean(shrunk racer-by-course ST standard deviation) < 0.06",
        "minimum_valid_boats_for_band": MIN_SD_BOATS,
        "minimum_historical_starts_per_boat": MIN_OWN_ST,
        "variance_prior_degrees_of_freedom": PRIOR_DF,
        "history_cutoff": "Strictly earlier calendar dates only; same-day history excluded",
        "settled_paired_races": len(output),
        "eligible_band_races": len(in_band_rows),
        "outside_band_or_insufficient_history_races": len(outside_rows),
        "baseline_all": summarize(output, "baseline_hit"),
        "course_speed_all": summarize(output, "course_speed_hit"),
        "course_speed_stability_all": summarize(output, "course_speed_stability_hit"),
        "conditional_band_all": summarize(output, "conditional_band_hit"),
        "baseline_in_band": summarize(in_band_rows, "baseline_hit"),
        "stability_in_band": summarize(in_band_rows, "course_speed_stability_hit"),
        "baseline_outside_band": summarize(outside_rows, "baseline_hit"),
        "conditional_outside_band": summarize(outside_rows, "conditional_band_hit"),
        "by_date": by_date,
        "caveat": (
            "Historical replay using prior-calendar-day history, not an exact timestamp "
            "reconstruction. The candidate tickets are frozen shadow predictions; this "
            "evaluation does not alter production predictions or betting."
        ),
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "settled_paired_races": len(output),
        "eligible_band_races": len(in_band_rows),
        "baseline_all": summary["baseline_all"],
        "conditional_band_all": summary["conditional_band_all"],
        "baseline_in_band": summary["baseline_in_band"],
        "stability_in_band": summary["stability_in_band"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
