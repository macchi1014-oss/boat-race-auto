#!/usr/bin/env python3
"""Research-only adaptive motor weight ablation gated by pre-race rising candidate count.

Motor identity is scoped to (stadium_number, motor_number). Every feature uses
completed races from earlier calendar dates only. Frozen six-ticket predictions
are append-only and never alter production predictions.
"""
import csv
import json
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import adaptive_profile_shadow as base
import racer_trend_live_shadow as racer_model

JST = ZoneInfo("Asia/Tokyo")
DATA = Path("data")
SHADOW = DATA / "adaptive_motor_candidate_shadow.csv"
EVAL_CSV = DATA / "adaptive_motor_candidate_shadow_evaluation.csv"
EVAL_JSON = DATA / "adaptive_motor_candidate_shadow_evaluation.json"
RACER_WEIGHT = 0.20
MOTOR_WEIGHT = 0.30
SHRINK_K = 5.0
FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "racer_weight", "motor_weight", "shrink_k",
    "baseline_main", "baseline_backup", "racer_only_main", "racer_only_backup", "combined_main", "combined_backup",
    "eligible_racers", "eligible_motors", "rising_motors",
    "rising_candidates", "rising_motor_candidate_count", "average_motor_starts", "average_motor_recent5_finish",
    "average_motor_recent10_finish", "average_motor_recent5_top2",
]


