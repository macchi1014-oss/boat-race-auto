#!/usr/bin/env python3
"""Research-only feature ablation for the second-generation boat-race model.

This script does not change main.py or live predictions. It replays the same
chronological, leakage-safe history used by second_gen_backtest.py and measures
which added feature changes candidate ranking and six-ticket outcomes.
"""
import csv
import json
import os
from collections import defaultdict

import second_gen_backtest as engine

DATA_DIR = "data"
HISTORY_FILE = os.path.join(DATA_DIR, "racer_history.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
OUTPUT_FILE = os.path.join(DATA_DIR, "second_gen_ablation.csv")
SUMMARY_FILE = os.path.join(DATA_DIR, "second_gen_ablation_summary.json")
STAKE_PER_RACE = 600

BASE_METRICS = [
    ("national_win_rate", True, 2, 6),
    ("local_win_rate", True, 1, 6),
    ("motor_top_2_percent", True, 2, 6),
    ("average_start_timing", False, 1, 6),
    ("second_gen_exhibition_time", False, 2, 6),
]
ADDED_METRICS = {
    "snapshot_start": ("snapshot_start_timing", False, 1, 3),
    "course_top2": ("course_top2_smoothed", True, 2, 3),
    "recent_finish": ("recent_avg_finish", False, 1, 3),
    "course_avg_st": ("course_avg_st", False, 1, 3),
    "course_st_consistency": ("course_st_stddev", False, 1, 3),
    "st_consistency_fallback": ("st_consistency_fallback_stddev", False, 1, 3),
}
VARIANTS = {
    "baseline": [],
    "snapshot_start_only": ["snapshot_start"],
    "course_top2_only": ["course_top2"],
    "recent_finish_only": ["recent_finish"],
    "course_avg_st_only": ["course_avg_st"],
    "course_st_consistency_only": ["course_st_consistency"],
    "st_consistency_fallback_only": ["st_consistency_fallback"],
    "historical_features_only": [
        "course_top2", "recent_finish", "course_avg_st", "course_st_consistency"
    ],
    "course_avg_st_plus_course_top2": ["course_avg_st", "course_top2"],
    "course_avg_st_plus_recent_finish": ["course_avg_st", "recent_finish"],
    "course_avg_st_plus_course_top2_recent_finish": ["course_avg_st", "course_top2", "recent_finish"],
    "course_avg_st_plus_snapshot_start": ["course_avg_st", "snapshot_start"],
    "course_avg_st_plus_st_consistency": ["course_avg_st", "course_st_consistency"],
    "full_second_gen": list(ADDED_METRICS),
}


def make_variant_picks(boats, additions):
    scores = {str(lane): 0 for lane in range(1, 7)}
    metrics = BASE_METRICS + [ADDED_METRICS[name] for name in additions]
    used = 0
    for field, higher, weight, minimum in metrics:
        points = engine.rank_points(boats, field, higher, weight, minimum)
        if points:
            used += 1
            for lane, value in points.items():
                scores[lane] += value
    if used < 3:
        return None
    top_boats = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = []
    from itertools import permutations
    for first, second, third in permutations(top_boats, 3):
        total = scores[first] * 3 + scores[second] * 2 + scores[third]
        combos.append((total, first, second, third))
    combos.sort(key=lambda item: (-item[0], int(item[1]), int(item[2]), int(item[3])))
    main = combos[:3]
    if len(main) != 3:
        return None
    axis = main[0][1]
    main_set = {"-".join(item[1:]) for item in main}
    backup = []
    for item in combos:
        combo = "-".join(item[1:])
        if item[1] == axis or combo in main_set:
            continue
        backup.append(item)
        if len(backup) == 3:
            break
    tickets = ["-".join(item[1:]) for item in main] + [
        "-".join(item[1:]) for item in backup
    ]
    if len(backup) != 3 or len(set(tickets)) != 6:
        return None
    return {
        "main": ";".join("-".join(item[1:]) for item in main),
        "backup": ";".join("-".join(item[1:]) for item in backup),
        "top1": top_boats[0],
        "top4": ";".join(top_boats),
        "metrics_used": used,
    }


def summarize(rows):
    total = len(rows)
    top1 = sum(row["winner_top1"] == "1" for row in rows)
    top4 = sum(row["winner_in_top4"] == "1" for row in rows)
    hits = sum(row["combo_hit"] == "1" for row in rows)
    settled = [row for row in rows if row["payout_yen"] != ""]
    stake = len(settled) * STAKE_PER_RACE
    returned = sum(
        int(row["payout_yen"]) * int(row["winning_ticket_multiplicity"])
        for row in settled if row["combo_hit"] == "1"
    )
    duplicate_win_races = sum(
        int(row["winning_ticket_multiplicity"]) > 1 for row in settled
    )
    winning_ticket_slots = sum(
        int(row["winning_ticket_multiplicity"]) for row in settled
    )
    return {
        "races": total,
        "winner_top1": top1,
        "winner_top1_rate_percent": round(top1 / total * 100, 2) if total else 0,
        "winner_in_top4": top4,
        "winner_in_top4_rate_percent": round(top4 / total * 100, 2) if total else 0,
        "six_ticket_hits": hits,
        "six_ticket_hit_rate_percent": round(hits / total * 100, 2) if total else 0,
        "payout_matched_races": len(settled),
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "duplicate_winning_slot_races": duplicate_win_races,
        "winning_ticket_slots": winning_ticket_slots,
        "duplicate_winning_slot_payouts_counted": True,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(returned / stake * 100, 2) if stake else 0,
    }


def main():
    history = engine.read_csv(HISTORY_FILE)
    if not history:
        raise SystemExit("racer_history.csv が空か、読み込めません。")
    result_rows = engine.read_csv(RESULT_FILE)
    payout_map = {
        (r.get("date", ""), str(r.get("stadium_number", "")),
         str(r.get("race_number", ""))): engine.number(r.get("payout_yen"))
        for r in result_rows
    }
    races_by_date = defaultdict(list)
    for row in history:
        key = (row.get("date", ""), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        races_by_date[key].append(row)
    daily = defaultdict(list)
    for key, rows in races_by_date.items():
        daily[key[0]].append((key, rows))

    stats = {"overall": defaultdict(engine.new_stat),
             "course": defaultdict(engine.new_stat)}
    output = []
    for date in sorted(daily):
        todays = []
        for key, rows in sorted(
            daily[date], key=lambda item: (int(item[0][1]), int(item[0][2]))
        ):
            actual = engine.winning_combo(rows)
            if not actual:
                continue
            boats = {}
            for row in rows:
                lane = engine.lane_key(row.get("entry_number"))
                racer = str(row.get("racer_number", ""))
                # Only timestamped pre-deadline snapshots may override entry lane.
                course = engine.lane_key(row.get("snapshot_course_number")) or lane
                if not lane or not racer:
                    continue
                boat = dict(row)
                boat["second_gen_exhibition_time"] = engine.number(
                    row.get("snapshot_exhibition_time")
                )
                boat["snapshot_start_timing"] = engine.number(
                    row.get("snapshot_start_timing")
                )
                boat.update(engine.historical_features(racer, course, stats))
                # Research-only fallback: prefer course-specific ST variability,
                # otherwise use the racer's overall recent ST variability.
                course_st_stddev = engine.number(boat.get("course_st_stddev"))
                boat["st_consistency_fallback_stddev"] = (
                    course_st_stddev
                    if course_st_stddev is not None
                    else engine.number(boat.get("overall_st_stddev"))
                )
                boats[lane] = boat
            if len(boats) != 6:
                continue
            picks_by_variant = {
                name: make_variant_picks(boats, additions)
                for name, additions in VARIANTS.items()
            }
            if any(picks is None for picks in picks_by_variant.values()):
                continue
            payout = payout_map.get(key)
            for name, picks in picks_by_variant.items():
                combinations = (picks["main"] + ";" + picks["backup"]).split(";")
                winning_ticket_multiplicity = combinations.count(actual)
                winner_lane = actual.split("-")[0]
                todays.append({
                    "date": date, "stadium_number": key[1], "race_number": key[2],
                    "variant": name, "main_candidates": picks["main"],
                    "backup_candidates": picks["backup"],
                    "top1_candidate": picks["top1"], "top4_candidates": picks["top4"],
                    "metrics_used": picks["metrics_used"],
                    "winning_combination": actual,
                    "winner_top1": "1" if picks["top1"] == winner_lane else "0",
                    "winner_in_top4": "1" if winner_lane in picks["top4"].split(";") else "0",
                    "combo_hit": "1" if winning_ticket_multiplicity > 0 else "0",
                    "winning_ticket_multiplicity": winning_ticket_multiplicity,
                    "payout_yen": int(payout) if payout is not None else "",
                })
        output.extend(todays)
        # Do not let any same-day results leak into same-day predictions.
        for _key, rows in daily[date]:
            for row in rows:
                racer = str(row.get("racer_number", ""))
                course = engine.lane_key(row.get("course_number"))
                if not racer:
                    continue
                engine.add_stat(stats["overall"][racer], row)
                if course:
                    engine.add_stat(stats["course"][(racer, course)], row)

    fields = [
        "date", "stadium_number", "race_number", "variant",
        "main_candidates", "backup_candidates", "top1_candidate", "top4_candidates",
        "metrics_used", "winning_combination", "winner_top1", "winner_in_top4",
        "combo_hit", "winning_ticket_multiplicity", "payout_yen",
    ]
    engine.write_csv(OUTPUT_FILE, fields, output)
    summary = {
        "method": "chronological_by_day_no_same_day_history",
        "research_only": True,
        "does_not_change_live_predictions": True,
        "variant_definitions": {
            name: (["base_metrics"] + additions)
            for name, additions in VARIANTS.items()
        },
        "paired_races": len(output) // len(VARIANTS),
        "variants": {
            name: summarize([r for r in output if r["variant"] == name])
            for name in VARIANTS
        },
        "caveat": "短期間の探索的アブレーション。特徴量の採否は期間・会場を拡張した再検証後に判断する。",
    }
    with open(SUMMARY_FILE, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
    print("第2世代 特徴量アブレーション完了")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
