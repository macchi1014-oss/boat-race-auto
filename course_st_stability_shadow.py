#!/usr/bin/env python3
"""Prospective shadow test combining racer-specific course ST speed and consistency."""
import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import adaptive_profile_shadow as model

JST = ZoneInfo("Asia/Tokyo")
DATA = Path("data")
SHADOW = DATA / "course_st_stability_live_shadow.csv"
EVAL_CSV = DATA / "course_st_stability_live_shadow_evaluation.csv"
EVAL_JSON = DATA / "course_st_stability_live_shadow_evaluation.json"
FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "baseline_main", "baseline_backup",
    "course_speed_main", "course_speed_backup",
    "course_speed_stability_main", "course_speed_stability_backup",
    "course_st_counts", "course_st_active_boats", "stability_variance_prior_df",
]


def read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def deadline(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value))
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except ValueError:
        return None


def rank_points(values):
    observed = sum(value is not None for value in values.values())
    if observed < 3:
        return {}
    return model.average_rank_points(values, higher=False)


def shrunk_standard_deviation(values, prior_values, prior_df=5):
    """Empirical-Bayes variance shrinkage toward the prior same-course pool."""
    if len(values) < 3:
        return None
    sample_mean = sum(values) / len(values)
    sample_variance = sum((x - sample_mean) ** 2 for x in values) / (len(values) - 1)
    if len(prior_values) < 2:
        return math.sqrt(sample_variance)
    prior_mean = sum(prior_values) / len(prior_values)
    prior_variance = sum((x - prior_mean) ** 2 for x in prior_values) / (len(prior_values) - 1)
    posterior_variance = (
        prior_df * prior_variance + (len(values) - 1) * sample_variance
    ) / (prior_df + len(values) - 1)
    return math.sqrt(max(0.0, posterior_variance))


def valid_st(row):
    value = model.num(row.get("result_start_timing"))
    return value if value is not None and 0 < value <= 1 else None


