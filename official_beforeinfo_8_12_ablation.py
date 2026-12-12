#!/usr/bin/env python3
"""Research-only 8-12 minute ablation of official exhibition time and course information.

Four paired conditions are evaluated on the same frozen race/snapshot:
saved live baseline, exhibition-time-only, course-only, and both fields.
No result or payout is passed to the predictor. This script never changes live picks.
"""
import csv
import json
import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import main as engine
from official_beforeinfo_12_20_shadow import (
    PREDICTIONS, RESULTS, SNAPSHOTS, race_key, read_csv,
    read_races, read_snapshots, parse_time, complete_normal_snapshot, tickets,
)

DATA = Path("data")
START_DATE = "2026-12-04"  # Exploratory replay only; reserve dates after this window for a fresh forward test.
PREDICTION_SNAPSHOTS = DATA / "race_snapshots.jsonl"
HISTORY = DATA / "official_beforeinfo_8_12_ablation_history.csv"
REPORT = DATA / "official_beforeinfo_8_12_ablation.json"
JST = timezone(timedelta(hours=9))
VARIANTS = ("baseline", "exhibition_only", "course_only", "both")
WEIGHTS = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0)
WEIGHT_LABELS = {0.0: "w0", 0.5: "w0_5", 1.0: "w1", 1.5: "w1_5", 2.0: "w2", 3.0: "w3"}
FIELDS = [
    "date", "stadium_number", "race_number", "baseline_generated_at",
    "snapshot_at", "minutes_left", "baseline_main", "baseline_backup",
    "exhibition_only_main", "exhibition_only_backup",
    "course_only_main", "course_only_backup", "both_main", "both_backup",
    "winning_combination", "payout_yen",
]
for name in VARIANTS:
    FIELDS.extend((f"{name}_hit", f"{name}_return_yen"))
for label in WEIGHT_LABELS.values():
    FIELDS.extend((f"exhibition_{label}_main", f"exhibition_{label}_backup", f"exhibition_{label}_hit", f"exhibition_{label}_return_yen"))


def summarize(rows, variant):
    settled = [r for r in rows if r.get("winning_combination") and r.get("payout_yen") not in ("", None)]
    n = len(settled)
    hits = sum(r.get(f"{variant}_hit") == "1" for r in settled)
    returned = sum(int(r.get(f"{variant}_return_yen") or 0) for r in settled)
    stake = n * 600
    return {
        "races": n, "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 3) if n else None,
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 3) if stake else None,
    }


def variant_picks(race, snapshot, fields):
    # Construct a fresh snapshot containing only the requested official fields.
    filtered = {"boats": {}}
    for lane, boat in (snapshot.get("boats") or {}).items():
        filtered["boats"][str(lane)] = {field: boat.get(field) for field in fields}
    model_race = {
        "racers": race.get("racers") or {},
        "preview": race.get("preview") or {},
    }
    refreshed = engine.race_with_official_beforeinfo(model_race, filtered)
    result = engine.predict_race(refreshed)
    if result is None:
        return None
    main, backup = result[0], result[1]
    if tickets(main, backup) is None:
        raise ValueError("Ablation scorer returned an invalid six-ticket set")
    return main, backup


def weighted_exhibition_picks(race, snapshot, exhibition_weight):
    # Keep every other score weight unchanged; vary only official exhibition-time weight.
    filtered = {"boats": {}}
    for lane, boat in (snapshot.get("boats") or {}).items():
        filtered["boats"][str(lane)] = {"exhibition_time": boat.get("exhibition_time")}
    model_race = engine.race_with_official_beforeinfo(race, filtered)
    original_rank_scores = engine.rank_scores

    def adjusted_rank_scores(boats, field, higher, weight):
        if field == "exhibition_time":
            weight = exhibition_weight
        return original_rank_scores(boats, field, higher, weight)

    engine.rank_scores = adjusted_rank_scores
    try:
        result = engine.predict_race(model_race)
    finally:
        engine.rank_scores = original_rank_scores
    if result is None:
        return None
    main, backup = result[0], result[1]
    if tickets(main, backup) is None:
        raise ValueError("Weighted exhibition scorer returned an invalid six-ticket set")
    return main, backup


