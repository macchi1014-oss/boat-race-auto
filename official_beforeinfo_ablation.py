#!/usr/bin/env python3
"""Research-only ablation of official exhibition time and course information.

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
from snapshot_storage import iter_snapshot_rows
from official_beforeinfo_12_20_shadow import (
    START_DATE, PREDICTIONS, RESULTS, SNAPSHOTS, race_key, read_csv,
    read_races, read_snapshots, parse_time, complete_normal_snapshot, tickets,
)

DATA = Path("data")
PREDICTION_SNAPSHOTS = DATA / "race_snapshots.jsonl"
HISTORY = DATA / "official_beforeinfo_ablation_history.csv"
REPORT = DATA / "official_beforeinfo_ablation.json"
JST = timezone(timedelta(hours=9))
VARIANTS = ("baseline", "recomputed_control", "exhibition_only", "course_only", "both")
FIELDS = [
    "date", "stadium_number", "race_number", "baseline_generated_at",
    "snapshot_at", "minutes_left", "baseline_main", "baseline_backup",
    "recomputed_control_main", "recomputed_control_backup",
    "exhibition_only_main", "exhibition_only_backup",
    "course_only_main", "course_only_backup", "both_main", "both_backup",
    "winning_combination", "payout_yen",
]
for name in VARIANTS:
    FIELDS.extend((f"{name}_hit", f"{name}_return_yen"))


def summarize(rows, variant):
    settled = [r for r in rows if r.get("winning_combination") and r.get("payout_yen") not in ("", None) and r.get(f"{variant}_main") and r.get(f"{variant}_backup")]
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
    # Strip both target fields from the reconstructed race first. Otherwise
    # preview data may already contain exhibition_time/course_number and leak
    # into the nominal no-official-fields control condition.
    model_race = {
        "racers": race.get("racers") or {},
        "preview": dict(race.get("preview") or {}),
    }
    clean_preview = dict(model_race["preview"])
    clean_racers = {}
    for lane, boat in (clean_preview.get("racers") or {}).items():
        clean_boat = dict(boat or {})
        clean_boat.pop("exhibition_time", None)
        clean_boat.pop("course_number", None)
        clean_racers[str(lane)] = clean_boat
    clean_preview["racers"] = clean_racers
    model_race["preview"] = clean_preview
    refreshed = engine.race_with_official_beforeinfo(model_race, filtered)
    result = engine.predict_race(refreshed)
    if result is None:
        return None
    main, backup = result[0], result[1]
    if tickets(main, backup) is None:
        raise ValueError("Ablation scorer returned an invalid six-ticket set")
    return main, backup


def recompute_variants(race, snapshot):
    """Rebuild every ablation arm from the same clean race and exact snapshot."""
    specifications = (
        ("recomputed_control", ()),
        ("exhibition_only", ("exhibition_time",)),
        ("course_only", ("course_number",)),
        ("both", ("course_number", "exhibition_time")),
    )
    output = {}
    for variant, fields in specifications:
        picks = variant_picks(race, snapshot, fields)
        if picks is None:
            return None
        output[variant] = picks
    return output


def main():
    predictions = read_csv(PREDICTIONS)
    results = {race_key(r): r for r in read_csv(RESULTS)}
    prediction_map = defaultdict(list)

    # predictions.csv is overwritten by each live run, so it cannot preserve
    # the prediction that existed before a later official snapshot. Rebuild
    # the timeline from the append-only race_snapshots.jsonl first.
    for item in iter_snapshot_rows("race"):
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
            if left is None or not 12.0 <= left <= 20.0 or not complete_normal_snapshot(snapshot):
                continue
            prior = [(t, r) for t, r in versions if t < captured]
            if prior:
                selected = (captured, snapshot, left, *prior[-1])
                break
        if selected is None:
            continue
        captured, snapshot, left, generated, prediction = selected
        baseline = tickets(prediction.get("main_candidates"), prediction.get("backup_candidates"))
        if baseline is None:
            continue
        race = race_map.get(key)
        if not race or len(race.get("racers") or {}) != 6:
            missing_races += 1
            continue
        picks = recompute_variants(race, snapshot)
        if picks is None:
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
        history[key] = row
        new_events += 1

    # Recompute ALL four arms for every historical row. Earlier versions only
    # backfilled the control, leaving treatment picks generated from preview data
    # that could already contain official fields. Mixing those generations would
    # invalidate the paired comparison even if the new control were clean.
    variants_recomputed = 0
    variant_recompute_unavailable = 0
    for row in history.values():
        key = race_key(row)
        race = race_map.get(key)
        snapshot_time = parse_time(row.get("snapshot_at"))
        snapshot = None
        if snapshot_time is not None:
            for candidate_time, candidate in snapshots.get(key, []):
                if candidate_time == snapshot_time:
                    snapshot = candidate
                    break
        picks = recompute_variants(race, snapshot) if race and snapshot is not None else None
        if picks is None:
            variant_recompute_unavailable += 1
            for variant in ("recomputed_control", "exhibition_only", "course_only", "both"):
                row[f"{variant}_main"] = ""
                row[f"{variant}_backup"] = ""
                row[f"{variant}_hit"] = ""
                row[f"{variant}_return_yen"] = ""
            continue
        for variant, (main, backup) in picks.items():
            row[f"{variant}_main"] = main
            row[f"{variant}_backup"] = backup
        variants_recomputed += 1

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
                if variant != "baseline":
                    row[f"{variant}_hit"] = ""
                    row[f"{variant}_return_yen"] = ""
                    continue
                raise SystemExit(f"Malformed stored ticket set: {variant}")
            hit = winning in picks
            row[f"{variant}_hit"] = str(int(hit))
            row[f"{variant}_return_yen"] = int(payout) if hit else 0

    ordered = sorted(history.values(), key=lambda r: (r["date"], r["stadium_number"], r["race_number"]))
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(ordered)

    settled = [r for r in ordered if r.get("winning_combination") and r.get("payout_yen") not in ("", None)]
    summaries = {v: summarize(ordered, v) for v in VARIANTS}
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "prediction_time_safe": True,
        "forward_test_start_date": START_DATE,
        "window_minutes_before_deadline": [12.0, 20.0],
        "same_race_same_snapshot_paired": True,
        "variants": {
            "baseline": "Saved live prediction before the selected official snapshot; descriptive comparator only.",
            "recomputed_control": "Fresh prediction recomputed from the same race data and exact snapshot, with no official fields injected.",
            "exhibition_only": "Same recomputation as control, with official exhibition time injected.",
            "course_only": "Same recomputation as control, with official course number injected.",
            "both": "Same recomputation as control, with official exhibition time and course number injected.",
        },
        "counts": {
            "saved_prediction_races": len(prediction_map),
            "unique_ablation_races": len(ordered),
            "new_events_this_run": new_events,
            "settled_races": len(settled),
            "missing_daily_race_data": missing_races,
            "scorer_unavailable": scorer_unavailable,
            "all_variants_recomputed": variants_recomputed,
            "variant_recompute_unavailable": variant_recompute_unavailable,
            "paired_variant_coverage": sum(all(bool(r.get(f"{v}_main") and r.get(f"{v}_backup")) for v in ("recomputed_control", "exhibition_only", "course_only", "both")) for r in ordered),
        },
        "summary": summaries,
        "limitations": [
            "Causal feature comparisons must use recomputed_control versus the three treatments; saved baseline is reported separately because its original input path may differ.",
            "The recomputed control and all three treatments use the same reconstructed race and exact official snapshot.",
            "The current live scorer does not include course_number in its metrics; course-only and both are therefore expected to match control and exhibition-only respectively until a research-only course-aware scorer is implemented.",
            "All variants use six distinct trifecta tickets at a hypothetical 600 yen per race.",
            "This is a research comparison, not a real wager or proof of future profitability.",
            "Official exhibition start timing is not used as a model feature.",
        ],
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], ensure_ascii=False))
    print(json.dumps(report["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
