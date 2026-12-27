#!/usr/bin/env python3
"""Strict append-only prospective shadow: unknown preview course remains missing (no lane fallback)."""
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
SHADOW = DATA / "course_st_strict_forward_shadow.csv"
EVAL_CSV = DATA / "course_st_strict_forward_shadow_evaluation.csv"
EVAL_JSON = DATA / "course_st_strict_forward_shadow_evaluation.json"
PROFILE_WEIGHT = 0.25
PROFILE_K = 5.0
COURSE_ST_PRIOR_K = 5.0

FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "baseline_main", "baseline_backup",
    "course_st_main", "course_st_backup",
    "profile_course_st_main", "profile_course_st_backup",
    "course_st_shrunk_main", "course_st_shrunk_backup",
    "profile_shrunk_course_st_main", "profile_shrunk_course_st_backup",
    "course_st_sample_counts", "course_st_active_boats", "prior_history_boats",
    "base_scores_by_lane", "profile_adjustments_by_lane",
    "raw_st_points_by_lane", "shrunk_st_points_by_lane",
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
    except ValueError:
        return None


def rank_points(values):
    observed = [(lane, value) for lane, value in values.items() if value is not None]
    if len(observed) < 3:
        return {}
    # Average occupied ranks for equal ST values; do not reward a lower lane
    # number merely because two racers recorded the same timing.
    return model.average_rank_points(values, higher=False)


def shrink_course_st(course_values, overall_st, prior_k=COURSE_ST_PRIOR_K):
    """Pull sparse course-specific ST means toward the racer's overall ST."""
    valid = [x for x in course_values if x is not None and 0 < x <= 1]
    if not valid or overall_st is None or not 0 < overall_st <= 1:
        return None
    return (sum(valid) + prior_k * overall_st) / (len(valid) + prior_k)


