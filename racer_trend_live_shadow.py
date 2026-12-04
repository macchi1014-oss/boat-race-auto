#!/usr/bin/env python3
"""Prospective research-only shadow model for racer recent form and improvement.

All features use completed races from earlier calendar dates only. Frozen
six-ticket predictions are appended before the deadline and never rewritten.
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
SHADOW = DATA / "racer_trend_live_shadow.csv"
EVAL_CSV = DATA / "racer_trend_live_shadow_evaluation.csv"
EVAL_JSON = DATA / "racer_trend_live_shadow_evaluation.json"
TREND_WEIGHT = 0.35
SHRINK_K = 5.0
FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "trend_weight", "shrink_k", "baseline_main", "baseline_backup",
    "trend_main", "trend_backup", "eligible_boats",
    "average_recent_starts", "average_recent5_finish",
    "average_recent10_finish", "average_recent20_finish",
    "improving_boats", "declining_boats",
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


def valid_history(rows, target_date):
    valid = []
    for row in rows:
        if not row.get("date") or row["date"] >= target_date:
            continue
        place = model.num(row.get("place_number"))
        if place is None or not 1 <= place <= 6:
            continue
        valid.append((row, int(place)))
    valid.sort(key=lambda x: (
        x[0].get("date", ""),
        int(model.num(x[0].get("stadium_number")) or 0),
        int(model.num(x[0].get("race_number")) or 0),
    ))
    return valid


def recent_metrics(rows, target_date):
    valid = valid_history(rows, target_date)
    places = [place for _, place in valid]
    sts = [model.num(row.get("result_start_timing")) for row, _ in valid]
    sts = [x for x in sts if x is not None and 0 < x <= 1]
    if not places:
        return None

    def avg_finish(values):
        return statistics.mean(values) if values else None

    recent5 = places[-5:]
    recent10 = places[-10:]
    recent20 = places[-20:]
    previous5 = places[-10:-5]
    previous10 = places[-20:-10]
    recent_st = sts[-5:]
    previous_st = sts[-10:-5]

    r5 = avg_finish(recent5)
    r10 = avg_finish(recent10)
    r20 = avg_finish(recent20)
    p5 = avg_finish(previous5)
    p10 = avg_finish(previous10)
    r5_top2 = sum(x <= 2 for x in recent5) / len(recent5)
    p5_top2 = sum(x <= 2 for x in previous5) / len(previous5) if previous5 else None
    r5_win = sum(x == 1 for x in recent5) / len(recent5)
    p5_win = sum(x == 1 for x in previous5) / len(previous5) if previous5 else None
    r_st = avg_finish(recent_st)
    p_st = avg_finish(previous_st)

    return {
        "starts": len(places),
        "recent5_n": len(recent5), "recent10_n": len(recent10),
        "recent20_n": len(recent20),
        "recent5_finish": r5, "recent10_finish": r10,
        "recent20_finish": r20,
        "previous5_finish": p5, "previous10_finish": p10,
        "recent5_top2": r5_top2, "previous5_top2": p5_top2,
        "recent5_win": r5_win, "previous5_win": p5_win,
        "recent5_st": r_st, "previous5_st": p_st,
        # Positive values mean recent improvement.
        "finish_improvement": (p5 - r5) if p5 is not None else None,
        "top2_improvement": (r5_top2 - p5_top2) if p5_top2 is not None else None,
        "win_improvement": (r5_win - p5_win) if p5_win is not None else None,
        "st_improvement": (p_st - r_st) if p_st is not None and r_st is not None else None,
    }


def trend_points(metrics_by_lane):
    configs = [
        ("recent5_finish", 0.25, False),
        ("recent10_finish", 0.15, False),
        ("recent20_finish", 0.10, False),
        ("recent5_top2", 0.15, True),
        ("finish_improvement", 0.15, True),
        ("top2_improvement", 0.10, True),
        ("st_improvement", 0.10, True),
    ]
    lanes = list(metrics_by_lane)
    neutral = (len(lanes) + 1) / 2
    scores = {lane: 0.0 for lane in lanes}
    used = {lane: 0.0 for lane in lanes}
    for field, weight, higher in configs:
        values = {lane: (m.get(field) if m and m["recent5_n"] >= 3 else None)
                  for lane, m in metrics_by_lane.items()}
        ranks = model.average_rank_points(values, higher)
        for lane in lanes:
            if values[lane] is not None and lane in ranks:
                scores[lane] += weight * ranks[lane]
                used[lane] += weight
    return {
        lane: (scores[lane] / used[lane] if used[lane] else neutral)
        for lane in lanes
    }


def metrics_summary(rows, field):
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

    by_racer = defaultdict(list)
    for row in history:
        racer = str(row.get("racer_number", "")).strip()
        if racer and row.get("date"):
            by_racer[racer].append(row)

    race_map = {}
    for path in sorted(DATA.glob("????????.json")):
        for date, venue, race_no, race in model.parse_races(path):
            race_map[model.key(date, venue, race_no)] = race

    existing = read_rows(SHADOW)
    existing_keys = {
        model.key(r["date"], r["stadium_number"], r["race_number"])
        for r in existing
    }
    if len(existing_keys) != len(existing):
        raise SystemExit("Duplicate racer-trend shadow race keys.")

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
        trend_by_lane = {}
        for lane in map(str, range(1, 7)):
            boat = racers.get(lane) or {}
            racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
            if not racer_id:
                trend_by_lane = {}
                break
            trend_by_lane[lane] = recent_metrics(by_racer.get(racer_id, []), date)
        if set(trend_by_lane) != set(map(str, range(1, 7))):
            continue

        points = trend_points(trend_by_lane)
        adjusted = {}
        for lane, metric in trend_by_lane.items():
            # Trend features use at most the latest 20 starts; lifetime volume
            # must not make a short recent window appear more certain.
            recent_n = metric["recent20_n"] if metric else 0
            reliability = recent_n / (recent_n + SHRINK_K) if recent_n else 0.0
            adjusted[lane] = base_scores[lane] + TREND_WEIGHT * points[lane] * reliability
        trend_main, trend_backup = model.make_six_tickets(adjusted)
        trend_tickets = trend_main + trend_backup
        if len(trend_tickets) != 6 or len(set(trend_tickets)) != 6:
            raise SystemExit(f"Invalid racer-trend ticket set: {race_key}")

        available = [m for m in trend_by_lane.values() if m]
        new_rows.append({
            "date": date, "stadium_number": venue, "race_number": race_no,
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "trend_weight": TREND_WEIGHT, "shrink_k": int(SHRINK_K),
            "baseline_main": ";".join(base_main),
            "baseline_backup": ";".join(base_backup),
            "trend_main": ";".join(trend_main),
            "trend_backup": ";".join(trend_backup),
            "eligible_boats": sum(1 for m in available if m["recent5_n"] >= 3),
            "average_recent_starts": round(statistics.mean([m["starts"] for m in available]), 2) if available else 0,
            "average_recent5_finish": round(statistics.mean([m["recent5_finish"] for m in available]), 3) if available else "",
            "average_recent10_finish": round(statistics.mean([m["recent10_finish"] for m in available]), 3) if available else "",
            "average_recent20_finish": round(statistics.mean([m["recent20_finish"] for m in available]), 3) if available else "",
            "improving_boats": sum(1 for m in available if (m["finish_improvement"] or 0) > 0.3),
            "declining_boats": sum(1 for m in available if (m["finish_improvement"] or 0) < -0.3),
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
        k = model.key(row["date"], row["stadium_number"], row["race_number"])
        result = result_map.get(k)
        if not result:
            continue
        winning = result.get("winning_combination", "")
        payout = model.num(result.get("payout_yen"))
        if not winning or payout is None:
            continue
        baseline = model.split(row["baseline_main"]) + model.split(row["baseline_backup"])
        trend = model.split(row["trend_main"]) + model.split(row["trend_backup"])
        if len(baseline) != 6 or len(set(baseline)) != 6 or len(trend) != 6 or len(set(trend)) != 6:
            raise SystemExit(f"Invalid frozen ticket set: {k}")
        evaluated.append({
            **row, "winning_combination": winning, "payout_yen": int(payout),
            "baseline_hit": int(winning in set(baseline)),
            "trend_hit": int(winning in set(trend)),
        })

    evaluated.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    eval_fields = [*FIELDS, "winning_combination", "payout_yen", "baseline_hit", "trend_hit"]
    write_rows(EVAL_CSV, eval_fields, evaluated)
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "shadow_predictions_append_only": True,
        "created_strictly_before_deadline": True,
        "history_uses_prior_calendar_dates_only": True,
        "same_settled_race_sample": True,
        "trend_weight": TREND_WEIGHT, "shrink_k": int(SHRINK_K),
        "shadow_predictions_total": len(existing),
        "new_shadow_predictions_this_run": len(new_rows),
        "settled_paired_races": len(evaluated),
        "baseline": metrics_summary(evaluated, "baseline_hit"),
        "recent_form_shadow": metrics_summary(evaluated, "trend_hit"),
        "roi_delta_percentage_points": round(
            metrics_summary(evaluated, "trend_hit")["roi_percent"] -
            metrics_summary(evaluated, "baseline_hit")["roi_percent"], 2
        ) if evaluated else None,
        "last_run_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "caveat": "Six tickets x 100 yen simulated. Recent form is research-only; minimum three starts in recent five are required for a boat to count as eligible.",
    }
    EVAL_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "new_shadow_predictions": len(new_rows),
        "total_shadow_predictions": len(existing),
        "settled_paired_races": len(evaluated),
        "baseline_roi": summary["baseline"]["roi_percent"],
        "trend_roi": summary["recent_form_shadow"]["roi_percent"],
        "roi_delta": summary["roi_delta_percentage_points"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
