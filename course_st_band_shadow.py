#!/usr/bin/env python3
"""Research-only prospective test of a raw course-ST-variability gate.

The 0.04 <= mean racer/course ST sample SD < 0.06 gate is fixed in advance.
It only gates the course-ST speed correction; it never changes production picks.
"""
import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import adaptive_profile_shadow as model
import course_st_stability_shadow as stability

JST = ZoneInfo("Asia/Tokyo")
DATA = Path("data")
SHADOW = DATA / "course_st_band_live_shadow.csv"
EVAL_CSV = DATA / "course_st_band_live_shadow_evaluation.csv"
EVAL_JSON = DATA / "course_st_band_live_shadow_evaluation.json"
LOW, HIGH = 0.04, 0.06
PRIOR_DF = 5

FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "baseline_main", "baseline_backup",
    "course_speed_main", "course_speed_backup",
    "course_speed_stability_main", "course_speed_stability_backup",
    "course_speed_band_main", "course_speed_band_backup",
    "mean_raw_course_st_sd", "active_boats", "course_st_counts",
    "course_st_sds", "course_st_courses", "band_applied",
    "course_speed_band_min4_main", "course_speed_band_min4_backup",
    "course_speed_band_min5_main", "course_speed_band_min5_backup",
    "course_speed_band_late_min3_main", "course_speed_band_late_min3_backup",
    "course_speed_band_late_min4_main", "course_speed_band_late_min4_backup",
    "course_speed_band_late_min5_main", "course_speed_band_late_min5_backup",
    "course_speed_band_late_9_12_min3_main", "course_speed_band_late_9_12_min3_backup",
]
EVAL_FIELDS = FIELDS + [
    "winning_combination", "payout_yen",
    "baseline_hit", "course_speed_hit",
    "course_speed_stability_hit", "course_speed_band_hit",
    "course_speed_band_min4_hit", "course_speed_band_min5_hit",
    "course_speed_band_late_min3_hit",
    "course_speed_band_late_min4_hit",
    "course_speed_band_late_min5_hit",
    "course_speed_band_late_9_12_min3_hit",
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


def raw_sample_sd(values):
    if len(values) < 3:
        return None
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
    return math.sqrt(max(0.0, variance))


def valid_st(row):
    value = model.num(row.get("result_start_timing"))
    return value if value is not None and 0 < value <= 1 else None


def summarize(rows, prefix):
    n = len(rows)
    hits = sum(int(r[prefix + "_hit"]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[prefix + "_hit"]))
    stake = n * 600
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2) if n else 0,
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if n else 0,
    }


def gated_band_tickets(row, min_course_starts):
    """Use the frozen speed-correction tickets only when every observed SD
    estimate has enough racer/course history; otherwise retain baseline."""
    if int(row.get("band_applied") or 0) != 1:
        return row["baseline_main"], row["baseline_backup"], 0
    counts = dict(
        part.split(":", 1) for part in (row.get("course_st_counts") or "").split(";")
        if ":" in part
    )
    sds = dict(
        part.split(":", 1) for part in (row.get("course_st_sds") or "").split(";")
        if ":" in part
    )
    observed = [lane for lane, value in sds.items() if value.strip()]
    if len(observed) < 3:
        return row["baseline_main"], row["baseline_backup"], 0
    if min((int(counts.get(lane, "0") or 0) for lane in observed), default=0) < min_course_starts:
        return row["baseline_main"], row["baseline_backup"], 0
    return row["course_speed_main"], row["course_speed_backup"], 1


def gated_late_band_tickets(row, min_course_starts):
    """Apply the frozen ST-band correction only in races 9-12 and only
    when the history-count gate is met; otherwise keep baseline tickets."""
    race_no = int(row.get("race_number") or 0)
    if race_no < 9 or race_no > 12:
        return row["baseline_main"], row["baseline_backup"], 0
    return gated_band_tickets(row, min_course_starts)


def gated_late_9_12_band_tickets(row, min_course_starts):
    """Apply the frozen ST-band correction only in races 9 and 12."""
    race_no = int(row.get("race_number") or 0)
    if race_no not in (9, 12):
        return row["baseline_main"], row["baseline_backup"], 0
    return gated_band_tickets(row, min_course_starts)