def score_metrics(rows, prefix):
    # Legacy append-only rows predate shrinkage variants; never fabricate them.
    eligible = [r for r in rows if r.get(prefix + "_hit") not in (None, "")]
    n = len(eligible)
    hits = sum(int(r[prefix + "_hit"]) for r in eligible)
    returned = sum(int(r["payout_yen"]) for r in eligible if int(r[prefix + "_hit"]))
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
        model.key(r["date"], r["stadium_number"], r["race_number"]): r for r in existing
    }
    if len(existing_by_key) != len(existing):
        raise SystemExit("Duplicate course-ST shadow race keys.")

    score_fields = (
        "base_scores_by_lane", "profile_adjustments_by_lane",
        "raw_st_points_by_lane", "shrunk_st_points_by_lane",
    )
    new_rows = []
    updated_rows = 0
    for prediction in predictions:
        race_key = model.key(prediction.get("date"), prediction.get("stadium_number"),
                             prediction.get("race_number"))
        existing_row = existing_by_key.get(race_key)
        if existing_row and all(existing_row.get(field) for field in score_fields):
            continue
        date, venue, race_no = race_key
        dt = deadline(prediction.get("closed_at"))
        if dt is None or dt <= now:
            continue
        race = race_map.get(race_key)
        if not race:
            continue

        # The active production selector may be a probability model. For this
        # score-based course-ST ablation, anchor the comparison to the explicit
        # legacy score baseline when it is present; do not compare score-derived
        # candidates against the probability-selected live tickets.
        baseline_main_source = prediction.get("baseline_main_candidates") or prediction.get("main_candidates")
        baseline_backup_source = prediction.get("baseline_backup_candidates") or prediction.get("backup_candidates")
        baseline_main = model.split(baseline_main_source)
        baseline_backup = model.split(baseline_backup_source)
        baseline_tickets = baseline_main + baseline_backup
        if len(baseline_main) != 3 or len(baseline_backup) != 3 or len(set(baseline_tickets)) != 6:
            continue
        base_scores = model.current_base_scores(prediction)
        if not any(base_scores.values()):
            continue
        if model.make_six_tickets(base_scores) != (baseline_main, baseline_backup):
            continue
        # Backfill only an incomplete, still-open row when the baseline ticket
        # set is unchanged. This preserves the original blind-test comparison.
        if existing_row and (
            model.split(existing_row.get("baseline_main")) != baseline_main
            or model.split(existing_row.get("baseline_backup")) != baseline_backup
        ):
            continue

        racers = race.get("racers") or {}
        preview_racers = (race.get("preview") or {}).get("racers") or {}
        records, course_st, course_st_n, course_st_shrunk = {}, {}, {}, {}
        seen = set()
        for lane in map(str, range(1, 7)):
            boat = racers.get(lane) or {}
            preview = preview_racers.get(lane) or {}
            racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
            if not racer_id or racer_id in seen:
                records = {}
                break
            seen.add(racer_id)
            target_course = str(preview.get("course_number", "")).strip()
            # Strict mode: unknown preview course stays missing; never substitute lane.
            if target_course not in {"1", "2", "3", "4", "5", "6"}:
                target_course = ""
            prior = [r for r in history_by_racer.get(racer_id, []) if r.get("date", "") < date]
            records[lane] = model.profile_for(prior, racer_id, target_course)

            all_st, sts = [], []
            for row in prior:
                st = model.num(row.get("result_start_timing"))
                if st is None or not 0 < st <= 1:
                    continue
                all_st.append(st)
                if str(row.get("course_number", "")).strip() == target_course:
                    sts.append(st)
            course_st[lane] = statistics.mean(sts) if sts else None
            course_st_n[lane] = len(sts)
            overall_st = statistics.mean(all_st) if all_st else None
            # Empirical-Bayes shrinkage: sparse course-specific ST samples
            # are pulled toward the racer's broader historical ST mean.
            course_st_shrunk[lane] = shrink_course_st(sts, overall_st)
        if set(records) != set(map(str, range(1, 7))):
            continue

        points = model.profile_points(records)
        profile_scores = {}
        for lane, record in records.items():
            reliability = record["starts"] / (record["starts"] + PROFILE_K) if record else 0.0
            profile_scores[lane] = base_scores[lane] + PROFILE_WEIGHT * points[lane] * reliability

        st_points = rank_points(course_st)
        course_scores = {lane: base_scores[lane] + st_points.get(lane, 0) for lane in base_scores}
        combined_scores = {
            lane: profile_scores[lane] + st_points.get(lane, 0) for lane in base_scores
        }
        shrunk_st_points = rank_points(course_st_shrunk)
        shrunk_course_scores = {
            lane: base_scores[lane] + shrunk_st_points.get(lane, 0) for lane in base_scores
        }
        shrunk_combined_scores = {
            lane: profile_scores[lane] + shrunk_st_points.get(lane, 0) for lane in base_scores
        }
        st_main, st_backup = model.make_six_tickets(course_scores)
        combo_main, combo_backup = model.make_six_tickets(combined_scores)
        shrunk_main, shrunk_backup = model.make_six_tickets(shrunk_course_scores)
        profile_shrunk_main, profile_shrunk_backup = model.make_six_tickets(shrunk_combined_scores)
        ticket_sets = (st_main, st_backup, combo_main, combo_backup,
                       shrunk_main, shrunk_backup, profile_shrunk_main, profile_shrunk_backup)
        if any(len(x) != 3 for x in ticket_sets):
            raise SystemExit(f"Invalid course-ST candidate tickets: {race_key}")
        for main_tickets, backup_tickets in ((st_main, st_backup), (combo_main, combo_backup),
                                             (shrunk_main, shrunk_backup),
                                             (profile_shrunk_main, profile_shrunk_backup)):
            if len(set(main_tickets + backup_tickets)) != 6:
                raise SystemExit(f"Duplicate course-ST candidate tickets: {race_key}")

        row_data = {
            "date": date, "stadium_number": venue, "race_number": race_no,
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "baseline_main": ";".join(baseline_main),
            "baseline_backup": ";".join(baseline_backup),
            "course_st_main": ";".join(st_main),
            "course_st_backup": ";".join(st_backup),
            "profile_course_st_main": ";".join(combo_main),
            "profile_course_st_backup": ";".join(combo_backup),
            "course_st_shrunk_main": ";".join(shrunk_main),
            "course_st_shrunk_backup": ";".join(shrunk_backup),
            "profile_shrunk_course_st_main": ";".join(profile_shrunk_main),
            "profile_shrunk_course_st_backup": ";".join(profile_shrunk_backup),
            "course_st_sample_counts": ";".join(f"{lane}:{course_st_n[lane]}" for lane in sorted(course_st_n, key=int)),
            "course_st_active_boats": sum(x is not None for x in course_st.values()),
            "prior_history_boats": sum(x is not None for x in records.values()),
            # Persist lane-level components so multiplier sweeps can be replayed
            # without recomputing from future or post-race information.
            "base_scores_by_lane": ";".join(f"{lane}:{base_scores[lane]:.8f}" for lane in sorted(base_scores, key=int)),
            "profile_adjustments_by_lane": ";".join(f"{lane}:{profile_scores[lane] - base_scores[lane]:.8f}" for lane in sorted(base_scores, key=int)),
            "raw_st_points_by_lane": ";".join(f"{lane}:{st_points.get(lane, 0):.8f}" for lane in sorted(base_scores, key=int)),
            "shrunk_st_points_by_lane": ";".join(f"{lane}:{shrunk_st_points.get(lane, 0):.8f}" for lane in sorted(base_scores, key=int)),
        }
        if existing_row:
            existing_row.update(row_data)
            updated_rows += 1
        else:
            new_rows.append(row_data)

    schema_needs_upgrade = bool(existing) and any(field not in existing[0] for field in FIELDS)
    if new_rows or updated_rows or schema_needs_upgrade:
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
        for prefix in ("baseline", "course_st", "profile_course_st",
                       "course_st_shrunk", "profile_shrunk_course_st"):
            main_key, backup_key = prefix + "_main", prefix + "_backup"
            if not row.get(main_key) or not row.get(backup_key):
                if prefix in ("baseline", "course_st", "profile_course_st"):
                    raise SystemExit(f"Missing frozen legacy {prefix} tickets: {k}")
                continue
            tickets = model.split(row[main_key]) + model.split(row[backup_key])
            if len(tickets) != 6 or len(set(tickets)) != 6:
                raise SystemExit(f"Invalid frozen {prefix} tickets: {k}")
        evaluated.append({
            **row, "winning_combination": winning, "payout_yen": int(payout),
            "baseline_hit": int(winning in set(model.split(row["baseline_main"]) + model.split(row["baseline_backup"]))),
            "course_st_hit": int(winning in set(model.split(row["course_st_main"]) + model.split(row["course_st_backup"]))),
            "profile_course_st_hit": int(winning in set(model.split(row["profile_course_st_main"]) + model.split(row["profile_course_st_backup"]))),
            "course_st_shrunk_hit": (
                int(winning in set(model.split(row["course_st_shrunk_main"]) + model.split(row["course_st_shrunk_backup"])))
                if row.get("course_st_shrunk_main") and row.get("course_st_shrunk_backup") else None
            ),
            "profile_shrunk_course_st_hit": (
                int(winning in set(model.split(row["profile_shrunk_course_st_main"]) + model.split(row["profile_shrunk_course_st_backup"])))
                if row.get("profile_shrunk_course_st_main") and row.get("profile_shrunk_course_st_backup") else None
            ),
        })

    evaluated.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    eval_fields = [*FIELDS, "winning_combination", "payout_yen",
                   "baseline_hit", "course_st_hit", "profile_course_st_hit",
                   "course_st_shrunk_hit", "profile_shrunk_course_st_hit"]
    write_rows(EVAL_CSV, eval_fields, evaluated)
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "shadow_predictions_append_only": True,
        "created_strictly_before_deadline": True,
        "history_uses_prior_calendar_dates_only": True,
        "same_settled_race_sample": True,
        "new_shadow_predictions_this_run": len(new_rows),
        "shadow_predictions_total": len(existing),
        "settled_paired_races": len(evaluated),
        "course_st_feature_active_races": sum(int(r["course_st_active_boats"]) >= 3 for r in existing),
        "baseline": score_metrics(evaluated, "baseline"),
        "course_st_raw": score_metrics(evaluated, "course_st"),
        "profile_plus_course_st": score_metrics(evaluated, "profile_course_st"),
        "course_st_shrunk": score_metrics(evaluated, "course_st_shrunk"),
        "profile_plus_shrunk_course_st": score_metrics(evaluated, "profile_shrunk_course_st"),
        "course_st_prior_k": COURSE_ST_PRIOR_K,
        "last_run_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "caveat": "Course-specific ST and profile candidates are research-only, six tickets x 100 yen simulated, and do not alter live picks.",
    }
    EVAL_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "new_shadow_predictions": len(new_rows),
        "backfilled_shadow_predictions": updated_rows,
        "total_shadow_predictions": len(existing),
        "settled_paired_races": len(evaluated),
        "course_st_active_races": summary["course_st_feature_active_races"],
        "shrunk_course_st_prior_k": COURSE_ST_PRIOR_K,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
