#!/usr/bin/env python3
"""Prospective append-only shadow: combine shrunk course ST with recent racer form.

Research only. Uses history strictly before the target calendar date, freezes
six-ticket sets before the deadline, and never changes production predictions.
"""
import csv
import json
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import adaptive_profile_shadow as model
import course_st_live_shadow as course_model
import racer_trend_live_shadow as trend_model

JST = ZoneInfo("Asia/Tokyo")
DATA = Path("data")
LEDGER = DATA / "course_st_trend_combo_forward_v2.csv"
EVAL_CSV = DATA / "course_st_trend_combo_forward_v2_scored.csv"
REPORT = DATA / "course_st_trend_combo_forward_v2.json"
TREND_WEIGHT = 0.35
TREND_SHRINK_K = 5.0
COURSE_ST_PRIOR_K = 5.0

FIELDS = [
    "model_version", "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "trend_weight", "trend_shrink_k", "course_st_prior_k",
    "baseline_main", "baseline_backup",
    "course_st_main", "course_st_backup",
    "trend_main", "trend_backup",
    "combined_main", "combined_backup",
    "course_st_points_by_lane", "trend_points_by_lane",
    "trend_reliability_by_lane",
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


def metrics(rows, field):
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


def main():
    now = datetime.now(JST)
    history = model.read_csv(model.HISTORY)
    predictions = model.read_csv(model.PREDICTIONS)
    results = model.read_csv(model.RESULTS)
    if not predictions:
        raise SystemExit("predictions.csv is missing or empty.")

    history_by_racer = defaultdict(list)
    for row in history:
        racer = str(row.get("racer_number", "")).strip()
        if racer and row.get("date"):
            history_by_racer[racer].append(row)

    race_map = {}
    for path in sorted(DATA.glob("????????.json")):
        for date, venue, race_no, race in model.parse_races(path):
            race_map[model.key(date, venue, race_no)] = race

    existing = read_rows(LEDGER)
    existing_keys = {
        model.key(r["date"], r["stadium_number"], r["race_number"])
        for r in existing
    }
    if len(existing_keys) != len(existing):
        raise SystemExit("Duplicate combined-shadow race keys.")

    new_rows = []
    for prediction in predictions:
        race_key = model.key(prediction.get("date"), prediction.get("stadium_number"),
                             prediction.get("race_number"))
        if race_key in existing_keys:
            continue
        date, venue, race_no = race_key
        deadline = parse_deadline(prediction.get("closed_at"))
        if deadline is None or deadline <= now:
            continue
        race = race_map.get(race_key)
        if not race:
            continue

        base_main = model.split(prediction.get("main_candidates"))
        base_backup = model.split(prediction.get("backup_candidates"))
        base_tickets = base_main + base_backup
        if len(base_main) != 3 or len(base_backup) != 3 or len(set(base_tickets)) != 6:
            continue
        base_scores = model.current_base_scores(prediction)
        if not any(base_scores.values()) or model.make_six_tickets(base_scores) != (base_main, base_backup):
            continue

        racers = race.get("racers") or {}
        preview_racers = (race.get("preview") or {}).get("racers") or {}
        course_st_values = {}
        trend_metrics = {}
        seen = set()
        valid = True
        for lane in map(str, range(1, 7)):
            boat = racers.get(lane) or {}
            preview = preview_racers.get(lane) or {}
            racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
            if not racer_id or racer_id in seen:
                valid = False
                break
            seen.add(racer_id)
            target_course = str(preview.get("course_number", "")).strip()
            if target_course not in {"1", "2", "3", "4", "5", "6"}:
                target_course = lane

            prior = [r for r in history_by_racer.get(racer_id, [])
                     if r.get("date", "") < date]
            all_st, target_st = [], []
            for hist in prior:
                st = model.num(hist.get("result_start_timing"))
                if st is None or not 0 < st <= 1:
                    continue
                all_st.append(st)
                if str(hist.get("course_number", "")).strip() == target_course:
                    target_st.append(st)
            overall_st = statistics.mean(all_st) if all_st else None
            course_st_values[lane] = course_model.shrink_course_st(
                target_st, overall_st, COURSE_ST_PRIOR_K
            )
            trend_metrics[lane] = trend_model.recent_metrics(prior, date)

        if not valid or set(trend_metrics) != set(map(str, range(1, 7))):
            continue

        course_points = course_model.rank_points(course_st_values)
        trend_points = trend_model.trend_points(trend_metrics)
        reliability = {}
        adjusted_trend = {}
        adjusted_combo = {}
        adjusted_course = {}
        for lane in map(str, range(1, 7)):
            metric = trend_metrics[lane]
            recent_n = metric["recent20_n"] if metric else 0
            # Do not turn the neutral fallback rank into a sample-size bonus:
            # only boats meeting the trend model's >=3 of latest 5 rule get weight.
            eligible = bool(metric and metric["recent5_n"] >= 3)
            reliability[lane] = (
                recent_n / (recent_n + TREND_SHRINK_K)
                if eligible and recent_n else 0.0
            )
            trend_bonus = TREND_WEIGHT * trend_points[lane] * reliability[lane]
            adjusted_course[lane] = base_scores[lane] + course_points.get(lane, 0.0)
            adjusted_trend[lane] = base_scores[lane] + trend_bonus
            adjusted_combo[lane] = adjusted_course[lane] + trend_bonus

        course_main, course_backup = model.make_six_tickets(adjusted_course)
        trend_main, trend_backup = model.make_six_tickets(adjusted_trend)
        combo_main, combo_backup = model.make_six_tickets(adjusted_combo)
        variants = (course_main + course_backup, trend_main + trend_backup, combo_main + combo_backup)
        if any(len(x) != 6 or len(set(x)) != 6 for x in variants):
            raise SystemExit(f"Invalid combined-shadow ticket set: {race_key}")

        new_rows.append({
            "model_version": "v2_eligibility_gated",\n            "date": date, "stadium_number": venue, "race_number": race_no,
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "trend_weight": TREND_WEIGHT, "trend_shrink_k": int(TREND_SHRINK_K),
            "course_st_prior_k": int(COURSE_ST_PRIOR_K),
            "baseline_main": ";".join(base_main), "baseline_backup": ";".join(base_backup),
            "course_st_main": ";".join(course_main), "course_st_backup": ";".join(course_backup),
            "trend_main": ";".join(trend_main), "trend_backup": ";".join(trend_backup),
            "combined_main": ";".join(combo_main), "combined_backup": ";".join(combo_backup),
            "course_st_points_by_lane": ";".join(f"{k}:{course_points.get(k, 0):.8f}" for k in map(str, range(1, 7))),
            "trend_points_by_lane": ";".join(f"{k}:{trend_points[k]:.8f}" for k in map(str, range(1, 7))),
            "trend_reliability_by_lane": ";".join(f"{k}:{reliability[k]:.8f}" for k in map(str, range(1, 7))),
        })
        existing_keys.add(race_key)

    if new_rows:
        existing.extend(new_rows)
        existing.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
        write_rows(LEDGER, FIELDS, existing)

    result_map = {
        model.key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
        for r in results
    }
    evaluated = []
    for row in existing:
        k = model.key(row["date"], row["stadium_number"], row["race_number"])
        result = result_map.get(k)
        if not result:
            continue
        winning = result.get("winning_combination", "")
        payout = model.num(result.get("payout_yen"))
        if not winning or payout is None:
            continue
        evaluated_row = {
            **row, "winning_combination": winning, "payout_yen": int(payout)
        }
        for prefix in ("baseline", "course_st", "trend", "combined"):
            tickets = model.split(row[prefix + "_main"]) + model.split(row[prefix + "_backup"])
            if len(tickets) != 6 or len(set(tickets)) != 6:
                raise SystemExit(f"Invalid frozen {prefix} ticket set: {k}")
            evaluated_row[prefix + "_hit"] = int(winning in set(tickets))
        evaluated.append(evaluated_row)

    evaluated.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    eval_fields = [*FIELDS, "winning_combination", "payout_yen",
                   "baseline_hit", "course_st_hit", "trend_hit", "combined_hit"]
    write_rows(EVAL_CSV, eval_fields, evaluated)
    report = {
        "research_only": True,
        "production_model_changed": False,
        "append_only_prospective_predictions": True,
        "created_before_deadline_only": True,
        "history_uses_prior_calendar_dates_only": True,
        "same_settled_race_sample": True,
        "trend_weight": TREND_WEIGHT,
        "trend_shrink_k": int(TREND_SHRINK_K),
        "course_st_prior_k": int(COURSE_ST_PRIOR_K),
        "shadow_predictions_total": len(existing),
        "new_shadow_predictions_this_run": len(new_rows),
        "settled_paired_races": len(evaluated),
        "baseline": metrics(evaluated, "baseline_hit"),
        "shrunk_course_st": metrics(evaluated, "course_st_hit"),
        "recent_form": metrics(evaluated, "trend_hit"),
        "combined": metrics(evaluated, "combined_hit"),
        "last_run_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "caveat": "Six tickets x 100 yen simulated. Candidate is shadow-only; ROI below 100% is not profitable.",
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "new_shadow_predictions": len(new_rows),
        "total_shadow_predictions": len(existing),
        "settled_paired_races": len(evaluated),
        "baseline_hit_rate": report["baseline"]["hit_rate_percent"],
        "combined_hit_rate": report["combined"]["hit_rate_percent"],
        "baseline_roi": report["baseline"]["roi_percent"],
        "combined_roi": report["combined"]["roi_percent"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
