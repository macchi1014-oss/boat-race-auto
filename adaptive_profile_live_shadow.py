#!/usr/bin/env python3
"""Append-only live shadow predictions for the adaptive racer-profile candidate.

The current production picks remain untouched. New shadow picks are created only
before the race deadline and use racer history from earlier calendar dates.
Settled outcomes are joined separately for forward evaluation.
"""
import csv
import json
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import adaptive_profile_shadow as model

JST = ZoneInfo("Asia/Tokyo")
DATA = Path("data")
SHADOW = DATA / "adaptive_profile_live_shadow.csv"
EVAL_CSV = DATA / "adaptive_profile_live_shadow_evaluation.csv"
EVAL_JSON = DATA / "adaptive_profile_live_shadow_evaluation.json"
WEIGHT = 0.25
SHRINK_K = 5.0

FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "weight", "shrink_k", "baseline_main", "baseline_backup",
    "adaptive_main", "adaptive_backup", "prior_history_boats",
    "average_prior_starts",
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
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JST)
        return dt.astimezone(JST)
    except ValueError:
        return None


def metrics(rows, hit_field):
    n = len(rows)
    hits = sum(int(r[hit_field]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[hit_field]))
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

    existing = read_rows(SHADOW)
    existing_by_key = {
        model.key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
        for r in existing
    }
    if len(existing_by_key) != len(existing):
        raise SystemExit("Duplicate keys found in append-only live shadow file.")

    new_rows = []
    for prediction in predictions:
        race_key = model.key(prediction.get("date"), prediction.get("stadium_number"),
                             prediction.get("race_number"))
        if race_key in existing_by_key:
            continue
        date, venue, race_no = race_key
        deadline = parse_deadline(prediction.get("closed_at"))
        if deadline is None or deadline <= now:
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
        records, seen = {}, set()
        for lane in map(str, range(1, 7)):
            boat = racers.get(lane) or {}
            preview = preview_racers.get(lane) or {}
            racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
            if not racer_id or racer_id in seen:
                records = {}
                break
            seen.add(racer_id)
            course = str(preview.get("course_number", "")).strip()
            if course not in {"1", "2", "3", "4", "5", "6"}:
                course = lane
            prior = [r for r in history_by_racer.get(racer_id, [])
                     if r.get("date", "") < date]
            records[lane] = model.profile_for(prior, racer_id, course)
        if set(records) != set(map(str, range(1, 7))):
            continue

        points = model.profile_points(records)
        adjusted = {}
        for lane, record in records.items():
            reliability = record["starts"] / (record["starts"] + SHRINK_K) if record else 0.0
            adjusted[lane] = base_scores[lane] + WEIGHT * points[lane] * reliability
        adaptive_main, adaptive_backup = model.make_six_tickets(adjusted)
        adaptive_tickets = adaptive_main + adaptive_backup
        if len(adaptive_tickets) != 6 or len(set(adaptive_tickets)) != 6:
            raise SystemExit(f"Invalid shadow ticket set: {race_key}")

        new_rows.append({
            "date": date, "stadium_number": venue, "race_number": race_no,
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "weight": WEIGHT, "shrink_k": int(SHRINK_K),
            "baseline_main": ";".join(baseline_main),
            "baseline_backup": ";".join(baseline_backup),
            "adaptive_main": ";".join(adaptive_main),
            "adaptive_backup": ";".join(adaptive_backup),
            "prior_history_boats": sum(x is not None for x in records.values()),
            "average_prior_starts": round(statistics.mean(
                [x["starts"] for x in records.values() if x]), 2)
                if any(records.values()) else 0,
        })

    if new_rows:
        existing.extend(new_rows)
        existing.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
        write_rows(SHADOW, FIELDS, existing)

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
        baseline = model.split(row["baseline_main"]) + model.split(row["baseline_backup"])
        adaptive = model.split(row["adaptive_main"]) + model.split(row["adaptive_backup"])
        if len(baseline) != 6 or len(set(baseline)) != 6:
            raise SystemExit(f"Invalid frozen baseline ticket set: {race_key}")
        if len(adaptive) != 6 or len(set(adaptive)) != 6:
            raise SystemExit(f"Invalid frozen adaptive ticket set: {race_key}")
        evaluated.append({
            **row, "winning_combination": winning, "payout_yen": int(payout),
            "baseline_hit": int(winning in set(baseline)),
            "adaptive_hit": int(winning in set(adaptive)),
        })

    evaluated.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    eval_fields = [*FIELDS, "winning_combination", "payout_yen", "baseline_hit", "adaptive_hit"]
    write_rows(EVAL_CSV, eval_fields, evaluated)
    by_date = {}
    for date in sorted({r["date"] for r in evaluated}):
        subset = [r for r in evaluated if r["date"] == date]
        by_date[date] = {
            "baseline": metrics(subset, "baseline_hit"),
            "adaptive": metrics(subset, "adaptive_hit"),
        }
    def segment_report(field, bucket):
        groups = {}
        for row in evaluated:
            key = bucket(row.get(field, ""))
            groups.setdefault(key, []).append(row)
        report = {}
        for key, subset in sorted(groups.items()):
            base = metrics(subset, "baseline_hit")
            adaptive = metrics(subset, "adaptive_hit")
            report[key] = {
                "baseline": base,
                "adaptive": adaptive,
                "hit_rate_delta_pp": round(adaptive["hit_rate_percent"] - base["hit_rate_percent"], 2),
                "roi_delta_pp": round(adaptive["roi_percent"] - base["roi_percent"], 2),
            }
        return report

    by_history_boats = segment_report(
        "prior_history_boats",
        lambda value: ("0" if int(value or 0) == 0 else
                       "1-2" if int(value or 0) <= 2 else
                       "3-4" if int(value or 0) <= 4 else "5-6")
    )
    by_average_prior_starts = segment_report(
        "average_prior_starts",
        lambda value: ("0" if float(value or 0) == 0 else
                       "0-3" if float(value or 0) < 3 else
                       "3-6" if float(value or 0) < 6 else "6+")
    )
    by_race_number = segment_report(
        "race_number",
        lambda value: str(int(value or 0))
    )
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "shadow_predictions_append_only": True,
        "created_strictly_before_deadline": True,
        "history_uses_prior_calendar_dates_only": True,
        "same_settled_race_sample": True,
        "weight": WEIGHT, "shrink_k": int(SHRINK_K),
        "shadow_predictions_total": len(existing),
        "new_shadow_predictions_this_run": len(new_rows),
        "settled_paired_races": len(evaluated),
        "baseline": metrics(evaluated, "baseline_hit"),
        "adaptive_shadow": metrics(evaluated, "adaptive_hit"),
        "roi_delta_percentage_points": round(
            metrics(evaluated, "adaptive_hit")["roi_percent"] -
            metrics(evaluated, "baseline_hit")["roi_percent"], 2) if evaluated else None,
        "by_date": by_date,
        "by_prior_history_boats": by_history_boats,
        "by_average_prior_starts": by_average_prior_starts,
        "by_race_number": by_race_number,
        "last_run_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "caveat": "Six tickets x 100 yen are simulated. This shadow stream does not alter production picks and must accumulate a larger prospective sample before adoption.",
    }
    EVAL_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "new_shadow_predictions": len(new_rows),
        "total_shadow_predictions": len(existing),
        "settled_paired_races": len(evaluated),
        "baseline_roi": summary["baseline"]["roi_percent"],
        "adaptive_roi": summary["adaptive_shadow"]["roi_percent"],
        "roi_delta": summary["roi_delta_percentage_points"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
