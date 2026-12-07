#!/usr/bin/env python3
"""Research-only late official-preview refresh shadow.

For each saved prediction, use the first subsequent complete official snapshot
captured with 12 to 20 minutes remaining before the deadline. Re-run the
existing scorer on a minimal pre-race input (program racers + preview only),
then compare it with the saved prediction. Results are evaluation labels only.
"""
import csv
import json
import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import main as engine

DATA = Path("data")
PREDICTIONS = DATA / "predictions.csv"
RESULTS = DATA / "race_results.csv"
SNAPSHOTS = DATA / "official_beforeinfo_snapshots.jsonl"
HISTORY = DATA / "official_beforeinfo_12_20_shadow_history.csv"
REPORT = DATA / "official_beforeinfo_12_20_shadow.json"
MINUTES_LEFT = 12.0
START_DATE = "2026-12-08"  # Freeze the forward test from the first day after the historical exploration.
JST = timezone(timedelta(hours=9))

FIELDS = [
    "date", "stadium_number", "race_number",
    "baseline_generated_at", "snapshot_at", "minutes_left",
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
    if not SNAPSHOTS.exists():
        return grouped
    with SNAPSHOTS.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                item = json.loads(line)
                captured = parse_time(item.get("captured_at"))
                if captured:
                    grouped[race_key(item)].append((captured, item))
            except (json.JSONDecodeError, TypeError):
                continue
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
        and engine.number(boat.get("exhibition_time")) is not None
        and engine.number(boat.get("course_number")) is not None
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


def main():
    predictions = read_csv(PREDICTIONS)
    results = {race_key(row): row for row in read_csv(RESULTS)}
    # Keep every prediction version. The latest version at the time of the
    # qualifying snapshot is the valid baseline; a later prediction must not
    # erase an earlier prediction/snapshot pair when this job runs late.
    prediction_map = defaultdict(list)

    # predictions.csv is overwritten by each live run. Rebuild the full
    # prediction timeline from the append-only race_snapshots.jsonl so a
    # later live run cannot erase the baseline that existed at snapshot time.
    prediction_snapshots = DATA / "race_snapshots.jsonl"
    if prediction_snapshots.exists():
        with prediction_snapshots.open(encoding="utf-8") as stream:
            for line in stream:
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    continue
                key = race_key(item)
                captured = parse_time(item.get("captured_at"))
                saved = item.get("prediction") or {}
                if (key[0] >= START_DATE and captured
                        and saved.get("main_candidates") and saved.get("backup_candidates")):
                    version = {
                        "closed_at": item.get("closed_at", ""),
                        "main_candidates": saved.get("main_candidates", ""),
                        "backup_candidates": saved.get("backup_candidates", ""),
                    }
                    prediction_map[key].append((captured, version))

    # Keep predictions.csv as a fallback for races without archived snapshots.
    for row in predictions:
        generated = parse_time(row.get("generated_at"))
        key = race_key(row)
        if (key[0] >= START_DATE and generated
                and row.get("main_candidates") and row.get("backup_candidates")):
            prediction_map[key].append((generated, row))

    for key, values in prediction_map.items():
        # De-duplicate identical snapshots but retain distinct prediction versions.
        unique = {}
        for captured, row in values:
            signature = (
                captured.isoformat(),
                row.get("main_candidates"),
                row.get("backup_candidates"),
            )
            unique[signature] = (captured, row)
        prediction_map[key] = sorted(unique.values(), key=lambda pair: pair[0])

    race_map = read_races()
    snapshots = read_snapshots()
    history = {}
    for row in read_csv(HISTORY):
        # Discard any exploratory/backfilled rows from before the frozen forward-test start.
        if race_key(row)[0] < START_DATE:
            continue
        key = (
            race_key(row),
            str(row.get("baseline_generated_at", "")),
        )
        history[key] = row

    # One frozen event per race: first complete qualifying snapshot after a
    # saved prediction, paired with the newest prediction available at capture time.
    already_recorded_races = {event_key[0] for event_key in history}
    new_events = 0
    missing_race_data = 0
    invalid_baseline = 0
    scorer_unavailable = 0
    for key, race_predictions in prediction_map.items():
        if key in already_recorded_races:
            continue
        deadline = next(
            (parse_time(row.get("closed_at")) for _, row in reversed(race_predictions)
             if parse_time(row.get("closed_at")) is not None),
            None,
        )
        if deadline is None:
            continue
        selected_pair = None
        for captured, item in snapshots.get(key, []):
            if captured >= deadline:
                continue
            minutes_left = engine.number(item.get("minutes_left"))
            if minutes_left is None or not (12.0 <= minutes_left <= 20.0):
                continue
            if not complete_normal_snapshot(item):
                continue
            prior_predictions = [(generated, row) for generated, row in race_predictions if generated < captured]
            if not prior_predictions:
                continue
            generated, prediction = prior_predictions[-1]
            baseline_tickets = tickets(
                prediction.get("main_candidates"), prediction.get("backup_candidates")
            )
            if baseline_tickets is None:
                invalid_baseline += 1
                continue
            selected_pair = (generated, prediction, captured, item, minutes_left, baseline_tickets)
            break
        if selected_pair is None:
            continue
        generated, prediction, captured, snapshot, minutes_left, baseline_tickets = selected_pair
        race = race_map.get(key)
        if not race or len(race.get("racers") or {}) != 6:
            missing_race_data += 1
            continue

        # Deliberately pass only pre-race fields. Result/payout data never enters inference.
        model_race = {
            "racers": race.get("racers") or {},
            "preview": race.get("preview") or {},
        }
        model_race = engine.race_with_official_beforeinfo(model_race, snapshot)
        shadow = engine.predict_race(model_race)
        if shadow is None:
            scorer_unavailable += 1
            continue
        shadow_main, shadow_backup = shadow[0], shadow[1]
        shadow_tickets = tickets(shadow_main, shadow_backup)
        if shadow_tickets is None:
            raise SystemExit(f"Shadow scorer returned invalid six-ticket set for {key}")

        event_key = (key, generated.isoformat())
        changed = len(set(baseline_tickets) ^ set(shadow_tickets))
        history[event_key] = {
            "date": key[0],
            "stadium_number": key[1],
            "race_number": key[2],
            "baseline_generated_at": generated.isoformat(),
            "snapshot_at": captured.isoformat(),
            "minutes_left": round(minutes_left, 2),
            "snapshot_delay_minutes": round((captured - generated).total_seconds() / 60, 3),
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
        already_recorded_races.add(key)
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

    latest_by_race = {}
    for row in ordered_history:
        key = race_key(row)
        if key not in latest_by_race or row.get("snapshot_at", "") > latest_by_race[key].get("snapshot_at", ""):
            latest_by_race[key] = row
    latest_rows = list(latest_by_race.values())
    baseline_summary = summarize(latest_rows, "baseline")
    shadow_summary = summarize(latest_rows, "shadow")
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
        "forward_test_start_date": START_DATE,
        "minimum_minutes_before_deadline": MINUTES_LEFT,
        "maximum_minutes_before_deadline": 20.0,
        "selection_policy": "First complete six-boat NORMAL exhibition-ST/time snapshot captured after the saved prediction, with 12 to 20 minutes remaining before deadline.",
        "inference_input_policy": "Only racer program fields and preview fields are passed to the existing scorer; the official snapshot overrides course and exhibition time.",
        "official_exhibition_st_used_as_model_feature": False,
        "official_exhibition_st_used_as_snapshot_quality_gate": True,
        "outcomes_used_only_after_shadow_prediction": True,
        "hypothetical_stake": "600 yen per race; six unique tickets x 100 yen; not actual purchases.",
        "counts": {
            "saved_predictions": len(prediction_map),
            "snapshot_matched_predictions": sum(1 for key in prediction_map if key in snapshots),
            "historical_shadow_events": len(ordered_history),
            "new_shadow_events_this_run": new_events,
            "unique_races_with_shadow": len(latest_rows),
            "settled_unique_races": len(settled_latest),
            "invalid_baseline_ticket_sets": invalid_baseline,
            "missing_daily_race_data": missing_race_data,
            "shadow_scorer_unavailable": scorer_unavailable,
        },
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
        "limitations": [
            "This is a frozen shadow refresh evaluated only when the first complete official snapshot arrives 12 to 20 minutes before deadline.",
            "This is not a record of a real-time wager.",
            "The current scorer uses official exhibition time and course; exhibition ST is only a completeness gate, not a model feature.",
            "Latest shadow event per race is used in the headline comparison to avoid counting repeated snapshots as separate races.",
            "Small and changing samples are descriptive only; no deployment or profitability claim is made.",
        ],
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], ensure_ascii=False))
    print(json.dumps(report["latest_shadow_per_race"], ensure_ascii=False))


if __name__ == "__main__":
    main()
