#!/usr/bin/env python3
"""Research-only late official-preview refresh shadow.

For each saved prediction, use the first subsequent complete official snapshot
captured before the deadline with at least two minutes remaining. Re-run the
existing scorer on a minimal pre-race input (program racers + preview only),
then compare it with the saved prediction. Results are evaluation labels only.
"""
import csv
import json
import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from snapshot_storage import iter_snapshot_rows

import main as engine

DATA = Path("data")
PREDICTIONS = DATA / "predictions.csv"
RESULTS = DATA / "race_results.csv"
SNAPSHOTS = DATA / "official_beforeinfo_snapshots.jsonl"
HISTORY = DATA / "official_beforeinfo_late_shadow_history.csv"
REPORT = DATA / "official_beforeinfo_late_shadow.json"
MINUTES_LEFT = 2.0
JST = timezone(timedelta(hours=9))

FIELDS = [
    "date", "stadium_number", "race_number",
    "baseline_generated_at", "baseline_source", "snapshot_at", "minutes_left",
    "snapshot_delay_minutes",
    "baseline_main_candidates", "baseline_backup_candidates",
    "shadow_main_candidates", "shadow_backup_candidates",
    "changed_ticket_count", "main_axis_changed",
    "winning_combination", "payout_yen",
    "baseline_hit", "shadow_hit",
    "baseline_return_yen", "shadow_return_yen", "settled_at",
]


def parse_time(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
        return parsed.replace(tzinfo=JST) if parsed.tzinfo is None else parsed
    except ValueError:
        return None


def race_key(row):
    return (
        str(row.get("date", "")),
        str(row.get("stadium_number", "")),
        str(row.get("race_number", "")),
    )


def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def read_races():
    races = {}
    if not DATA.exists():
        return races
    for filename in sorted(os.listdir(DATA)):
        if not (filename.endswith(".json") and filename[:8].isdigit()):
            continue
        path = DATA / filename
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        for stadium, stadium_data in (payload.get("programs", {}).get("stadiums") or {}).items():
            for race_no, race in (stadium_data.get("races") or {}).items():
                races[race_key({
                    "date": race.get("date"),
                    "stadium_number": race.get("stadium_number") or stadium,
                    "race_number": race.get("race_number") or race_no,
                })] = race
    return races


def read_snapshots():
    grouped = defaultdict(list)
    for item in iter_snapshot_rows("official"):
        captured = parse_time(item.get("captured_at"))
        if captured:
            grouped[race_key(item)].append((captured, item))
    for values in grouped.values():
        values.sort(key=lambda pair: pair[0])
    return grouped


def complete_normal_snapshot(item):
    boats = item.get("boats") or {}
    if set(boats) != {"1", "2", "3", "4", "5", "6"}:
        return False
    return all(
        str(boat.get("start_timing_flag") or "").upper() == "NORMAL"
        and engine.number(boat.get("start_timing_value")) is not None
        and engine.number(boat.get("course_number")) is not None
        and engine.number(boat.get("exhibition_time")) is not None
        for boat in boats.values()
    )


def tickets(main_text, backup_text):
    main = [x for x in (main_text or "").split(";") if x]
    backup = [x for x in (backup_text or "").split(";") if x]
    combined = main + backup
    if len(main) != 3 or len(backup) != 3 or len(set(combined)) != 6:
        return None
    for ticket in combined:
        parts = ticket.split("-")
        if len(parts) != 3 or len(set(parts)) != 3 or any(p not in "123456" for p in parts):
            return None
    return combined


def summarize(rows, prefix):
    settled = [
        row for row in rows
        if row.get("winning_combination") and row.get("payout_yen") not in (None, "")
    ]
    n = len(settled)
    hits = sum(row.get(f"{prefix}_hit") == "1" for row in settled)
    returned = sum(int(row.get(f"{prefix}_return_yen") or 0) for row in settled)
    stake = n * 600
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 3) if n else None,
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 3) if stake else None,
    }



def read_prediction_snapshots():
    """Read frozen prediction-time rows from the append-only race snapshot stream."""
    grouped = defaultdict(list)
    for item in iter_snapshot_rows("race"):
        captured = parse_time(item.get("captured_at"))
        prediction = item.get("prediction") or {}
        if not captured or tickets(
            prediction.get("main_candidates"), prediction.get("backup_candidates")
        ) is None:
            continue
        grouped[race_key(item)].append((captured, item))
    for values in grouped.values():
        values.sort(key=lambda pair: pair[0])
    return grouped