def read_rows(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_rows(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def parse_deadline(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except ValueError:
        return None


def motor_metrics(rows, target_date):
    valid = []
    for row in rows:
        if not row.get("date") or row["date"] >= target_date:
            continue
        place = base.num(row.get("place_number"))
        if place is None or not 1 <= place <= 6:
            continue
        valid.append((row, int(place)))
    valid.sort(key=lambda x: (
        x[0].get("date", ""),
        int(base.num(x[0].get("race_number")) or 0),
        int(base.num(x[0].get("entry_number")) or 0),
    ))
    places = [p for _, p in valid]
    if not places:
        return None
    r5, r10, r20 = places[-5:], places[-10:], places[-20:]
    p5 = places[-10:-5]
    top2_5 = sum(p <= 2 for p in r5) / len(r5)
    top2_prev = sum(p <= 2 for p in p5) / len(p5) if p5 else None
    avg5 = statistics.mean(r5)
    avg10 = statistics.mean(r10)
    avg20 = statistics.mean(r20)
    return {
        "starts": len(places),
        "recent5_n": len(r5),
        "recent5_finish": avg5,
        "recent10_finish": avg10,
        "recent20_finish": avg20,
        "recent20_n": len(r20),
        "recent5_top2": top2_5,
        "recent5_top3": sum(p <= 3 for p in r5) / len(r5),
        "finish_improvement": (statistics.mean(p5) - avg5) if p5 else None,
        "top2_improvement": (top2_5 - top2_prev) if top2_prev is not None else None,
    }



def adaptive_motor_weight(candidate_count):
    """Gate motor trend influence by the number of qualifying rising motors."""
    if candidate_count <= 0:
        return 0.0
    if candidate_count == 1:
        return MOTOR_WEIGHT * 0.5
    return MOTOR_WEIGHT


def base_scores_without_static_motor(prediction):
    """Remove the existing static motor metric before adding rolling motor form."""
    scores = base.current_base_scores(prediction)
    try:
        details = json.loads(prediction.get("evaluation_details") or "{}")
    except json.JSONDecodeError:
        details = {}
    motor_detail = details.get("motor_top_2_percent") or {}
    motor_points = motor_detail.get("points") or {}
    for lane, points in motor_points.items():
        if lane in scores:
            scores[lane] -= base.num(points) or 0.0
    return scores

def rank_points(records):
    lanes = list(records)
    neutral = (len(lanes) + 1) / 2
    configs = [
        ("recent5_finish", 0.30, False),
        ("recent10_finish", 0.15, False),
        ("recent20_finish", 0.10, False),
        ("recent5_top2", 0.20, True),
        ("finish_improvement", 0.15, True),
        ("top2_improvement", 0.10, True),
    ]
    scores = {lane: 0.0 for lane in lanes}
    used = {lane: 0.0 for lane in lanes}
    for field, weight, higher in configs:
        values = {
            lane: (metric.get(field) if metric and metric["recent5_n"] >= 3 else None)
            for lane, metric in records.items()
        }
        points = base.average_rank_points(values, higher)
        for lane in lanes:
            if lane in points:
                scores[lane] += points[lane] * weight
                used[lane] += weight
    return {lane: (scores[lane] / used[lane] if used[lane] else neutral)
            for lane in lanes}


def summarize(rows, field):
    n = len(rows)
    hits = sum(int(r[field]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[field]))
    stake = n * 600
    return {
        "races": n, "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2) if n else 0,
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if n else 0,
    }


def summarize_candidate_buckets(rows):
    """Compare baseline, racer-only control, and adaptive motor picks by gate tier."""
    buckets = {"0": [], "1": [], "2+": []}
    for row in rows:
        try:
            count = int(row.get("rising_motor_candidate_count", 0) or 0)
        except (TypeError, ValueError):
            continue
        bucket = "0" if count == 0 else ("1" if count == 1 else "2+")
        buckets[bucket].append(row)

    output = {}
    for bucket, members in buckets.items():
        baseline = summarize(members, "baseline_hit")
        combined = summarize(members, "combined_hit")
        control = [r for r in members if r.get("racer_only_hit") in (0, 1, "0", "1")]
        racer_only = summarize(control, "racer_only_hit")
        combined_control = summarize(control, "combined_hit")
        output[bucket] = {
            "races": len(members),
            "baseline": baseline,
            "racer_only_control": racer_only,
            "adaptive_motor": combined,
            "adaptive_vs_baseline_roi_delta_percentage_points": (
                round(combined["roi_percent"] - baseline["roi_percent"], 2) if members else None
            ),
            "motor_increment_control_races": len(control),
            "motor_increment_roi_delta_percentage_points": (
                round(combined_control["roi_percent"] - racer_only["roi_percent"], 2)
                if control else None
            ),
        }
    return output


def main():
    now = datetime.now(JST)
    history = base.read_csv(base.HISTORY)
    predictions = base.read_csv(base.PREDICTIONS)
    results = base.read_csv(base.RESULTS)
    by_racer = defaultdict(list)
    by_motor = defaultdict(list)
    for row in history:
        date = row.get("date", "")
        if not date:
            continue
        racer_id = str(row.get("racer_number", "")).strip()
        if racer_id:
            by_racer[racer_id].append(row)
        motor_no = str(row.get("motor_number", "")).strip()
        venue = str(row.get("stadium_number", "")).strip()
        if motor_no and venue:
            by_motor[(venue, motor_no)].append(row)

    race_map = {}
    for path in sorted(DATA.glob("????????.json")):
        for date, venue, race_no, race in base.parse_races(path):
            race_map[base.key(date, venue, race_no)] = race

    existing = read_rows(SHADOW)
    existing_keys = {base.key(r["date"], r["stadium_number"], r["race_number"])
                     for r in existing}
    if len(existing_keys) != len(existing):
        raise SystemExit("Duplicate motor-rising shadow race keys.")

    new_rows = []
    for prediction in predictions:
        k = base.key(prediction.get("date"), prediction.get("stadium_number"),
                     prediction.get("race_number"))
        if k in existing_keys:
            continue
        date, venue, race_no = k
        deadline = parse_deadline(prediction.get("closed_at"))
        if deadline is None or deadline <= now:
            continue
        race = race_map.get(k)
        if not race:
            continue
        main = base.split(prediction.get("main_candidates"))
        backup = base.split(prediction.get("backup_candidates"))
        tickets = main + backup
        if len(main) != 3 or len(backup) != 3 or len(set(tickets)) != 6:
            continue
        base_scores = base.current_base_scores(prediction)
        if not any(base_scores.values()) or base.make_six_tickets(base_scores) != (main, backup):
            continue

        racers = race.get("racers") or {}
        racer_by_lane, motor_by_lane = {}, {}
        for lane in map(str, range(1, 7)):
            boat = racers.get(lane) or {}
            racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
            motor_no = str(boat.get("motor_number", "")).strip()
            if not racer_id or not motor_no:
                racer_by_lane = {}
                break
            racer_by_lane[lane] = racer_model.recent_metrics(by_racer.get(racer_id, []), date)
            motor_by_lane[lane] = motor_metrics(by_motor.get((venue, motor_no), []), date)
        if len(racer_by_lane) != 6 or len(motor_by_lane) != 6:
            continue

        racer_points = racer_model.trend_points(racer_by_lane)
        motor_points = rank_points(motor_by_lane)
        # Replace static motor 2nd-place rate rather than double-counting it.
        replacement_base_scores = base_scores_without_static_motor(prediction)
        adjusted = {}
        racer_only_scores = {}
        rising_lanes = [lane for lane, mm in motor_by_lane.items()
                        if mm and mm["recent5_n"] >= 3 and (mm["finish_improvement"] or 0) >= 0.4]
        rising_count = len(rising_lanes)
        adaptive_motor_weight_value = adaptive_motor_weight(rising_count)
        for lane in map(str, range(1, 7)):
            rm = racer_by_lane[lane]
            mm = motor_by_lane[lane]
            # Reliability is capped to the 20-start feature window. A long
            # career must not overpower uncertainty in the recent-form sample.
            racer_recent_n = rm["recent20_n"] if rm else 0
            motor_recent_n = mm["recent20_n"] if mm else 0
            racer_rel = racer_recent_n / (racer_recent_n + SHRINK_K) if racer_recent_n else 0
            motor_rel = motor_recent_n / (motor_recent_n + SHRINK_K) if motor_recent_n else 0
            racer_only_scores[lane] = (
                replacement_base_scores[lane]
                + RACER_WEIGHT * racer_points[lane] * racer_rel
            )
            adjusted[lane] = (
                racer_only_scores[lane]
                + adaptive_motor_weight_value * motor_points[lane] * motor_rel
            )

        racer_only_main, racer_only_backup = base.make_six_tickets(racer_only_scores)
        racer_only = racer_only_main + racer_only_backup
        combined_main, combined_backup = base.make_six_tickets(adjusted)
        combined = combined_main + combined_backup
        if len(racer_only) != 6 or len(set(racer_only)) != 6:
            raise SystemExit(f"Invalid racer-only control ticket set: {k}")
        if len(combined) != 6 or len(set(combined)) != 6:
            raise SystemExit(f"Invalid motor-rising ticket set: {k}")

        eligible_racers = [m for m in racer_by_lane.values() if m and m["recent5_n"] >= 3]
        eligible_motors = [m for m in motor_by_lane.values() if m and m["recent5_n"] >= 3]
        rising_names = [
            str((racers.get(lane) or {}).get("name", lane))
            for lane in rising_lanes
        ]
        new_rows.append({
            "date": date, "stadium_number": venue, "race_number": race_no,
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "racer_weight": RACER_WEIGHT, "motor_weight": adaptive_motor_weight_value,
            "shrink_k": int(SHRINK_K),
            "baseline_main": ";".join(main), "baseline_backup": ";".join(backup),
            "racer_only_main": ";".join(racer_only_main),
            "racer_only_backup": ";".join(racer_only_backup),
            "combined_main": ";".join(combined_main),
            "combined_backup": ";".join(combined_backup),
            "eligible_racers": len(eligible_racers),
            "eligible_motors": len(eligible_motors),
            "rising_motors": len(rising_lanes),
            "rising_candidates": ";".join(rising_names),
            "rising_motor_candidate_count": len(rising_lanes),
            "average_motor_starts": round(statistics.mean([m["starts"] for m in eligible_motors]), 2) if eligible_motors else 0,
            "average_motor_recent5_finish": round(statistics.mean([m["recent5_finish"] for m in eligible_motors]), 3) if eligible_motors else "",
            "average_motor_recent10_finish": round(statistics.mean([m["recent10_finish"] for m in eligible_motors]), 3) if eligible_motors else "",
            "average_motor_recent5_top2": round(statistics.mean([m["recent5_top2"] for m in eligible_motors]), 3) if eligible_motors else "",
        })

    if new_rows:
        existing.extend(new_rows)
        existing.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
        write_rows(SHADOW, FIELDS, existing)

    result_map = {base.key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
                  for r in results}
    evaluated = []
    for row in existing:
        result = result_map.get(base.key(row["date"], row["stadium_number"], row["race_number"]))
        if not result:
            continue
        winning = result.get("winning_combination", "")
        payout = base.num(result.get("payout_yen"))
        if not winning or payout is None:
            continue
        baseline = base.split(row["baseline_main"]) + base.split(row["baseline_backup"])
        combined = base.split(row["combined_main"]) + base.split(row["combined_backup"])
        racer_only = base.split(row.get("racer_only_main")) + base.split(row.get("racer_only_backup"))
        if len(baseline) != 6 or len(set(baseline)) != 6 or len(combined) != 6 or len(set(combined)) != 6:
            raise SystemExit("Invalid frozen six-ticket set in evaluation.")
        evaluated.append({
            **row, "winning_combination": winning, "payout_yen": int(payout),
            "baseline_hit": int(winning in set(baseline)),
            "combined_hit": int(winning in set(combined)),
            "racer_only_hit": (int(winning in set(racer_only))
                               if len(racer_only) == 6 and len(set(racer_only)) == 6 else ""),
        })

    evaluated.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    eval_fields = [*FIELDS, "winning_combination", "payout_yen", "baseline_hit", "combined_hit", "racer_only_hit"]
    write_rows(EVAL_CSV, eval_fields, evaluated)
    baseline_summary = summarize(evaluated, "baseline_hit")
    combined_summary = summarize(evaluated, "combined_hit")
    control_rows = [r for r in evaluated if r.get("racer_only_hit") in (0, 1, "0", "1")]
    racer_only_control_summary = summarize(control_rows, "racer_only_hit")
    combined_control_summary = summarize(control_rows, "combined_hit")
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "shadow_predictions_append_only": True,
        "created_strictly_before_deadline": True,
        "history_uses_prior_calendar_dates_only": True,
        "motor_identity_scoped_by_venue": True,
        "static_motor_metric_replaced_not_double_counted": True,
        "motor_weight_is_gated_by_rising_candidate_count": True,
        "adaptive_motor_weight_rule": {"zero_candidates": 0.0, "one_candidate": MOTOR_WEIGHT * 0.5, "two_or_more_candidates": MOTOR_WEIGHT},
        "same_settled_race_sample": True,
        "racer_only_control_is_separate": True,
        "racer_weight": RACER_WEIGHT, "motor_weight": MOTOR_WEIGHT,
        "shrink_k": int(SHRINK_K),
        "shadow_predictions_total": len(existing),
        "new_shadow_predictions_this_run": len(new_rows),
        "settled_paired_races": len(evaluated),
        "baseline": baseline_summary,
        "racer_plus_motor_shadow": combined_summary,
        "racer_only_control": racer_only_control_summary,
        "racer_plus_motor_on_control_sample": combined_control_summary,
        "motor_increment_control_races": len(control_rows),
        "by_rising_motor_candidate_count": summarize_candidate_buckets(evaluated),
        "motor_increment_roi_delta_percentage_points": (
            round(combined_control_summary["roi_percent"] - racer_only_control_summary["roi_percent"], 2)
            if control_rows else None
        ),
        "roi_delta_percentage_points": round(combined_summary["roi_percent"] - baseline_summary["roi_percent"], 2) if evaluated else None,
        "last_run_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "caveat": "Adaptive motor weight is zero with no rising candidates, half with one, and full with two or more. Six tickets x 100 yen simulated. Static motor_top_2_percent is removed before adding rolling motor trend; all motor history is prior-date only and venue-scoped. Minimum three prior starts are required."
    }
    EVAL_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "new_shadow_predictions": len(new_rows),
        "total_shadow_predictions": len(existing),
        "settled_paired_races": len(evaluated),
        "baseline_roi": baseline_summary["roi_percent"],
        "combined_roi": combined_summary["roi_percent"],
        "roi_delta": summary["roi_delta_percentage_points"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