def main():
    now = datetime.now(JST)
    history = model.read_csv(model.HISTORY)
    predictions = model.read_csv(model.PREDICTIONS)
    results = model.read_csv(model.RESULTS)
    if not history or not predictions:
        raise SystemExit("Required racer history or predictions are missing/empty.")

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
        model.key(r["date"], r["stadium_number"], r["race_number"])
        for r in existing
    }
    if len(existing_keys) != len(existing):
        raise SystemExit("Duplicate course-ST-band shadow race keys.")

    new_rows = []
    for prediction in predictions:
        race_key = model.key(
            prediction.get("date"), prediction.get("stadium_number"),
            prediction.get("race_number")
        )
        if race_key in existing_keys:
            continue
        date, venue, race_no = race_key
        close = deadline(prediction.get("closed_at"))
        # Strictly prospective: never create a new shadow pick after the deadline.
        if close is None or close <= now:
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
        means, raw_sds, shrunk_sds, counts, courses = {}, {}, {}, {}, {}
        seen = set()
        for lane in map(str, range(1, 7)):
            boat = racers.get(lane) or {}
            preview = preview_racers.get(lane) or {}
            racer = str(boat.get("number", boat.get("racer_number", ""))).strip()
            if not racer or racer in seen:
                means = {}
                break
            seen.add(racer)
            course = str(preview.get("course_number", "")).strip()
            # Match the existing live course-ST shadow's fallback when preview
            # course is unavailable; record the chosen course for auditability.
            if course not in {"1", "2", "3", "4", "5", "6"}:
                course = lane
            courses[lane] = course
            prior = [
                r for r in history_by_racer.get(racer, [])
                if str(r.get("date", "")) < date
                and str(r.get("course_number", "")).strip() == course
            ]
            values = [valid_st(r) for r in prior]
            values = [x for x in values if x is not None]
            counts[lane] = len(values)
            raw_sd = raw_sample_sd(values)
            raw_sds[lane] = raw_sd
            if raw_sd is not None:
                means[lane] = sum(values) / len(values)
                pooled = [
                    valid_st(r) for r in history
                    if str(r.get("date", "")) < date
                    and str(r.get("course_number", "")).strip() == course
                ]
                pooled = [x for x in pooled if x is not None]
                shrunk_sds[lane] = stability.shrunk_standard_deviation(
                    values, pooled, prior_df=PRIOR_DF
                )
            else:
                means[lane] = None
                shrunk_sds[lane] = None

        if len(means) != 6:
            continue
        speed_points = stability.rank_points(means)
        stability_points = stability.rank_points(shrunk_sds)
        speed_scores = {
            lane: base_scores[lane] + speed_points.get(lane, 0.0)
            for lane in base_scores
        }
        blend_scores = {
            lane: base_scores[lane]
            + 0.70 * speed_points.get(lane, 0.0)
            + 0.30 * stability_points.get(lane, 0.0)
            for lane in base_scores
        }
        speed_main, speed_backup = model.make_six_tickets(speed_scores)
        blend_main, blend_backup = model.make_six_tickets(blend_scores)

        observed_sds = [x for x in raw_sds.values() if x is not None]
        active = len(observed_sds)
        mean_raw_sd = sum(observed_sds) / active if active else None
        apply_band = (
            active >= 3 and mean_raw_sd is not None
            and LOW <= mean_raw_sd < HIGH
        )
        band_scores = speed_scores if apply_band else base_scores
        band_main, band_backup = model.make_six_tickets(band_scores)

        variants = (
            (speed_main, speed_backup),
            (blend_main, blend_backup),
            (band_main, band_backup),
        )
        for main_tickets, backup_tickets in variants:
            if (len(main_tickets) != 3 or len(backup_tickets) != 3
                    or len(set(main_tickets + backup_tickets)) != 6):
                raise SystemExit(f"Invalid six-ticket candidate: {race_key}")

        new_row = {
            "date": date, "stadium_number": venue, "race_number": race_no,
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "baseline_main": ";".join(baseline_main),
            "baseline_backup": ";".join(baseline_backup),
            "course_speed_main": ";".join(speed_main),
            "course_speed_backup": ";".join(speed_backup),
            "course_speed_stability_main": ";".join(blend_main),
            "course_speed_stability_backup": ";".join(blend_backup),
            "course_speed_band_main": ";".join(band_main),
            "course_speed_band_backup": ";".join(band_backup),
            "mean_raw_course_st_sd": "" if mean_raw_sd is None else round(mean_raw_sd, 6),
            "active_boats": active,
            "course_st_counts": ";".join(f"{lane}:{counts.get(lane, 0)}" for lane in map(str, range(1, 7))),
            "course_st_sds": ";".join(
                f"{lane}:{'' if raw_sds.get(lane) is None else round(raw_sds[lane], 6)}"
                for lane in map(str, range(1, 7))
            ),
            "course_st_courses": ";".join(f"{lane}:{courses.get(lane, '')}" for lane in map(str, range(1, 7))),
            "band_applied": int(apply_band),
        }
        for threshold in (4, 5):
            main_tickets, backup_tickets, _ = gated_band_tickets(new_row, threshold)
            new_row[f"course_speed_band_min{threshold}_main"] = main_tickets
            new_row[f"course_speed_band_min{threshold}_backup"] = backup_tickets
        for threshold in (3, 4, 5):
            main_tickets, backup_tickets, _ = gated_late_band_tickets(new_row, threshold)
            new_row[f"course_speed_band_late_min{threshold}_main"] = main_tickets
            new_row[f"course_speed_band_late_min{threshold}_backup"] = backup_tickets
        main_tickets, backup_tickets, _ = gated_late_9_12_band_tickets(new_row, 3)
        new_row["course_speed_band_late_9_12_min3_main"] = main_tickets
        new_row["course_speed_band_late_9_12_min3_backup"] = backup_tickets
        new_rows.append(new_row)

    # Backfill the additional research-only gates for previously recorded rows.
    for row in existing + new_rows:
        for threshold in (4, 5):
            main_tickets, backup_tickets, _ = gated_band_tickets(row, threshold)
            row[f"course_speed_band_min{threshold}_main"] = main_tickets
            row[f"course_speed_band_min{threshold}_backup"] = backup_tickets
        for threshold in (3, 4, 5):
            main_tickets, backup_tickets, _ = gated_late_band_tickets(row, threshold)
            row[f"course_speed_band_late_min{threshold}_main"] = main_tickets
            row[f"course_speed_band_late_min{threshold}_backup"] = backup_tickets
        main_tickets, backup_tickets, _ = gated_late_9_12_band_tickets(row, 3)
        row["course_speed_band_late_9_12_min3_main"] = main_tickets
        row["course_speed_band_late_9_12_min3_backup"] = backup_tickets

    if new_rows:
        existing.extend(new_rows)
        existing.sort(key=lambda r: (
            r["date"], int(r["stadium_number"]), int(r["race_number"])
        ))
        write_csv(SHADOW, FIELDS, existing)

    result_map = {
        model.key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
        for r in results
    }
    evaluated = []
    for row in existing:
        result = result_map.get(model.key(
            row["date"], row["stadium_number"], row["race_number"]
        ))
        if not result:
            continue
        winning = result.get("winning_combination", "")
        payout = model.num(result.get("payout_yen"))
        if not winning or payout is None:
            continue
        item = {**row, "winning_combination": winning, "payout_yen": int(payout)}
        for prefix in ("baseline", "course_speed", "course_speed_stability", "course_speed_band"):
            tickets = model.split(row[prefix + "_main"]) + model.split(row[prefix + "_backup"])
            item[prefix + "_hit"] = int(winning in set(tickets))
        for threshold in (4, 5):
            prefix = f"course_speed_band_min{threshold}"
            tickets = model.split(row[prefix + "_main"]) + model.split(row[prefix + "_backup"])
            item[prefix + "_hit"] = int(winning in set(tickets))
        for threshold in (3, 4, 5):
            prefix = f"course_speed_band_late_min{threshold}"
            tickets = model.split(row[prefix + "_main"]) + model.split(row[prefix + "_backup"])
            item[prefix + "_hit"] = int(winning in set(tickets))
        prefix = "course_speed_band_late_9_12_min3"
        tickets = model.split(row[prefix + "_main"]) + model.split(row[prefix + "_backup"])
        item[prefix + "_hit"] = int(winning in set(tickets))
        evaluated.append(item)

    evaluated.sort(key=lambda r: (
        r["date"], int(r["stadium_number"]), int(r["race_number"])
    ))
    write_csv(EVAL_CSV, EVAL_FIELDS, evaluated)
    band_rows = [r for r in evaluated if int(r["band_applied"]) == 1]
    band_min4_rows = [
        r for r in evaluated
        if gated_band_tickets(r, 4)[2] == 1
    ]
    band_min5_rows = [
        r for r in evaluated
        if gated_band_tickets(r, 5)[2] == 1
    ]
    late_band_rows = [r for r in evaluated if 9 <= int(r["race_number"]) <= 12]
    late_min3_rows = [r for r in late_band_rows if gated_late_band_tickets(r, 3)[2] == 1]
    late_min4_rows = [r for r in late_band_rows if gated_late_band_tickets(r, 4)[2] == 1]
    late_min5_rows = [r for r in late_band_rows if gated_late_band_tickets(r, 5)[2] == 1]
    late_race_number_breakdown = {}
    for race_no in range(9, 13):
        race_rows = [r for r in late_band_rows if int(r["race_number"]) == race_no]
        applied_rows = [
            r for r in race_rows
            if gated_late_band_tickets(r, 3)[2] == 1
        ]
        late_race_number_breakdown[str(race_no)] = {
            "all_races": {
                prefix: summarize(race_rows, prefix)
                for prefix in ("baseline", "course_speed_band_late_min3")
            },
            "correction_applied_only": {
                prefix: summarize(applied_rows, prefix)
                for prefix in ("baseline", "course_speed_band_late_min3")
            },
        }
    late_daily = {}
    for day in sorted({r.get("date", "") for r in late_band_rows}):
        day_rows = [r for r in late_band_rows if r.get("date", "") == day]
        day_applied = [r for r in day_rows if gated_late_band_tickets(r, 3)[2] == 1]
        late_daily[day] = {
            "all_late_races": {
                prefix: summarize(day_rows, prefix)
                for prefix in ("baseline", "course_speed_band_late_min3")
            },
            "correction_applied_races": {
                prefix: summarize(day_applied, prefix)
                for prefix in ("baseline", "course_speed_band_late_min3")
            },
        }
    late_9_12_daily = {}
    for day in sorted({r.get("date", "") for r in evaluated}):
        day_rows = [r for r in evaluated if r.get("date", "") == day]
        applied_day = [
            r for r in day_rows
            if gated_late_9_12_band_tickets(r, 3)[2] == 1
        ]
        late_9_12_daily[day] = {
            "baseline": summarize(day_rows, "baseline"),
            "race_9_12_only": summarize(day_rows, "course_speed_band_late_9_12_min3"),
            "correction_applied_races": len(applied_day),
            "applied_only_baseline": summarize(applied_day, "baseline"),
            "applied_only_corrected": summarize(applied_day, "course_speed_band_late_9_12_min3"),
        }
    late_9_12_race_number = {}
    for race_no in (9, 12):
        race_rows = [r for r in evaluated if int(r["race_number"]) == race_no]
        applied_rows = [
            r for r in race_rows
            if gated_late_9_12_band_tickets(r, 3)[2] == 1
        ]
        late_9_12_race_number[str(race_no)] = {
            "all_races_baseline": summarize(race_rows, "baseline"),
            "all_races_corrected": summarize(race_rows, "course_speed_band_late_9_12_min3"),
            "correction_applied_races": len(applied_rows),
            "applied_only_baseline": summarize(applied_rows, "baseline"),
            "applied_only_corrected": summarize(applied_rows, "course_speed_band_late_9_12_min3"),
        }
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_calendar_dates_only": True,
        "new_predictions_only_before_deadline": True,
        "same_race_sample_for_all_variants": True,
        "fixed_raw_sd_band": {"lower_inclusive": LOW, "upper_exclusive": HIGH},
        "minimum_observed_boats": 3,
        "band_variant": "course-speed correction only when mean raw racer/course sample SD is in the fixed band; baseline otherwise",
        "history_latest_date": max((r.get("date", "") for r in history), default=""),
        "shadow_races": len(existing),
        "evaluated_races": len(evaluated),
        "band_applied_races": sum(int(r["band_applied"]) for r in existing),
        "late_race_gate": {
            "fixed_race_numbers": "9-12 only",
            "non_late_races_use_baseline": True,
            "late_races_evaluated": len(late_band_rows),
            "late_band_correction_applied_races": len(late_min3_rows),
            "minimum_3_history_applied_races": len(late_min3_rows),
            "minimum_4_history_applied_races": len(late_min4_rows),
            "minimum_5_history_applied_races": len(late_min5_rows),
            "definition": "apply the existing fixed ST variability band only in races 9-12; within those races require at least three observed SD estimates and every observed estimate to have the stated minimum prior starts; otherwise retain baseline tickets"
        },
        "history_count_gates": {
            "minimum_course_starts_4_applied_races": len(band_min4_rows),
            "minimum_course_starts_5_applied_races": len(band_min5_rows),
            "definition": "gate requires at least three observed racer/course SD estimates and every observed estimate to have the stated minimum prior starts; otherwise baseline tickets are retained"
        },
        "all_evaluated": {
            prefix: summarize(evaluated, prefix)
            for prefix in (
                "baseline", "course_speed", "course_speed_stability", "course_speed_band",
                "course_speed_band_min4", "course_speed_band_min5"
            )
        },
        "band_subset": {
            prefix: summarize(band_rows, prefix)
            for prefix in (
                "baseline", "course_speed", "course_speed_stability", "course_speed_band",
                "course_speed_band_min4", "course_speed_band_min5"
            )
        },
        "minimum_4_history_applied_subset": {
            prefix: summarize(band_min4_rows, prefix)
            for prefix in ("baseline", "course_speed_band_min4")
        },
        "minimum_5_history_applied_subset": {
            prefix: summarize(band_min5_rows, prefix)
            for prefix in ("baseline", "course_speed_band_min5")
        },
        "late_races_9_to_12": {
            prefix: summarize(late_band_rows, prefix)
            for prefix in ("baseline", "course_speed_band", "course_speed_band_late_min3",
                           "course_speed_band_late_min4", "course_speed_band_late_min5",
                           "course_speed_band_late_9_12_min3")
        },
        "late_9_and_12_only": {
            "correction_applied_races": sum(1 for r in late_band_rows if gated_late_9_12_band_tickets(r, 3)[2] == 1),
            "baseline_all_evaluated": summarize(evaluated, "baseline"),
            "all_evaluated": summarize(evaluated, "course_speed_band_late_9_12_min3"),
            "races_9_and_12": summarize([r for r in evaluated if int(r["race_number"]) in (9, 12)], "course_speed_band_late_9_12_min3"),
            "races_10_and_11": summarize([r for r in evaluated if int(r["race_number"]) in (10, 11)], "course_speed_band_late_9_12_min3"),
            "by_race_number": late_9_12_race_number,
            "daily_consistency": late_9_12_daily,
        },
        "late_race_number_breakdown": late_race_number_breakdown,
        "late_daily_consistency": late_daily,
        "late_band_applied_subsets": {
            "minimum_3": {prefix: summarize(late_min3_rows, prefix)
                          for prefix in ("baseline", "course_speed_band_late_min3")},
            "minimum_4": {prefix: summarize(late_min4_rows, prefix)
                          for prefix in ("baseline", "course_speed_band_late_min4")},
            "minimum_5": {prefix: summarize(late_min5_rows, prefix)
                          for prefix in ("baseline", "course_speed_band_late_min5")}
        },
    }
    EVAL_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