def select_time_safe_baseline_pair(prediction_rows, official_rows, deadline):
    """Choose the latest frozen baseline that has a later eligible official snapshot.

    prediction_rows contain (captured_at, prediction, source_record) tuples.
    The returned official snapshot is the first complete NORMAL snapshot after
    that baseline, before the deadline, and with at least MINUTES_LEFT remaining.
    """
    eligible = []
    for generated, prediction, source_record in sorted(
        prediction_rows, key=lambda row: row[0]
    ):
        # A frozen race snapshot carries the deadline known at that capture.
        # Use that row-specific value; the argument is only a fallback for CSV rows.
        row_deadline = parse_time(source_record.get("closed_at")) if source_record else None
        if row_deadline is None:
            row_deadline = deadline
        if generated is None or row_deadline is None or generated >= row_deadline:
            continue
        for captured, item in official_rows:
            if captured <= generated or captured >= row_deadline:
                continue
            minutes_left = engine.number(item.get("minutes_left"))
            if minutes_left is None or minutes_left < MINUTES_LEFT:
                continue
            if complete_normal_snapshot(item):
                eligible.append((
                    generated, prediction, source_record,
                    captured, item, minutes_left,
                ))
                break
    return max(eligible, key=lambda row: row[0]) if eligible else None


def baseline_model_race(source_record, race_map, key):
    """Build model inputs as-of the frozen baseline, never from a later preview."""
    if source_record is not None:
        return {
            "racers": source_record.get("racers") or {},
            "preview": source_record.get("preview") or {},
        }
    race = race_map.get(key) or {}
    return {
        "racers": race.get("racers") or {},
        # A current-day API preview may be newer than this CSV fallback baseline.
        "preview": {},
    }


def summarize_timing_windows(rows):
    """Compare paired six-ticket results by snapshot minutes remaining."""
    output = {}
    for lower, upper in ((2, 5), (5, 10), (10, 15), (15, 20)):
        subset = []
        for row in rows:
            try:
                minutes = float(row.get("minutes_left"))
            except (TypeError, ValueError):
                continue
            if lower <= minutes < upper:
                subset.append(row)
        baseline = summarize(subset, "baseline")
        shadow = summarize(subset, "shadow")
        output[f"{lower}-{upper}_minutes"] = {
            "baseline": baseline,
            "late_snapshot_refresh": shadow,
            "paired": baseline["races"] == shadow["races"],
            "hit_rate_delta_percentage_points": round(shadow["hit_rate_percent"] - baseline["hit_rate_percent"], 3) if baseline["races"] else None,
            "roi_delta_percentage_points": round(shadow["roi_percent"] - baseline["roi_percent"], 3) if baseline["races"] else None,
        }
    return output



def latest_rows_by_source(rows):
    """Keep newly time-safe events separate from legacy rows lacking provenance."""
    cohorts = {"current_policy": {}, "legacy_unclassified": {}}
    for row in rows:
        source = str(row.get("baseline_source") or "").strip()
        cohort = "current_policy" if source in {"race_snapshot", "predictions_csv"} else "legacy_unclassified"
        key = race_key(row)
        previous = cohorts[cohort].get(key)
        if previous is None or row.get("snapshot_at", "") > previous.get("snapshot_at", ""):
            cohorts[cohort][key] = row
    return {name: list(values.values()) for name, values in cohorts.items()}


