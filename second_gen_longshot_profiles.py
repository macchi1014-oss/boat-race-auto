#!/usr/bin/env python3
"""Research-only profile diagnostics for actual top-three finishers by ticket outcome."""
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PICKS = Path("data/second_gen_hierarchical_st_combo.csv")
JSON_OUT = Path("data/second_gen_longshot_profiles.json")
CSV_OUT = Path("data/second_gen_longshot_profiles.csv")
VARIANTS = [
    "base_only",
    "base_plus_hier_t1_mean", "base_plus_hier_t1_combined",
    "base_plus_hier_t3_mean", "base_plus_hier_t3_combined",
    "base_plus_hier_t5_mean", "base_plus_hier_t5_combined",
]
FEATURES = {
    "national_win_rate": "national_win_rate",
    "local_win_rate": "local_win_rate",
    "motor_top_2_percent": "motor_top_2_percent",
    "average_start_timing": "average_start_timing",
    "pre_race_start_timing": "snapshot_start_timing",
    "exhibition_time": "snapshot_exhibition_time",
}
BANDS = (("low_0_2999", 0, 2999), ("mid_3000_9999", 3000, 9999),
         ("high_10000_plus", 10000, None))


def num(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        x = float(value)
        return x if x == x and abs(x) != float("inf") else None
    except (TypeError, ValueError):
        return None


def key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def combos(value):
    return {v.strip() for v in (value or "").split(";") if v.strip()}


def payout_band(payout):
    for name, low, high in BANDS:
        if payout >= low and (high is None or payout <= high):
            return name
    return "unknown"


def load_csv(path):
    if not path.exists():
        raise SystemExit(f"Missing input: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def summarize(items):
    result = {"races": len(items), "finisher_samples": len(items)}
    for out_name, source_name in FEATURES.items():
        values = [num(x.get(source_name)) for x in items]
        values = [v for v in values if v is not None]
        result[out_name + "_mean"] = round(statistics.mean(values), 4) if values else None
        result[out_name + "_n"] = len(values)
    result["outside_entry_rate_percent"] = round(
        100 * sum(1 for x in items if (num(x.get("entry_number")) or 0) >= 4) / len(items), 2
    ) if items else None
    result["outside_actual_course_rate_percent"] = round(
        100 * sum(1 for x in items if (num(x.get("course_number")) or 0) >= 4) / len(items), 2
    ) if items else None
    result["actual_course_changed_rate_percent"] = round(
        100 * sum(1 for x in items
                  if num(x.get("course_number")) is not None
                  and num(x.get("entry_number")) is not None
                  and num(x.get("course_number")) != num(x.get("entry_number"))) / len(items), 2
    ) if items else None
    result["pre_race_course_changed_rate_percent"] = round(
        100 * sum(1 for x in items
                  if num(x.get("snapshot_course_number")) is not None
                  and num(x.get("entry_number")) is not None
                  and num(x.get("snapshot_course_number")) != num(x.get("entry_number"))) / len(items), 2
    ) if items else None
    return result


def main():
    history = load_csv(HISTORY)
    picks = load_csv(PICKS)
    participants = defaultdict(list)
    for row in history:
        if all(key(row)):
            participants[key(row)].append(row)

    pick_map = defaultdict(dict)
    for row in picks:
        if row.get("variant") in VARIANTS:
            pick_map[key(row)][row["variant"]] = row

    if not pick_map:
        raise SystemExit("No matching prediction records")
    missing_races = 0
    aggregates = defaultdict(list)
    race_counts = defaultdict(set)
    payout_counts = defaultdict(int)
    detailed_examples = []
    high_payout_cases = []

    for race_key, variant_rows in pick_map.items():
        field = participants.get(race_key, [])
        finishers = []
        for boat in field:
            place = num(boat.get("place_number"))
            if place in (1, 2, 3):
                finishers.append((int(place), boat))
        finishers.sort(key=lambda x: x[0])
        if len(finishers) < 3:
            missing_races += 1
            continue
        for variant in VARIANTS:
            pred = variant_rows.get(variant)
            if not pred:
                continue
            payout = num(pred.get("payout_yen"))
            if payout is None:
                continue
            payout = int(payout)
            band = payout_band(payout)
            winning = pred.get("winning_combination", "")
            main_hit = winning in combos(pred.get("main_candidates"))
            backup_hit = winning in combos(pred.get("backup_candidates"))
            outcome = ("main_and_backup" if main_hit and backup_hit else
                       "main_hit" if main_hit else
                       "backup_hit" if backup_hit else "miss")
            payout_counts[(variant, band)] += 1
            if payout >= 10000 and (main_hit or backup_hit) and len(high_payout_cases) < 100:
                high_payout_cases.append({
                    "date": race_key[0], "stadium_number": race_key[1],
                    "race_number": race_key[2], "variant": variant,
                    "payout_yen": payout, "outcome": outcome,
                    "winning_combination": winning,
                    "main_candidates": pred.get("main_candidates", ""),
                    "backup_candidates": pred.get("backup_candidates", ""),
                    "top_three": [
                        {
                            "finish": place,
                            "racer_number": boat.get("racer_number", ""),
                            "name": boat.get("name", ""),
                            "entry": boat.get("entry_number", ""),
                            "actual_course": boat.get("course_number", ""),
                            "snapshot_course": boat.get("snapshot_course_number", ""),
                            "race_preview_course": boat.get("race_preview_course_number", ""),
                            "national_win_rate": boat.get("national_win_rate", ""),
                            "local_win_rate": boat.get("local_win_rate", ""),
                            "motor_top_2_percent": boat.get("motor_top_2_percent", ""),
                            "average_start_timing": boat.get("average_start_timing", ""),
                            "pre_race_start_timing": boat.get("snapshot_start_timing", ""),
                            "exhibition_time": boat.get("snapshot_exhibition_time", ""),
                        } for place, boat in finishers[:3]
                    ],
                })
            detailed_examples.append({
                "date": race_key[0], "stadium_number": race_key[1],
                "race_number": race_key[2], "variant": variant,
                "payout_yen": payout, "payout_band": band, "outcome": outcome,
                "winning_combination": winning,
                "main_candidates": pred.get("main_candidates", ""),
                "backup_candidates": pred.get("backup_candidates", ""),
            })
            for place, boat in finishers[:3]:
                group = (variant, band, outcome, f"place_{place}")
                aggregates[group].append(boat)
                race_counts[group].add(race_key)

    rows_out = []
    summary = {}
    for variant in VARIANTS:
        summary[variant] = {}
        for band, _, _ in BANDS:
            summary[variant][band] = {}
            for outcome in ("main_hit", "backup_hit", "main_and_backup", "miss"):
                summary[variant][band][outcome] = {}
                for place in range(1, 4):
                    group = (variant, band, outcome, f"place_{place}")
                    boats = aggregates.get(group, [])
                    metric = summarize(boats)
                    metric["race_count"] = len(race_counts.get(group, set()))
                    summary[variant][band][outcome][f"place_{place}"] = metric
                    row = {
                        "variant": variant, "payout_band": band,
                        "ticket_outcome": outcome, "finish_position": place,
                        "race_count": metric["race_count"],
                        "finisher_samples": metric["finisher_samples"],
                    }
                    for feature in FEATURES:
                        row[feature + "_mean"] = metric[feature + "_mean"]
                        row[feature + "_n"] = metric[feature + "_n"]
                    for field in ("outside_entry_rate_percent",
                                  "outside_actual_course_rate_percent",
                                  "pre_race_course_changed_rate_percent", "actual_course_changed_rate_percent"):
                        row[field] = metric[field]
                    rows_out.append(row)

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_descriptive": True,
        "source_files": [str(HISTORY), str(PICKS)],
        "variants": summary,
        "payout_band_race_counts": {
            f"{variant}:{band}": count
            for (variant, band), count in sorted(payout_counts.items())
        },
        "missing_top_three_races": missing_races,
        "high_payout_case_examples": high_payout_cases,
        "feature_definitions": {
            "pre_race_start_timing": "timestamped snapshot ST before race deadline",
            "exhibition_time": "timestamped snapshot exhibition time before race deadline",
            "outside_entry": "entry lane 4-6",
            "outside_actual_course": "actual course 4-6; descriptive outcome only, never a pre-race predictor",
            "course_changed": "snapshot course differs from entry lane",
        },
        "caveats": [
            "Actual finishers are grouped after the result is known; this is diagnostic, not a deployable prediction feature.",
            "Actual course and finish position are outcome descriptors and must never be used as pre-race inputs.",
            "Missing snapshot values are excluded feature-by-feature; sample counts are reported.",
            "Seven-day retrospective sample is small for high-payout hit groups; do not infer stable racer traits or future ROI.",
            "No live prediction logic or main.py is modified.",
        ],
    }
    JSON_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as f:
        fields = list(rows_out[0]) if rows_out else [
            "variant", "payout_band", "ticket_outcome", "finish_position",
            "race_count", "finisher_samples"
        ]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows_out)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not rows_out:
        raise SystemExit("No longshot profile groups were generated")


if __name__ == "__main__":
    main()
