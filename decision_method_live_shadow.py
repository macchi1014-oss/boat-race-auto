#!/usr/bin/env python3
"""Prospective, research-only racer/course winning-method profile shadow.

Predictions are frozen before each race deadline. Every feature uses winning
records from strictly earlier calendar dates. This forecasts the method mix
conditional on a racer winning; it does not treat method frequency as win
probability and does not change production tickets.
"""
import csv
import json
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import adaptive_profile_shadow as model

JST = ZoneInfo("Asia/Tokyo")
DATA = Path("data")
HISTORY = DATA / "racer_history.csv"
PREDICTIONS = DATA / "predictions.csv"
SHADOW = DATA / "decision_method_live_shadow.csv"
EVAL_CSV = DATA / "decision_method_live_shadow_evaluation.csv"
EVAL_JSON = DATA / "decision_method_live_shadow_evaluation.json"
METHODS = ("1", "2", "3", "4", "5", "6")
METHOD_NAMES = {
    "1": "逃げ", "2": "差し", "3": "まくり",
    "4": "まくり差し", "5": "抜き", "6": "恵まれ",
}
PRIOR_K = 8.0
FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "baseline_main", "baseline_backup", "baseline_axis",
    "boat_method_profiles_json", "prior_course_wins",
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


def deadline(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def valid_method(value):
    number = model.num(value)
    if number is None or not number.is_integer():
        return None
    code = str(int(number))
    return code if code in METHODS else None


def valid_course(value):
    number = model.num(value)
    if number is None or not number.is_integer():
        return None
    code = str(int(number))
    return code if code in METHODS else None


def prior_method_counts(history, target_date):
    """Count only valid winning methods, using actual historical courses."""
    by_course = defaultdict(Counter)
    overall = Counter()
    for row in history:
        if str(row.get("date", "")) >= target_date:
            continue
        place = model.num(row.get("place_number"))
        method = valid_method(row.get("technique_number"))
        course = valid_course(row.get("course_number"))
        if place != 1 or method is None:
            continue
        overall[method] += 1
        if course is not None:
            by_course[course][method] += 1
    return by_course, overall


def expected_profile_course(entry_lane):
    """Use the registered entry lane; preview course is practice data, not race entry."""
    return valid_course(entry_lane)


def normalize(counts, prior, k=PRIOR_K):
    n = sum(counts.values())
    denom = n + k
    if denom <= 0:
        return {m: 1.0 / len(METHODS) for m in METHODS}
    return {m: (counts.get(m, 0) + k * prior[m]) / denom for m in METHODS}


def racer_method_counts(rows, target_date):
    """Count a racer's own prior winning methods across all courses."""
    counts = Counter()
    for row in rows:
        if str(row.get("date", "")) >= target_date:
            continue
        if model.num(row.get("place_number")) != 1:
            continue
        method = valid_method(row.get("technique_number"))
        if method is not None:
            counts[method] += 1
    return counts


def hierarchical_method_probabilities(racer_counts, course_counts,
                                      all_prior, course_prior, k=PRIOR_K):
    """Blend racer-wide style into the course-specific racer estimate."""
    racer_prior = normalize(racer_counts, all_prior, k)
    return normalize(course_counts, racer_prior, k)


def method_metrics(rows, prefix):
    n = len(rows)
    if not n:
        return {"races": 0, "top1_accuracy_percent": None, "mean_log_loss": None,
                "multiclass_brier": None}
    hits, losses, briers = 0, [], []
    for row in rows:
        actual = row["actual_technique_number"]
        probs = json.loads(row[prefix + "_probabilities_json"])
        predicted = max(METHODS, key=lambda m: (probs.get(m, 0.0), -int(m)))
        hits += int(predicted == actual)
        losses.append(-math.log(max(1e-12, probs.get(actual, 0.0))))
        briers.append(sum((probs.get(m, 0.0) - (1.0 if m == actual else 0.0)) ** 2
                          for m in METHODS))
    return {
        "races": n,
        "top1_accuracy_percent": round(100 * hits / n, 2),
        "mean_log_loss": round(sum(losses) / n, 5),
        "multiclass_brier": round(sum(briers) / n, 5),
    }


def main():
    now = datetime.now(JST)
    history = model.read_csv(HISTORY)
    predictions = model.read_csv(PREDICTIONS)
    if not history or not predictions:
        raise SystemExit("Required racer history or predictions CSV is missing/empty.")

    history_by_racer = defaultdict(list)
    history_by_race = defaultdict(list)
    for row in history:
        racer = str(row.get("racer_number", "")).strip()
        date = str(row.get("date", "")).strip()
        if not date:
            continue
        if racer:
            history_by_racer[racer].append(row)
        history_by_race[model.key(date, row.get("stadium_number"),
                                  row.get("race_number"))].append(row)

    race_map = {}
    for path in sorted(DATA.glob("????????.json")):
        for date, venue, race_no, race in model.parse_races(path):
            race_map[model.key(date, venue, race_no)] = race

    existing = read_rows(SHADOW)
    existing_keys = {model.key(r["date"], r["stadium_number"], r["race_number"])
                     for r in existing}
    if len(existing_keys) != len(existing):
        raise SystemExit("Duplicate decision-method shadow race keys.")

    new_rows = []
    for prediction in predictions:
        k = model.key(prediction.get("date"), prediction.get("stadium_number"),
                      prediction.get("race_number"))
        if k in existing_keys:
            continue
        date, venue, race_no = k
        close = deadline(prediction.get("closed_at"))
        if close is None or close <= now:
            continue
        race = race_map.get(k)
        if not race:
            continue
        main = model.split(prediction.get("main_candidates"))
        backup = model.split(prediction.get("backup_candidates"))
        tickets = main + backup
        if len(main) != 3 or len(backup) != 3 or len(set(tickets)) != 6:
            continue

        # Only the actual winning boat row (place_number == 1) contributes a historical method.
        prior_wins_by_course, prior_wins_all = prior_method_counts(history, date)

        all_n = sum(prior_wins_all.values())
        all_prior = {m: (prior_wins_all[m] + 1.0) / (all_n + len(METHODS))
                     for m in METHODS}
        course_priors = {}
        for course in METHODS:
            counts = prior_wins_by_course[course]
            n = sum(counts.values())
            course_priors[course] = (
                {m: (counts[m] + 1.0) / (n + len(METHODS)) for m in METHODS}
                if n else dict(all_prior)
            )

        racers = race.get("racers") or {}
        preview_racers = (race.get("preview") or {}).get("racers") or {}
        profiles = {}
        for lane in METHODS:
            boat = racers.get(lane) or {}
            preview = preview_racers.get(lane) or {}
            racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
            if not racer_id:
                profiles = {}
                break
            expected_course = expected_profile_course(lane)
            preview_course_observation = valid_course(preview.get("course_number"))
            if expected_course is None:
                profiles = {}
                break
            racer_history = history_by_racer.get(racer_id, [])
            counts = Counter()
            for row in racer_history:
                if str(row.get("date", "")) >= date:
                    continue
                place = model.num(row.get("place_number"))
                method = valid_method(row.get("technique_number"))
                course = valid_course(row.get("course_number"))
                if place == 1 and method is not None and course == expected_course:
                    counts[method] += 1
            racer_all_course_counts = racer_method_counts(racer_history, date)
            prior = course_priors[expected_course]
            probabilities = normalize(counts, prior)
            racer_general_probabilities = normalize(racer_all_course_counts, all_prior)
            hierarchical_probabilities = hierarchical_method_probabilities(
                racer_all_course_counts, counts, all_prior, prior
            )
            profiles[lane] = {
                "racer_number": racer_id,
                "expected_course": expected_course,
                "course_basis": "entry_lane",
                "preview_course_observation": preview_course_observation or "",
                "course_win_samples": sum(counts.values()),
                "probabilities": {m: round(probabilities[m], 8) for m in METHODS},
                "racer_general_probabilities": {
                    m: round(racer_general_probabilities[m], 8) for m in METHODS
                },
                "hierarchical_probabilities": {
                    m: round(hierarchical_probabilities[m], 8) for m in METHODS
                },
                "racer_all_course_win_samples": sum(racer_all_course_counts.values()),
                "course_prior_probabilities": {m: round(prior[m], 8) for m in METHODS},
                "most_likely_method": max(METHODS, key=lambda m: (probabilities[m], -int(m))),
            }
        if set(profiles) != set(METHODS):
            continue

        prior_course_wins = {
            course: sum(prior_wins_by_course[course].values()) for course in METHODS
        }
        new_rows.append({
            "date": date, "stadium_number": venue, "race_number": race_no,
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "baseline_main": ";".join(main), "baseline_backup": ";".join(backup),
            "baseline_axis": main[0].split("-")[0],
            "boat_method_profiles_json": json.dumps(profiles, ensure_ascii=False, sort_keys=True),
            "prior_course_wins": json.dumps(prior_course_wins, sort_keys=True),
        })
        existing_keys.add(k)

    if new_rows:
        existing.extend(new_rows)
        existing.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    # Always materialize the schema, including runs with no open predictions.
    if new_rows or not SHADOW.exists():
        write_rows(SHADOW, FIELDS, existing)

    evaluated = []
    for row in existing:
        k = model.key(row["date"], row["stadium_number"], row["race_number"])
        race_history = history_by_race.get(k, [])
        winner_rows = [r for r in race_history
                       if model.num(r.get("place_number")) == 1]
        if len(winner_rows) != 1:
            continue
        winner = winner_rows[0]
        actual_method = valid_method(winner.get("technique_number"))
        actual_course = valid_course(winner.get("course_number"))
        profiles = json.loads(row["boat_method_profiles_json"])
        winning_lane = row.get("baseline_axis", "")
        # Determine the actual winning entry lane from the stored winning combination.
        result_rows = [r for r in race_history if r.get("winning_combination")]
        winning_combo = result_rows[0].get("winning_combination", "") if result_rows else ""
        if not winning_combo:
            # Racer history is the canonical result source; entry_number maps to lane.
            winning_lane = str(winner.get("entry_number", "")).strip()
        else:
            winning_lane = winning_combo.split("-")[0].strip()
        if actual_method is None or winning_lane not in profiles:
            continue
        winner_profile = profiles[winning_lane]
        method_probs = winner_profile["probabilities"]
        course_prior_probs = winner_profile["course_prior_probabilities"]
        # Older append-only forecasts predate the hierarchical fields. Keep
        # their original racer-course/course-prior evaluation, but never invent
        # racer-general or hierarchical probabilities for frozen legacy rows.
        racer_general_probs = winner_profile.get("racer_general_probabilities")
        hierarchical_probs = winner_profile.get("hierarchical_probabilities")
        evaluated.append({
            **row,
            "actual_winner_lane": winning_lane,
            "actual_winner_racer_number": winner.get("racer_number", ""),
            "actual_course_number": actual_course or "",
            "forecast_course_number": winner_profile["expected_course"],
            "actual_technique_number": actual_method,
            "actual_technique_name": METHOD_NAMES[actual_method],
            "winner_profile_samples": winner_profile["course_win_samples"],
            "profile_probabilities_json": json.dumps(method_probs, sort_keys=True),
            "racer_general_probabilities_json": (
                json.dumps(racer_general_probs, sort_keys=True)
                if racer_general_probs is not None else ""
            ),
            "hierarchical_probabilities_json": (
                json.dumps(hierarchical_probs, sort_keys=True)
                if hierarchical_probs is not None else ""
            ),
            "course_prior_probabilities_json": json.dumps(course_prior_probs, sort_keys=True),
        })

    eval_fields = [*FIELDS, "actual_winner_lane", "actual_winner_racer_number",
                   "actual_course_number", "forecast_course_number", "actual_technique_number",
                   "actual_technique_name", "winner_profile_samples",
                   "profile_probabilities_json", "racer_general_probabilities_json",
                   "hierarchical_probabilities_json", "course_prior_probabilities_json"]
    write_rows(EVAL_CSV, eval_fields, evaluated)

    # Normalize evaluation column names for shared scoring.
    score_rows = []
    for row in evaluated:
        score_rows.append({
            **row,
            "profile_probabilities_json": row["profile_probabilities_json"],
            "course_prior_probabilities_json": row["course_prior_probabilities_json"],
        })
    profile_scores = []
    prior_scores = []
    racer_general_scores = []
    hierarchical_scores = []
    for row in score_rows:
        profile_scores.append({
            "actual_technique_number": row["actual_technique_number"],
            "probabilities_json": row["profile_probabilities_json"],
        })
        prior_scores.append({
            "actual_technique_number": row["actual_technique_number"],
            "probabilities_json": row["course_prior_probabilities_json"],
        })
        if row.get("racer_general_probabilities_json"):
            racer_general_scores.append({
                "actual_technique_number": row["actual_technique_number"],
                "probabilities_json": row["racer_general_probabilities_json"],
            })
        if row.get("hierarchical_probabilities_json"):
            hierarchical_scores.append({
                "actual_technique_number": row["actual_technique_number"],
                "probabilities_json": row["hierarchical_probabilities_json"],
            })

    def summarize_method(rows):
        n = len(rows)
        if not n:
            return {"races": 0, "top1_accuracy_percent": None,
                    "mean_log_loss": None, "multiclass_brier": None}
        hits, losses, briers = 0, [], []
        for row in rows:
            actual = row["actual_technique_number"]
            probs = json.loads(row["probabilities_json"])
            guess = max(METHODS, key=lambda m: (probs.get(m, 0.0), -int(m)))
            hits += int(guess == actual)
            losses.append(-math.log(max(1e-12, probs.get(actual, 0.0))))
            briers.append(sum((probs.get(m, 0.0) - (1.0 if m == actual else 0.0)) ** 2
                              for m in METHODS))
        return {
            "races": n,
            "top1_accuracy_percent": round(100 * hits / n, 2),
            "mean_log_loss": round(sum(losses) / n, 5),
            "multiclass_brier": round(sum(briers) / n, 5),
        }

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "shadow_predictions_append_only": True,
        "created_strictly_before_deadline": True,
        "history_uses_prior_calendar_dates_only": True,
        "uses_only_winning_boat_rows_for_method_counts": True,
        "uses_actual_historical_course_number": True,
        "method_frequency_is_not_treated_as_win_probability": True,
        "same_frozen_prediction_rows_for_evaluation": True,
        "prior_k": PRIOR_K,
        "method_code_names": METHOD_NAMES,
        "shadow_predictions_total": len(existing),
        "new_shadow_predictions_this_run": len(new_rows),
        "evaluated_winner_method_samples": len(evaluated),
        "racer_course_profile": summarize_method(profile_scores),
        "course_prior_baseline": summarize_method(prior_scores),
        "racer_all_course_profile": summarize_method(racer_general_scores),
        "hierarchical_racer_course_profile": summarize_method(hierarchical_scores),
        "last_run_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "hierarchical_prior_k": PRIOR_K,
        "caveat": "Forecasts winning-method distribution conditional on the selected racer winning; method accuracy is evaluated only for the actual winning boat. Pre-race course context uses the registered entry lane; preview course is stored as a separate practice observation and is not treated as actual race entry. No live ticket changes.",
    }
    EVAL_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "new_shadow_predictions": len(new_rows),
        "total_shadow_predictions": len(existing),
        "evaluated_winner_method_samples": len(evaluated),
        "profile_accuracy": summary["racer_course_profile"]["top1_accuracy_percent"],
        "course_prior_accuracy": summary["course_prior_baseline"]["top1_accuracy_percent"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