def summarize(rows, prefix):
    n = len(rows)
    hits = sum(int(r[prefix + "_hit"]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[prefix + "_hit"]))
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

    existing = read_csv(SHADOW)
    existing_keys = {
        model.key(r["date"], r["stadium_number"], r["race_number"]) for r in existing
    }
    if len(existing_keys) != len(existing):
        raise SystemExit("Duplicate course-ST-stability shadow race keys.")

    new_rows = []
    for prediction in predictions:
        race_key = model.key(prediction.get("date"), prediction.get("stadium_number"),
                             prediction.get("race_number"))
        if race_key in existing_keys:
            continue
        date, _, _ = race_key
        dt = deadline(prediction.get("closed_at"))
        if dt is None or dt <= now:
            continue
        race = race_map.get(race_key)
        if not race:
            continue

        baseline_main = model.split(prediction.get("main_candidates"))
        baseline_backup = model.split(prediction.get("backup_candidates"))
        baseline_tickets = baseline_main + baseline_backup
        if (len(baseline_main) != 3 or len(baseline_backup) != 3
                or len(set(baseline_tickets)) != 6):
            continue
        base_scores = model.current_base_scores(prediction)
        if not any(base_scores.values()):
            continue
        if model.make_six_tickets(base_scores) != (baseline_main, baseline_backup):
            continue

        racers = race.get("racers") or {}
        preview_racers = (race.get("preview") or {}).get("racers") or {}
        course_means, course_sds, counts = {}, {}, {}
        seen = set()
        for lane in map(str, range(1, 7)):
            boat = racers.get(lane) or {}
            preview = preview_racers.get(lane) or {}
            racer = str(boat.get("number", boat.get("racer_number", ""))).strip()
            if not racer or racer in seen:
                course_means = {}
                break
            seen.add(racer)
            course = str(preview.get("course_number", "")).strip()
            if course not in {"1", "2", "3", "4", "5", "6"}:
                course = lane
            prior = [r for r in history_by_racer.get(racer, [])
                     if str(r.get("date", "")) < date]
            sts = [valid_st(r) for r in prior
                   if str(r.get("course_number", "")).strip() == course]
            sts = [x for x in sts if x is not None]
            pooled = [valid_st(r) for r in history
                      if str(r.get("date", "")) < date
                      and str(r.get("course_number", "")).strip() == course]
            pooled = [x for x in pooled if x is not None]
            counts[lane] = len(sts)
            if len(sts) >= 3:
                course_means[lane] = sum(sts) / len(sts)
                course_sds[lane] = shrunk_standard_deviation(sts, pooled, prior_df=5)
            else:
                course_means[lane] = None
                course_sds[lane] = None
        if len(course_means) != 6:
            continue

        speed_points = rank_points(course_means)
        stability_points = rank_points(course_sds)
        # Require at least three observed boats for each component. The blended
        # candidate weights speed 70% and consistency 30%; missing boats receive
        # no extra points rather than an optimistic imputation.
        speed_scores = {
            lane: base_scores[lane] + speed_points.get(lane, 0.0)
            for lane in base_scores
        }
        blended_scores = {
            lane: base_scores[lane]
            + 0.70 * speed_points.get(lane, 0.0)
            + 0.30 * stability_points.get(lane, 0.0)
            for lane in base_scores
        }
        speed_main, speed_backup = model.make_six_tickets(speed_scores)
        blend_main, blend_backup = model.make_six_tickets(blended_scores)
        for main_tickets, backup_tickets in ((speed_main, speed_backup),
                                             (blend_main, blend_backup)):
            if len(main_tickets) != 3 or len(backup_tickets) != 3:
                raise SystemExit(f"Invalid course-ST-stability tickets: {race_key}")
            if len(set(main_tickets + backup_tickets)) != 6:
                raise SystemExit(f"Duplicate course-ST-stability tickets: {race_key}")

        new_rows.append({
            "date": date, "stadium_number": race_key[1], "race_number": race_key[2],
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "baseline_main": ";".join(baseline_main),
            "baseline_backup": ";".join(baseline_backup),
            "course_speed_main": ";".join(speed_main),
            "course_speed_backup": ";".join(speed_backup),
            "course_speed_stability_main": ";".join(blend_main),
            "course_speed_stability_backup": ";".join(blend_backup),
            "course_st_counts": ";".join(f"{lane}:{counts[lane]}" for lane in map(str, range(1, 7))),
            "course_st_active_boats": sum(v is not None for v in course_means.values()),
            "stability_variance_prior_df": 5,
        })

    if new_rows:
        existing.extend(new_rows)
        existing.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
        write_csv(SHADOW, FIELDS, existing)

    result_map = {
        model.key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
        for r in results
    }
    evaluated = []
    for row in existing:
        race_key = model.key(row["date"], row["stadium_number"], row["race_number"])
        result = result_map.get(race_key)
        if not result:
            continue
        winning = result.get("winning_combination", "")
        payout = model.num(result.get("payout_yen"))
        if not winning or payout is None:
            continue
        item = {**row, "winning_combination": winning, "payout_yen": int(payout)}
        for prefix in ("baseline", "course_speed", "course_speed_stability"):
            tickets = model.split(row[prefix + "_main"]) + model.split(row[prefix + "_backup"])
            if len(tickets) != 6 or len(set(tickets)) != 6:
                raise SystemExit(f"Invalid frozen {prefix} tickets: {race_key}")
            item[prefix + "_hit"] = int(winning in set(tickets))
        evaluated.append(item)

    evaluated.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    eval_fields = [*FIELDS, "winning_combination", "payout_yen",
                   "baseline_hit", "course_speed_hit", "course_speed_stability_hit"]
    write_csv(EVAL_CSV, eval_fields, evaluated)
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "shadow_predictions_append_only": True,
        "created_strictly_before_deadline": True,
        "history_uses_prior_calendar_dates_only": True,
        "same_settled_race_sample": True,
        "speed_weight": 0.70,
        "stability_weight": 0.30,
        "minimum_course_starts": 3,
        "variance_shrinkage_prior_degrees_of_freedom": 5,
        "new_shadow_predictions_this_run": len(new_rows),
        "shadow_predictions_total": len(existing),
        "settled_paired_races": len(evaluated),
        "baseline": summarize(evaluated, "baseline"),
        "course_speed_only": summarize(evaluated, "course_speed"),
        "course_speed_plus_stability": summarize(evaluated, "course_speed_stability"),
        "last_run_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "caveat": "Research-only six-ticket simulations; no live prediction or settlement logic is changed.",
    }
    EVAL_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "new_shadow_predictions": len(new_rows),
        "total_shadow_predictions": len(existing),
        "settled_paired_races": len(evaluated),
        "baseline": summary["baseline"],
        "course_speed_plus_stability": summary["course_speed_plus_stability"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
