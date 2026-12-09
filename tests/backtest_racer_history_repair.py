#!/usr/bin/env python3
"""Research-only chronological feature-repair backtest.

Runs the existing live ranking function against archived pre-race rows twice:
before and after repairing only missing base fields. Outcomes are read solely
for scoring and never passed into predict_race.
"""
import contextlib
import csv
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import main as live_model
import racer_history_collector as collector

HISTORY = Path("data/racer_history.csv")


def read_rows():
    with HISTORY.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def race_groups(rows):
    groups = defaultdict(list)
    for row in rows:
        key = (row.get("date", ""), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        groups[key].append(row)
    return groups


def evaluate(rows):
    groups = race_groups(rows)
    evaluated = 0
    skipped = 0
    main_hits = 0
    backup_hits = 0
    any_hits = 0
    predictions = {}
    missing_metric_counts = defaultdict(int)
    confidence_total = 0.0

    for key, items in groups.items():
        lanes = {str(item.get("entry_number", "")): item for item in items}
        if len(lanes) != 6 or set(lanes) != {str(i) for i in range(1, 7)}:
            skipped += 1
            continue

        racers = {}
        preview_racers = {}
        for lane in map(str, range(1, 7)):
            row = lanes[lane]
            racers[lane] = {
                field: row.get(field, "")
                for field in (
                    "name", "rank_number", "branch_number", "age",
                    "national_win_rate", "national_top_2_percent",
                    "national_top_3_percent", "local_win_rate",
                    "local_top_2_percent", "local_top_3_percent",
                    "motor_number", "motor_top_2_percent", "motor_top_3_percent",
                    "boat_number", "boat_top_2_percent", "boat_top_3_percent",
                    "average_start_timing",
                )
            }
            preview_racers[lane] = {
                "exhibition_time": row.get("snapshot_exhibition_time", "")
            }

        result = sorted(
            ((int(float(item["place_number"])), lane)
             for lane, item in lanes.items()
             if str(item.get("place_number", "")).strip()),
            key=lambda pair: pair[0],
        )
        if len(result) < 3 or [p for p, _ in result[:3]] != [1, 2, 3]:
            skipped += 1
            continue
        winning = "-".join(lane for _, lane in result[:3])

        prediction = live_model.predict_race({
            "racers": racers,
            "preview": {"racers": preview_racers},
        })
        if prediction is None:
            skipped += 1
            continue

        main_picks = set(prediction[0].split(";"))
        backup_picks = set(prediction[1].split(";"))
        main_hit = winning in main_picks
        backup_hit = winning in backup_picks
        main_hits += int(main_hit)
        backup_hits += int(backup_hit)
        any_hits += int(main_hit or backup_hit)
        evaluated += 1
        confidence_total += float(prediction[3])
        for field in filter(None, prediction[7].split(";")):
            missing_metric_counts[field] += 1
        predictions[key] = {
            "winning": winning,
            "main": prediction[0],
            "backup": prediction[1],
            "hit": bool(main_hit or backup_hit),
            "confidence": prediction[3],
        }

    return {
        "races_in_archive": len(groups),
        "evaluated_races": evaluated,
        "skipped_races": skipped,
        "prediction_coverage_percent": round(100 * evaluated / len(groups), 2) if groups else 0,
        "main_hits": main_hits,
        "main_hit_rate_percent": round(100 * main_hits / evaluated, 2) if evaluated else 0,
        "backup_hits": backup_hits,
        "backup_hit_rate_percent": round(100 * backup_hits / evaluated, 2) if evaluated else 0,
        "any_six_pick_hits": any_hits,
        "six_pick_hit_rate_percent": round(100 * any_hits / evaluated, 2) if evaluated else 0,
        "average_confidence_score": round(confidence_total / evaluated, 2) if evaluated else 0,
        "missing_metric_races": dict(missing_metric_counts),
        "_predictions": predictions,
    }


before_rows = read_rows()
before = evaluate(before_rows)
with contextlib.redirect_stdout(io.StringIO()):
    collector.main()
after_rows = read_rows()
after = evaluate(after_rows)

before_predictions = before.pop("_predictions")
after_predictions = after.pop("_predictions")
common = set(before_predictions) & set(after_predictions)
changed = sum(
    before_predictions[key]["main"] != after_predictions[key]["main"]
    or before_predictions[key]["backup"] != after_predictions[key]["backup"]
    for key in common
)
def common_sample_stats(predictions):
    count = len(predictions)
    main_hits = sum(item["winning"] in item["main"].split(";") for item in predictions.values())
    backup_hits = sum(item["winning"] in item["backup"].split(";") for item in predictions.values())
    any_hits = sum(item["hit"] for item in predictions.values())
    return {
        "races": count,
        "main_hits": main_hits,
        "main_hit_rate_percent": round(100 * main_hits / count, 2) if count else 0,
        "backup_hits": backup_hits,
        "backup_hit_rate_percent": round(100 * backup_hits / count, 2) if count else 0,
        "any_six_pick_hits": any_hits,
        "six_pick_hit_rate_percent": round(100 * any_hits / count, 2) if count else 0,
    }


before_common = {key: before_predictions[key] for key in common}
after_common = {key: after_predictions[key] for key in common}
report = {
    "research_only": True,
    "live_model_source": "main.py:predict_race (unchanged)",
    "outcomes_used_only_for_scoring": True,
    "before_repair": before,
    "after_repair": after,
    "comparison": {
        "races_predicted_in_both": len(common),
        "pick_sets_changed": changed,
        "pick_change_rate_percent": round(100 * changed / len(common), 2) if common else 0,
        "same_races_before": common_sample_stats(before_common),
        "same_races_after": common_sample_stats(after_common),
    },
    "warning": (
        "Historical archived pre-race entry-list fields are treated as the "
        "as-of-race inputs. Verify source capture semantics before using this "
        "as a forward-performance claim. No payout/ROI is inferred."
    ),
}
print(json.dumps(report, ensure_ascii=False, indent=2))
