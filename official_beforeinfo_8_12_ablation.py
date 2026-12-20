#!/usr/bin/env python3
"""Research-only ablation of official exhibition time and course information.

CI runner: dedicated 8-12 minute research workflow.

Four paired conditions are evaluated on the same frozen race/snapshot:
saved live baseline, exhibition-time-only, course-only, and both fields.
No result or payout is passed to the predictor. This script never changes live picks.
"""
import csv
import hashlib
import inspect
import json
import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import main as engine
from snapshot_storage import iter_snapshot_rows
from official_beforeinfo_12_20_shadow import (
    PREDICTIONS, RESULTS, SNAPSHOTS, race_key, read_csv,
    read_races, read_snapshots, parse_time, complete_normal_snapshot, tickets,
)

# Frozen prospective window: do not tune against earlier exploratory dates.
START_DATE = "2026-12-08"  # Frozen forward-test start; excludes the exploratory selection period.


DATA = Path("data")
PREDICTION_SNAPSHOTS = DATA / "race_snapshots.jsonl"
# Version 2 is deliberately separate: the previous report used latest daily
# race JSON rather than the exact input saved with the baseline prediction.
HISTORY = DATA / "official_beforeinfo_8_12_ablation_v2_history.csv"
REPORT = DATA / "official_beforeinfo_8_12_ablation_v2.json"
JST = timezone(timedelta(hours=9))
VARIANTS = ("baseline", "exhibition_only", "course_only", "both", "exhibition_weight_1", "exhibition_weight_3", "exhibition_weight_4", "adaptive_lane1_weight")
FIELDS = [
    "date", "stadium_number", "race_number", "baseline_generated_at",
    "prediction_input_captured_at", "snapshot_at", "minutes_left", "baseline_main", "baseline_backup",
    "exhibition_only_main", "exhibition_only_backup",
    "course_only_main", "course_only_backup", "both_main", "both_backup",
    "winning_combination", "payout_yen",
]
for name in VARIANTS:
    if name.startswith("exhibition_weight_") or name == "adaptive_lane1_weight":
        FIELDS.extend((f"{name}_main", f"{name}_backup"))
    FIELDS.extend((f"{name}_hit", f"{name}_return_yen"))
for lane in range(1, 7):
    FIELDS.extend((f"baseline_exhibition_{lane}", f"official_exhibition_{lane}", f"official_course_{lane}"))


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


def variant_picks(prediction_input, snapshot, fields, exhibition_weight=2):
    # Start from the exact racers/preview archived alongside the baseline
    # prediction, not the latest daily JSON (which may contain later updates).
    filtered = {"boats": {}}
    for lane, boat in (snapshot.get("boats") or {}).items():
        filtered["boats"][str(lane)] = {field: boat.get(field) for field in fields}
    preview = dict(prediction_input.get("preview") or {})
    preview["racers"] = {
        str(lane): dict(boat or {})
        for lane, boat in (preview.get("racers") or {}).items()
    }
    model_race = {
        "racers": prediction_input.get("racers") or {},
        "preview": preview,
    }
    refreshed = engine.race_with_official_beforeinfo(model_race, filtered)
    result = engine.predict_race(refreshed, exhibition_weight=exhibition_weight)
    if result is None:
        return None
    main, backup = result[0], result[1]
    if tickets(main, backup) is None:
        raise ValueError("Ablation scorer returned an invalid six-ticket set")
    return main, backup



def paired_diagnostics(rows):
    """Explain paired wins/losses and payout sensitivity without tuning picks."""
    settled = [
        r for r in rows
        if r.get("winning_combination")
        and r.get("payout_yen") not in ("", None)
    ]
    pairs = {}
    for left, right in (
        ("baseline", "exhibition_only"),
        ("baseline", "both"),
        ("exhibition_only", "both"),
    ):
        left_only = [r for r in settled if r.get(f"{left}_hit") == "1" and r.get(f"{right}_hit") != "1"]
        right_only = [r for r in settled if r.get(f"{right}_hit") == "1" and r.get(f"{left}_hit") != "1"]
        shared = [r for r in settled if r.get(f"{left}_hit") == "1" and r.get(f"{right}_hit") == "1"]
        neither = [r for r in settled if r.get(f"{left}_hit") != "1" and r.get(f"{right}_hit") != "1"]
        pairs[f"{left}_vs_{right}"] = {
            "left_only_hits": len(left_only),
            "right_only_hits": len(right_only),
            "shared_hits": len(shared),
            "neither": len(neither),
            "left_only_return_yen": sum(int(r.get("payout_yen") or 0) for r in left_only),
            "right_only_return_yen": sum(int(r.get("payout_yen") or 0) for r in right_only),
            "left_only_races": [
                f'{r["date"]}-{r["stadium_number"]}-{r["race_number"]}'
                for r in left_only
            ],
            "right_only_races": [
                f'{r["date"]}-{r["stadium_number"]}-{r["race_number"]}'
                for r in right_only
            ],
        }
    sensitivity = {}
    for cap in (5000, 10000):
        subset = [r for r in settled if int(r.get("payout_yen") or 0) <= cap]
        sensitivity[str(cap)] = {
            "races": len(subset),
            "variants": {v: summarize(subset, v) for v in VARIANTS},
        }
    return {"paired_hit_comparison": pairs, "payout_cap_sensitivity": sensitivity}