def main():
    predictions = read_csv(PREDICTIONS)
    results = {race_key(r): r for r in read_csv(RESULTS)}
    prediction_map = defaultdict(list)

    # predictions.csv is overwritten by each live run, so it cannot preserve
    # the prediction that existed before a later official snapshot. Rebuild
    # the timeline from the append-only race_snapshots.jsonl first.
    if PREDICTION_SNAPSHOTS.exists():
        with PREDICTION_SNAPSHOTS.open(encoding="utf-8") as stream:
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
                        # Preserve the exact pre-snapshot inputs. Daily JSON files are
                        # later refreshed with official data and would leak future info.
                        "racers": item.get("racers") or {},
                        "preview": item.get("preview") or {},
                    }
                    prediction_map[key].append((captured, version))

    # Keep the current CSV row as a fallback for races without an archived
    # prediction snapshot. Its own generated_at is the availability time.
    for row in predictions:
        key = race_key(row)
        generated = parse_time(row.get("generated_at"))
        if (key[0] >= START_DATE and generated
                and row.get("main_candidates") and row.get("backup_candidates")):
            prediction_map[key].append((generated, row))

    for key, values in prediction_map.items():
        # De-duplicate repeated snapshots without discarding distinct versions.
        unique = {}
        for captured, row in values:
            signature = (captured.isoformat(), row.get("main_candidates"), row.get("backup_candidates"))
            unique[signature] = (captured, row)
        prediction_map[key] = sorted(unique.values(), key=lambda x: x[0])

    race_map = read_races()
    snapshots = read_snapshots()
    history = {race_key(r): r for r in read_csv(HISTORY) if race_key(r)[0] >= START_DATE}
    new_events = 0
    missing_races = 0
    scorer_unavailable = 0

    for key, versions in prediction_map.items():
        if key in history:
            continue
        deadline = next((parse_time(r.get("closed_at")) for _, r in reversed(versions)
                         if parse_time(r.get("closed_at")) is not None), None)
        if deadline is None:
            continue
        selected = None
        for captured, snapshot in snapshots.get(key, []):
            if captured >= deadline:
                continue
            left = engine.number(snapshot.get("minutes_left"))
            if left is None or not 8.0 <= left < 12.0 or not complete_normal_snapshot(snapshot):
                continue
            # Only pair with an archived prediction snapshot that also
            # contains the exact racers/preview used at prediction time.
            # The mutable predictions.csv fallback has no input snapshot and
            # must not be paired with a later-updated daily JSON.
            prior = [
                (t, r) for t, r in versions
                if t < captured
                and len(r.get("racers") or {}) == 6
                and isinstance(r.get("preview"), dict)
            ]
            if prior:
                selected = (captured, snapshot, left, *prior[-1])
                break
        if selected is None:
            continue
        captured, snapshot, left, generated, prediction = selected
        baseline = tickets(prediction.get("main_candidates"), prediction.get("backup_candidates"))
        if baseline is None:
            continue
        latest_race = race_map.get(key) or {}
        # Reconstruct from the last archived prediction snapshot before the
        # official snapshot, not from the daily JSON (which may be updated later).
        race = {
            "racers": prediction.get("racers") or latest_race.get("racers") or {},
            "preview": prediction.get("preview") or latest_race.get("preview") or {},
        }
        if len(race.get("racers") or {}) != 6:
            missing_races += 1
            continue
        picks = {}
        for variant, fields in (
            ("exhibition_only", ("exhibition_time",)),
            ("course_only", ("course_number",)),
            ("both", ("course_number", "exhibition_time")),
        ):
            try:
                picks[variant] = variant_picks(race, snapshot, fields)
            except ValueError:
                raise
            if picks[variant] is None:
                scorer_unavailable += 1
                break
        if len(picks) != 3:
            continue
        weight_picks = {}
        for weight in WEIGHTS:
            label = WEIGHT_LABELS[weight]
            # Zero is the no-official-exhibition control. Reuse the course-only
            # replay, which leaves exhibition_time at its archived pre-snapshot value.
            weight_picks[label] = (
                picks["course_only"] if weight == 0.0
                else weighted_exhibition_picks(race, snapshot, weight)
            )
        if any(value is None for value in weight_picks.values()):
            scorer_unavailable += 1
            continue
        row = {
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "baseline_generated_at": generated.isoformat(),
            "snapshot_at": captured.isoformat(), "minutes_left": round(left, 2),
            "baseline_main": prediction.get("main_candidates", ""),
            "baseline_backup": prediction.get("backup_candidates", ""),
            "winning_combination": "", "payout_yen": "",
        }
        for variant, (main, backup) in picks.items():
            row[f"{variant}_main"] = main
            row[f"{variant}_backup"] = backup
        for variant in VARIANTS:
            row[f"{variant}_hit"] = ""
            row[f"{variant}_return_yen"] = ""
        for label, (main, backup) in weight_picks.items():
            row[f"exhibition_{label}_main"] = main
            row[f"exhibition_{label}_backup"] = backup
            row[f"exhibition_{label}_hit"] = ""
            row[f"exhibition_{label}_return_yen"] = ""
        history[key] = row
        new_events += 1

    for row in history.values():
        result = results.get(race_key(row)) or {}
        winning = str(result.get("winning_combination") or "").strip()
        payout = engine.number(result.get("payout_yen"))
        if not winning or payout is None:
            continue
        row["winning_combination"] = winning
        row["payout_yen"] = int(payout)
        for variant in VARIANTS:
            picks = tickets(row.get(f"{variant}_main"), row.get(f"{variant}_backup"))
            if picks is None:
                raise SystemExit(f"Malformed stored ticket set: {variant}")
            hit = winning in picks
            row[f"{variant}_hit"] = str(int(hit))
            row[f"{variant}_return_yen"] = int(payout) if hit else 0
        for label in WEIGHT_LABELS.values():
            picks = tickets(row.get(f"exhibition_{label}_main"), row.get(f"exhibition_{label}_backup"))
            if picks is None:
                raise SystemExit(f"Malformed stored ticket set: exhibition_{label}")
            hit = winning in picks
            row[f"exhibition_{label}_hit"] = str(int(hit))
            row[f"exhibition_{label}_return_yen"] = int(payout) if hit else 0

    ordered = sorted(history.values(), key=lambda r: (r["date"], r["stadium_number"], r["race_number"]))
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(ordered)

    settled = [r for r in ordered if r.get("winning_combination") and r.get("payout_yen") not in ("", None)]
    summaries = {v: summarize(ordered, v) for v in VARIANTS}
    weight_summaries = {
        label: summarize(
            [{
                "winning_combination": r.get("winning_combination"),
                "payout_yen": r.get("payout_yen"),
                f"{label}_hit": r.get(f"exhibition_{label}_hit"),
                f"{label}_return_yen": r.get(f"exhibition_{label}_return_yen"),
            } for r in ordered],
            label,
        )
        for label in WEIGHT_LABELS.values()
    }
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "prediction_time_safe": True,
        "forward_test_start_date": START_DATE,
        "window_minutes_before_deadline": [8.0, 12.0],
        "window_upper_bound_exclusive": True,
        "exploratory_not_forward_test": True,
        "same_race_same_snapshot_paired": True,
        "variants": {
            "baseline": "Saved prediction before the selected official snapshot.",
            "exhibition_only": "Official exhibition time only; course remains at saved preview value.",
            "course_only": "Official course number only; exhibition time remains at saved preview value.",
            "both": "Official exhibition time and course number.",
        },
        "counts": {
            "saved_prediction_races": len(prediction_map),
            "unique_ablation_races": len(ordered),
            "new_events_this_run": new_events,
            "settled_races": len(settled),
            "missing_daily_race_data": missing_races,
            "scorer_unavailable": scorer_unavailable,
        },
        "summary": summaries,
        "exhibition_weight_sensitivity": {
            "weights": {label: weight for weight, label in WEIGHT_LABELS.items()},
            "results": weight_summaries,
            "note": "Only the official exhibition_time metric weight is changed; other scorer weights remain unchanged.",
        },
        "limitations": [
            "The saved live prediction is the baseline; three ablations are rescored from the same pre-race program and snapshot.",
            "All four conditions use six distinct trifecta tickets at a hypothetical 600 yen per race.",
            "This is a research comparison, not a real wager or proof of future profitability.",
            "Official exhibition start timing is not used as a model feature.",
        ],
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], ensure_ascii=False))
    print(json.dumps(report["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