def main():
    predictions = read_csv(PREDICTIONS)
    results = {race_key(row): row for row in read_csv(RESULTS)}
    prediction_map = {}
    for row in predictions:
        generated = parse_time(row.get("generated_at"))
        key = race_key(row)
        if generated and row.get("main_candidates") and row.get("backup_candidates"):
            if key not in prediction_map or generated > prediction_map[key][0]:
                prediction_map[key] = (generated, row)

    race_prediction_snapshots = read_prediction_snapshots()
    race_map = read_races()
    snapshots = read_snapshots()
    history = {}
    for row in read_csv(HISTORY):
        key = (
            race_key(row),
            str(row.get("baseline_generated_at", "")),
        )
        history[key] = row

    new_events = 0
    missing_race_data = 0
    invalid_baseline = 0
    scorer_unavailable = 0
    baseline_keys = set(prediction_map) | set(race_prediction_snapshots)

    for key in baseline_keys:
        official_rows = snapshots.get(key, [])
        race_rows = [
            (generated, item.get("prediction") or {}, item)
            for generated, item in race_prediction_snapshots.get(key, [])
        ]
        pair = None
        if race_rows:
            # Prefer the latest frozen prediction-time snapshot that still has
            # a later complete official preview. Never use a post-preview row.
            # Each frozen row is paired against its own captured deadline.
            pair = select_time_safe_baseline_pair(
                race_rows, official_rows, None
            )

        baseline_source = "race_snapshot"
        if pair is None and key in prediction_map:
            generated, prediction = prediction_map[key]
            deadline = parse_time(prediction.get("closed_at"))
            if deadline is not None:
                pair = select_time_safe_baseline_pair(
                    [(generated, prediction, None)], official_rows, deadline
                )
            baseline_source = "predictions_csv"

        if pair is None:
            continue
        generated, prediction, source_record, snapshot_at, snapshot_item, minutes_left = pair
        event_key = (key, generated.isoformat())
        if event_key in history:
            continue

        baseline_tickets = tickets(
            prediction.get("main_candidates"), prediction.get("backup_candidates")
        )
        if baseline_tickets is None:
            invalid_baseline += 1
            continue

        race = baseline_model_race(source_record, race_map, key)
        if len(race.get("racers") or {}) != 6:
            missing_race_data += 1
            continue

        # Deliberately pass only pre-race fields. Result/payout data never enters inference.
        model_race = engine.race_with_official_beforeinfo(race, snapshot_item)
        shadow = engine.predict_race(model_race)
        if shadow is None:
            scorer_unavailable += 1
            continue
        shadow_main, shadow_backup = shadow[0], shadow[1]
        shadow_tickets = tickets(shadow_main, shadow_backup)
        if shadow_tickets is None:
            raise SystemExit(f"Shadow scorer returned invalid six-ticket set for {key}")

        changed = len(set(baseline_tickets) ^ set(shadow_tickets))
        history[event_key] = {
            "date": key[0],
            "stadium_number": key[1],
            "race_number": key[2],
            "baseline_generated_at": generated.isoformat(),
            "baseline_source": baseline_source,
            "snapshot_at": snapshot_at.isoformat(),
            "minutes_left": round(minutes_left, 2),
            "snapshot_delay_minutes": round((snapshot_at - generated).total_seconds() / 60, 3),
            "baseline_main_candidates": prediction.get("main_candidates", ""),
            "baseline_backup_candidates": prediction.get("backup_candidates", ""),
            "shadow_main_candidates": shadow_main,
            "shadow_backup_candidates": shadow_backup,
            "changed_ticket_count": changed,
            "main_axis_changed": int(
                prediction.get("main_candidates", "").split(";")[0].split("-")[0]
                != shadow_main.split(";")[0].split("-")[0]
            ),
            "winning_combination": "",
            "payout_yen": "",
            "baseline_hit": "",
            "shadow_hit": "",
            "baseline_return_yen": "",
            "shadow_return_yen": "",
            "settled_at": "",
        }
        new_events += 1

    # Settle only after predictions are frozen; result fields are never passed to the scorer.
    for row in history.values():
        result = results.get(race_key(row)) or {}
        winning = str(result.get("winning_combination") or "").strip()
        payout = engine.number(result.get("payout_yen"))
        if not winning or payout is None:
            continue
        base = tickets(row.get("baseline_main_candidates"), row.get("baseline_backup_candidates"))
        shadow = tickets(row.get("shadow_main_candidates"), row.get("shadow_backup_candidates"))
        if base is None or shadow is None:
            raise SystemExit("Stored late-shadow ticket set is malformed")
        row["winning_combination"] = winning
        row["payout_yen"] = int(payout)
        row["baseline_hit"] = str(int(winning in base))
        row["shadow_hit"] = str(int(winning in shadow))
        row["baseline_return_yen"] = int(payout) if winning in base else 0
        row["shadow_return_yen"] = int(payout) if winning in shadow else 0
        row["settled_at"] = str(result.get("settled_at") or "")

    ordered_history = sorted(
        history.values(),
        key=lambda row: (row.get("date", ""), row.get("stadium_number", ""),
                         row.get("race_number", ""), row.get("snapshot_at", "")),
    )
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(ordered_history)

    cohorts = latest_rows_by_source(ordered_history)
    # Only rows with explicit baseline provenance belong in the current-policy
    # headline. Older rows have no source marker and must not be mixed into it.
    latest_rows = cohorts["current_policy"]
    legacy_latest_rows = cohorts["legacy_unclassified"]
    baseline_summary = summarize(latest_rows, "baseline")
    shadow_summary = summarize(latest_rows, "shadow")
    legacy_baseline_summary = summarize(legacy_latest_rows, "baseline")
    legacy_shadow_summary = summarize(legacy_latest_rows, "shadow")
    paired = baseline_summary["races"] == shadow_summary["races"]
    roi_delta = None
    hit_delta = None
    profit_delta = None
    if paired and baseline_summary["races"]:
        roi_delta = round(shadow_summary["roi_percent"] - baseline_summary["roi_percent"], 3)
        hit_delta = round(shadow_summary["hit_rate_percent"] - baseline_summary["hit_rate_percent"], 3)
        profit_delta = shadow_summary["profit_yen"] - baseline_summary["profit_yen"]

    settled_latest = [
        row for row in latest_rows
        if row.get("winning_combination") and row.get("payout_yen") not in (None, "")
    ]
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "live_prediction_model_changed": False,
        "prediction_time_safe": True,
        "minimum_minutes_before_deadline": MINUTES_LEFT,
        "selection_policy": "Latest frozen prediction-time snapshot with a subsequent complete six-boat NORMAL official exhibition-ST/time snapshot before deadline and at least two minutes remaining.",
        "inference_input_policy": "Only racer program fields and preview fields are passed to the existing scorer; the official snapshot overrides course and exhibition time.",
        "official_exhibition_st_used_as_model_feature": False,
        "official_exhibition_st_used_as_snapshot_quality_gate": True,
        "outcomes_used_only_after_shadow_prediction": True,
        "hypothetical_stake": "600 yen per race; six unique tickets x 100 yen; not actual purchases.",
        "counts": {
            "saved_predictions": len(prediction_map),
            "frozen_prediction_snapshot_races": len(race_prediction_snapshots),
            "frozen_prediction_snapshot_rows": sum(len(rows) for rows in race_prediction_snapshots.values()),
            "snapshot_matched_predictions": sum(1 for key in baseline_keys if key in snapshots),
            "historical_shadow_events": len(ordered_history),
            "new_shadow_events_this_run": new_events,
            "unique_races_with_shadow": len(latest_rows),
            "settled_unique_races": len(settled_latest),
            "legacy_unclassified_unique_races_with_shadow": len(legacy_latest_rows),
            "baseline_source_event_counts": {
                source: sum(str(row.get("baseline_source") or "").strip() == source for row in ordered_history)
                for source in ("race_snapshot", "predictions_csv")
            },
            "invalid_baseline_ticket_sets": invalid_baseline,
            "missing_daily_race_data": missing_race_data,
            "shadow_scorer_unavailable": scorer_unavailable,
        },
        "timing_window_comparison": summarize_timing_windows(settled_latest),
        "latest_shadow_per_race": {
            "baseline": baseline_summary,
            "late_snapshot_refresh": shadow_summary,
            "paired": paired,
            "roi_delta_percentage_points": roi_delta,
            "hit_rate_delta_percentage_points": hit_delta,
            "profit_delta_yen": profit_delta,
            "tickets_changed_races": sum(
                row.get("baseline_main_candidates") != row.get("shadow_main_candidates")
                or row.get("baseline_backup_candidates") != row.get("shadow_backup_candidates")
                for row in latest_rows
            ),
            "main_axis_changed_races": sum(int(row.get("main_axis_changed") or 0) for row in latest_rows),
        },
        "legacy_unclassified_shadow_per_race": {
            "baseline": legacy_baseline_summary,
            "late_snapshot_refresh": legacy_shadow_summary,
            "paired": legacy_baseline_summary["races"] == legacy_shadow_summary["races"],
            "note": "Historical rows without baseline_source are reported separately and excluded from the current-policy headline.",
        },
        "limitations": [
            "This is a replayed shadow refresh, not a record of a real-time wager.",
            "The current scorer uses official exhibition time and course; exhibition ST is only a completeness gate, not a model feature.",
            "Frozen prediction-time race snapshots are preferred; predictions.csv is used only as a time-safe fallback.",
            "Historical rows without baseline_source are excluded from the current-policy headline and reported separately.",
            "Small and changing samples are descriptive only; no deployment or profitability claim is made.",
        ],
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], ensure_ascii=False))
    print(json.dumps(report["latest_shadow_per_race"], ensure_ascii=False))


if __name__ == "__main__":
    main()