def main():
    results = {race_key(r): r for r in read_csv(RESULTS)}
    prediction_map = defaultdict(list)

    # Use only append-only snapshots that contain the exact prediction-time
    # input. CSV fallback is intentionally disabled: it has no archived input.
    for item in iter_snapshot_rows("race"):
        key = race_key(item)
        captured = parse_time(item.get("captured_at"))
        saved = item.get("prediction") or {}
        if (key[0] >= START_DATE and captured
                and len(item.get("racers") or {}) == 6
                and saved.get("main_candidates") and saved.get("backup_candidates")):
            version = {
                "closed_at": item.get("closed_at", ""),
                "main_candidates": saved.get("main_candidates", ""),
                "backup_candidates": saved.get("backup_candidates", ""),
            }
            prediction_map[key].append((captured, version, item))

    for key, values in prediction_map.items():
        unique = {}
        for captured, row, prediction_input in values:
            signature = (captured.isoformat(), row.get("main_candidates"), row.get("backup_candidates"))
            unique[signature] = (captured, row, prediction_input)
        prediction_map[key] = sorted(unique.values(), key=lambda x: x[0])

    snapshots = read_snapshots()
    # Rebuild from source snapshots every run. Never retain rows produced by an
    # older scorer/script version in the paired comparison.
    history = {}
    new_events = 0
    missing_races = 0
    scorer_unavailable = 0
    selected_model_overlay_diff = 0
    overlay_examples = []

    for key, versions in prediction_map.items():
        if key in history and all(
                history[key].get(f"official_exhibition_{lane}") not in ("", None)
                for lane in range(1, 7)
        ) and all(history[key].get(f"exhibition_weight_{weight}_main") for weight in (1, 3, 4)) and history[key].get("adaptive_lane1_weight_main"):
            continue
        deadline = next((parse_time(r.get("closed_at")) for _, r, _ in reversed(versions)
                         if parse_time(r.get("closed_at")) is not None), None)
        if deadline is None:
            continue
        selected = None
        for captured, snapshot in snapshots.get(key, []):
            if captured >= deadline:
                continue
            left = engine.number(snapshot.get("minutes_left"))
            if left is None or not 8.0 <= left <= 12.0 or not complete_normal_snapshot(snapshot):
                continue
            prior = [(t, r, source) for t, r, source in versions if t < captured]
            if prior:
                selected = (captured, snapshot, left, *prior[-1])
                break
        if selected is None:
            continue
        captured, snapshot, left, generated, prediction, prediction_input = selected
        # The production selector may replace rank-points picks with the
        # probability model. Reconstruct the rank-points baseline from the exact
        # archived input; do not mistake a legitimate model overlay for bad data.
        baseline_input = {
            "racers": prediction_input.get("racers") or {},
            "preview": prediction_input.get("preview") or {},
        }
        reconstructed = engine.predict_race(baseline_input)
        if reconstructed is None:
            scorer_unavailable += 1
            continue
        baseline = tickets(reconstructed[0], reconstructed[1])
        if baseline is None:
            scorer_unavailable += 1
            continue
        if (reconstructed[0] != prediction.get("main_candidates")
                or reconstructed[1] != prediction.get("backup_candidates")):
            selected_model_overlay_diff += 1
            if len(overlay_examples) < 25:
                overlay_examples.append({
                    "race": "-".join(key),
                    "saved_selected_main": prediction.get("main_candidates", ""),
                    "rank_baseline_main": reconstructed[0],
                    "saved_selected_backup": prediction.get("backup_candidates", ""),
                    "rank_baseline_backup": reconstructed[1],
                    "prediction_input_captured_at": prediction_input.get("captured_at", ""),
                    "prediction_snapshot_captured_at": generated.isoformat(),
                })

        picks = {}
        for variant, fields in (
            ("exhibition_only", ("exhibition_time",)),
            ("course_only", ("course_number",)),
            ("both", ("course_number", "exhibition_time")),
        ):
            try:
                picks[variant] = variant_picks(prediction_input, snapshot, fields)
            except ValueError:
                raise
            if picks[variant] is None:
                scorer_unavailable += 1
                break
        if len(picks) == 3:
            for weight in (1, 3, 4):
                name = f"exhibition_weight_{weight}"
                picks[name] = variant_picks(prediction_input, snapshot, ("exhibition_time",), exhibition_weight=weight)
                if picks[name] is None:
                    scorer_unavailable += 1
                    break
        if len(picks) == 6 and all(value is not None for value in picks.values()):
            official_boats = snapshot.get("boats") or {}
            times = {lane: engine.number((official_boats.get(str(lane)) or {}).get("exhibition_time")) for lane in range(1, 7)}
            lane1_time = times.get(1)
            other_times = [value for lane, value in times.items() if lane != 1 and value is not None]
            adaptive_weight = 3 if lane1_time is not None and other_times and lane1_time <= min(other_times) else 1
            picks["adaptive_lane1_weight"] = variant_picks(prediction_input, snapshot, ("exhibition_time",), exhibition_weight=adaptive_weight)
        if len(picks) != 7 or any(value is None for value in picks.values()):
            continue
        row = {
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "baseline_generated_at": generated.isoformat(),
            "prediction_input_captured_at": str(prediction_input.get("captured_at", "")),
            "snapshot_at": captured.isoformat(), "minutes_left": round(left, 2),
            "baseline_main": reconstructed[0],
            "baseline_backup": reconstructed[1],
            "winning_combination": "", "payout_yen": "",
        }
        baseline_preview = (prediction_input.get("preview") or {}).get("racers") or {}
        official_boats = snapshot.get("boats") or {}
        for lane in range(1, 7):
            lane_key = str(lane)
            row[f"baseline_exhibition_{lane}"] = (baseline_preview.get(lane_key) or {}).get("exhibition_time", "")
            row[f"official_exhibition_{lane}"] = (official_boats.get(lane_key) or {}).get("exhibition_time", "")
            row[f"official_course_{lane}"] = (official_boats.get(lane_key) or {}).get("course_number", "")
        for variant, (main, backup) in picks.items():
            row[f"{variant}_main"] = main
            row[f"{variant}_backup"] = backup
        for variant in VARIANTS:
            row[f"{variant}_hit"] = ""
            row[f"{variant}_return_yen"] = ""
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

    ordered = sorted(history.values(), key=lambda r: (r["date"], r["stadium_number"], r["race_number"]))
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(ordered)

    settled = [r for r in ordered if r.get("winning_combination") and r.get("payout_yen") not in ("", None)]
    summaries = {v: summarize(ordered, v) for v in VARIANTS}
    # Independent validation begins after the retrospective rule-discovery window.
    forward_start = "2026-12-19"
    forward_rows = [r for r in ordered if str(r.get("date", "")) >= forward_start]
    forward_summaries = {v: summarize(forward_rows, v) for v in VARIANTS}
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "prediction_time_safe": True,
        "forward_test_start_date": START_DATE,
        "window_minutes_before_deadline": [8.0, 12.0],
        "same_race_same_snapshot_paired": True,
        "ablation_overlays_only_requested_official_fields_on_archived_input": True,
        "variants": {
            "baseline": "Rank-points baseline reconstructed from the exact archived prediction-time racers/preview input.",
            "exhibition_only": "Official exhibition time only; course remains at saved preview value.",
            "course_only": "Official course number only; exhibition time remains at saved preview value.",
            "both": "Official exhibition time and course number.",
            "exhibition_weight_1": "Official exhibition time with rank weight 1.",
            "exhibition_weight_3": "Official exhibition time with rank weight 3.",
            "exhibition_weight_4": "Official exhibition time with rank weight 4.",
            "adaptive_lane1_weight": "Research-only rule: weight 3 when lane 1 has the fastest official exhibition time (ties included), otherwise weight 1.",
        },
        "counts": {
            "saved_prediction_races": len(prediction_map),
            "unique_ablation_races": len(ordered),
            "new_events_this_run": new_events,
            "settled_races": len(settled),
            "missing_daily_race_data": missing_races,
            "selected_model_overlay_diff": selected_model_overlay_diff,
            "scorer_unavailable": scorer_unavailable,
            "clean_reconstructed_races": len(ordered),
            "selected_model_overlay_examples": overlay_examples,
        },
        "scorer_fingerprint": hashlib.sha256((
            inspect.getsource(engine.predict_race) + inspect.getsource(engine.rank_scores)
        ).encode("utf-8")).hexdigest(),
        "summary": summaries,
        "independent_forward_validation": {
            "start_date": forward_start,
            "races": len(forward_rows),
            "rule_status": "adaptive_lane1_weight is exploratory until enough post-start races settle",
            "summary": forward_summaries,
        },
        "paired_diagnostics": paired_diagnostics(ordered),
        "limitations": [
            "Only archived prediction snapshots with full racers/preview inputs are eligible; the latest daily JSON and CSV fallback are not used.",
            "The rank-points baseline is reconstructed from archived prediction-time inputs; differences from saved selected picks are tracked as possible probability-model overlays, not excluded.",
            "Every research variant starts from the exact archived prediction-time input and changes only the specified official fields or exhibition weight.",
            "The rank-points baseline is reconstructed with the same production scoring function; saved selected picks may differ when the probability model overlays them.",
            "The adaptive lane-1 rule was discovered during retrospective exploration and is not an independent test; only later unseen races can validate it.",
            "Every condition uses six distinct trifecta tickets at a hypothetical 600 yen per race.",
            "This is a research comparison, not a real wager or proof of future profitability.",
            "Official exhibition start timing is not used as a model feature.",
        ],
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], ensure_ascii=False))
    print(json.dumps(report["summary"], ensure_ascii=False))
    print(json.dumps(report["paired_diagnostics"], ensure_ascii=False))


if __name__ == "__main__":
    main()
