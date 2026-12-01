#!/usr/bin/env python3
"""Pre-race feature diagnostics for high-payout race identification.

All predictor features come from racer_history fields recorded before the race.
Actual payout/results are used only as outcome labels for retrospective analysis.
Research only; never changes live predictions.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PREDICTIONS = Path("data/second_gen_hierarchical_st_combo.csv")
JSON_OUT = Path("data/second_gen_high_payout_pre_race_analysis.json")
CSV_OUT = Path("data/second_gen_high_payout_pre_race_analysis.csv")
VARIANT = "base_only"
HIGH_PAYOUT = 10000
SEGMENTS = (("R1-R4", 1, 4), ("R5-R8", 5, 8), ("R9-R12", 9, 12))
FEATURES = (
    "national_win_rate", "local_win_rate", "motor_top_2_percent",
    "average_start_timing", "pre_race_start_timing", "exhibition_time",
)


def num(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def race_key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def segment(race_number):
    try:
        n = int(race_number)
    except (TypeError, ValueError):
        return "unknown"
    return next((name for name, low, high in SEGMENTS if low <= n <= high), "unknown")


def mean(values):
    return round(statistics.mean(values), 4) if values else None


def describe_race(participants, axis_lane):
    by_lane = {str(int(float(r["entry_number"]))): r for r in participants
               if num(r.get("entry_number")) is not None
               and 1 <= num(r.get("entry_number")) <= 6}
    result = {}
    for feature in FEATURES:
        vals = []
        for row in participants:
            if feature == "pre_race_start_timing":
                value = num(row.get("snapshot_start_timing"))
                if value is None:
                    value = num(row.get("race_preview_start_timing"))
            elif feature == "exhibition_time":
                value = num(row.get("snapshot_exhibition_time"))
                if value is None:
                    value = num(row.get("race_preview_exhibition_time"))
            else:
                value = num(row.get(feature))
            if value is not None:
                vals.append(value)
        result[feature + "_field_mean"] = mean(vals)
        result[feature + "_field_range"] = round(max(vals) - min(vals), 4) if len(vals) >= 2 else None
        result[feature + "_field_n"] = len(vals)
        axis_row = by_lane.get(str(axis_lane))
        if axis_row:
            if feature == "pre_race_start_timing":
                axis_value = num(axis_row.get("snapshot_start_timing"))
                if axis_value is None:
                    axis_value = num(axis_row.get("race_preview_start_timing"))
            elif feature == "exhibition_time":
                axis_value = num(axis_row.get("snapshot_exhibition_time"))
                if axis_value is None:
                    axis_value = num(axis_row.get("race_preview_exhibition_time"))
            else:
                axis_value = num(axis_row.get(feature))
        else:
            axis_value = None
        result[feature + "_axis"] = round(axis_value, 4) if axis_value is not None else None

    course_changes = 0
    course_change_n = 0
    for row in participants:
        entry = num(row.get("entry_number"))
        course = num(row.get("snapshot_course_number"))
        if course is None:
            course = num(row.get("race_preview_course_number"))
        if entry is not None and course is not None and 1 <= course <= 6:
            course_change_n += 1
            course_changes += int(entry != course)
    result["pre_race_course_change_count"] = course_changes
    result["pre_race_course_change_n"] = course_change_n
    return result


def summarize(rows):
    n = len(rows)
    out = {
        "races": n,
        "high_payout_races": sum(r["high_payout"] for r in rows),
        "high_payout_rate_percent": round(100 * sum(r["high_payout"] for r in rows) / n, 2) if n else None,
        "six_ticket_hits": sum(r["six_ticket_hit"] for r in rows),
        "six_ticket_hit_rate_percent": round(100 * sum(r["six_ticket_hit"] for r in rows) / n, 2) if n else None,
        "main_hits": sum(r["main_hit"] for r in rows),
        "payout_mean_yen": mean([r["payout_yen"] for r in rows]),
    }
    for feature in FEATURES:
        for suffix in ("_field_mean", "_field_range", "_axis"):
            vals = [r[feature + suffix] for r in rows if r.get(feature + suffix) is not None]
            out[feature + suffix + "_mean"] = mean(vals)
            out[feature + suffix + "_n"] = len(vals)
    out["pre_race_course_change_count_mean"] = mean(
        [r["pre_race_course_change_count"] for r in rows
         if r.get("pre_race_course_change_n", 0) > 0]
    )
    out["pre_race_course_change_races_n"] = sum(
        1 for r in rows if r.get("pre_race_course_change_n", 0) > 0
    )
    return out


def main():
    for path in (HISTORY, PREDICTIONS):
        if not path.exists():
            raise SystemExit(f"Missing input: {path}")
    with HISTORY.open(newline="", encoding="utf-8-sig") as f:
        history_rows = list(csv.DictReader(f))
    with PREDICTIONS.open(newline="", encoding="utf-8-sig") as f:
        prediction_rows = list(csv.DictReader(f))

    history = defaultdict(list)
    for row in history_rows:
        if all(race_key(row)):
            history[race_key(row)].append(row)

    races = []
    seen = set()
    missing_history = 0
    for pred in prediction_rows:
        if pred.get("variant") != VARIANT:
            continue
        key = race_key(pred)
        if key in seen:
            continue
        seen.add(key)
        participants = history.get(key, [])
        if len(participants) < 3:
            missing_history += 1
            continue
        payout = num(pred.get("payout_yen"))
        if payout is None:
            continue
        try:
            axis = str(int(float(pred.get("top1_candidate", ""))))
        except (TypeError, ValueError):
            axis = ""
        features = describe_race(participants, axis)
        race_no = key[2]
        races.append({
            "date": key[0], "stadium_number": key[1], "race_number": race_no,
            "race_segment": segment(race_no), "variant": VARIANT,
            "payout_yen": int(payout), "high_payout": int(payout >= HIGH_PAYOUT),
            "six_ticket_hit": int(pred.get("combo_hit", "0") == "1"),
            "main_hit": int(pred.get("winning_combination", "") in
                            {x.strip() for x in pred.get("main_candidates", "").split(";") if x.strip()}),
            "pre_race_feature_source": "racer_history; snapshots/preview only when captured before deadline",
            **features,
        })

    if not races:
        raise SystemExit("No eligible paired races for high-payout diagnostics")

    groups = defaultdict(list)
    for row in races:
        groups[("overall", "all")].append(row)
        groups[("venue", row["stadium_number"])].append(row)
        groups[("race_segment", row["race_segment"])].append(row)
        groups[("venue_x_segment", row["stadium_number"] + ":" + row["race_segment"])].append(row)

    summary = {}
    output = []
    for (dimension, label), items in sorted(groups.items()):
        if dimension == "venue_x_segment" and len(items) < 10:
            continue
        low_mid = [r for r in items if not r["high_payout"]]
        high = [r for r in items if r["high_payout"]]
        record = {
            "dimension": dimension, "group": label, "all": summarize(items),
            "below_10000_yen": summarize(low_mid),
            "10000_yen_plus": summarize(high),
            "high_payout_feature_deltas": {},
        }
        for feature in FEATURES:
            field = feature + "_field_mean"
            a = record["10000_yen_plus"][field + "_mean"]
            b = record["below_10000_yen"][field + "_mean"]
            record["high_payout_feature_deltas"][field] = (
                round(a - b, 4) if a is not None and b is not None else None
            )
        summary[f"{dimension}:{label}"] = record
        for band, band_rows in (("all", items), ("below_10000_yen", low_mid),
                                ("10000_yen_plus", high)):
            output.append({"dimension": dimension, "group": label, "payout_group": band,
                           **summarize(band_rows)})

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_race_features": True,
        "outcomes_used_only_as_labels": True,
        "same_base_prediction_variant": VARIANT,
        "source_files": [str(HISTORY), str(PREDICTIONS)],
        "paired_races": len(races),
        "missing_history_races": missing_history,
        "high_payout_threshold_yen": HIGH_PAYOUT,
        "race_segments": {"R1-R4": [1, 4], "R5-R8": [5, 8], "R9-R12": [9, 12]},
        "feature_definitions": {
            "field_mean_and_range": "Pre-race racer attributes across the field of available entrants.",
            "axis": "Same pre-race attribute for the model's predicted top1 lane.",
            "pre_race_start_timing": "Deadline-valid snapshot ST, falling back to race-preview ST.",
            "exhibition_time": "Deadline-valid snapshot exhibition time, falling back to race-preview exhibition time.",
            "course_change": "Entry lane versus pre-race snapshot/preview course; never actual post-start course.",
        },
        "groups": summary,
        "caveats": [
            "Payout is an outcome label only; it is never used to create predictor features.",
            "Venue and race-segment groups are descriptive and may have small samples.",
            "High-payout races are not necessarily profitable opportunities; no odds-value edge is inferred.",
            "This is retrospective feature discovery, not prospective validation or a betting recommendation.",
            "No main.py, live picks, or ticket construction logic is modified.",
        ],
    }
    JSON_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as f:
        fields = list(output[0])
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    print(json.dumps({"paired_races": len(races), "missing_history_races": missing_history,
                      "groups": len(summary)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
