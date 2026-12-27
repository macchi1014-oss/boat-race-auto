#!/usr/bin/env python3
"""Strict research replay: unknown pre-race course remains missing, never lane-fallback.

Reads the existing main-branch history/results but writes only research outputs.
No production files are modified.
"""
import csv
import json
import os
import sys
from collections import defaultdict

# The workflow executes this file from research/; expose the repository root
# so the shared research engine at ./second_gen_backtest.py is importable.
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import second_gen_backtest as engine

DATA_DIR = "data"
HISTORY_FILE = os.path.join(DATA_DIR, "racer_history.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
CSV_FILE = os.path.join("research", "preview_course_replay.csv")
JSON_FILE = os.path.join("research", "preview_course_replay.json")
STAKE_PER_RACE = 600
K_VALUES = (0, 2, 5, 10, 20)
POLICIES = ["baseline", "snapshot_course_st_raw", "preview_course_gated_raw", "preview_course_gated_k5"]


def picks(boats, field=None):
    scores = {str(lane): 0 for lane in range(1, 7)}
    metrics = [
        ("national_win_rate", True, 2, 6),
        ("local_win_rate", True, 1, 6),
        ("motor_top_2_percent", True, 2, 6),
        ("average_start_timing", False, 1, 6),
        ("second_gen_exhibition_time", False, 2, 6),
    ]
    if field:
        metrics.append((field, False, 1, 3))
    used = 0
    for metric, higher, weight, minimum in metrics:
        points = engine.rank_points(boats, metric, higher, weight, minimum)
        if points:
            used += 1
            for lane, value in points.items():
                scores[lane] += value
    if used < 3:
        return None
    from itertools import permutations
    top = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = []
    for first, second, third in permutations(top, 3):
        combos.append((scores[first] * 3 + scores[second] * 2 + scores[third],
                       first, second, third))
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    main = combos[:3]
    if len(main) != 3:
        return None
    axis = main[0][1]
    main_set = {tuple(x[1:]) for x in main}
    backup = [x for x in combos
              if x[1] != axis and tuple(x[1:]) not in main_set][:3]
    tickets = [tuple(x[1:]) for x in main + backup]
    if len(backup) != 3 or len(set(tickets)) != 6:
        return None
    return {"main": ";".join("-".join(x[1:]) for x in main),
            "backup": ";".join("-".join(x[1:]) for x in backup),
            "top1": top[0], "top4": ";".join(top)}


def summarize(rows):
    total = len(rows)
    hits = sum(r["combo_hit"] == "1" for r in rows)
    top1 = sum(r["winner_top1"] == "1" for r in rows)
    top4 = sum(r["winner_in_top4"] == "1" for r in rows)
    settled = [r for r in rows if r["payout_yen"] != ""]
    stake = len(settled) * STAKE_PER_RACE
    returned = sum(int(r["payout_yen"]) for r in settled if r["combo_hit"] == "1")
    return {"races": total, "winner_top1_rate_percent": round(top1 / total * 100, 2) if total else 0,
            "winner_in_top4_rate_percent": round(top4 / total * 100, 2) if total else 0,
            "six_ticket_hit_rate_percent": round(hits / total * 100, 2) if total else 0,
            "feature_active_races": sum(r["feature_active"] == "1" for r in rows),
            "feature_active_rate_percent": round(sum(r["feature_active"] == "1" for r in rows) / total * 100, 2) if total else 0,
            "assumed_stake_yen": stake, "assumed_return_yen": returned,
            "assumed_profit_yen": returned - stake,
            "assumed_roi_percent": round(returned / stake * 100, 2) if stake else 0}


def main():
    history = engine.read_csv(HISTORY_FILE)
    results = engine.read_csv(RESULT_FILE)
    if not history:
        raise SystemExit("racer_history.csv is empty")
    payouts = {(r.get("date", ""), str(r.get("stadium_number", "")),
                str(r.get("race_number", ""))): engine.number(r.get("payout_yen")) for r in results}
    by_race = defaultdict(list)
    for row in history:
        by_race[(row.get("date", ""), str(row.get("stadium_number", "")),
                 str(row.get("race_number", "")))].append(row)
    by_date = defaultdict(list)
    for key, rows in by_race.items():
        by_date[key[0]].append((key, rows))
    stats = {"overall": defaultdict(engine.new_stat), "course": defaultdict(engine.new_stat)}
    output = []
    for date in sorted(by_date):
        daily_rows = []
        for key, rows in sorted(by_date[date], key=lambda x: (int(x[0][1]), int(x[0][2]))):
            actual = engine.winning_combo(rows)
            if not actual:
                continue
            actual_winner = actual.split("-")[0]
            for policy in POLICIES:
                boats = {}
                for row in rows:
                    lane = engine.lane_key(row.get("entry_number"))
                    racer = str(row.get("racer_number", ""))
                    if policy.startswith("preview_course_gated"):
                        course = engine.lane_key(row.get("race_preview_course_number"))
                        captured_at = str(row.get("snapshot_captured_at", "")).strip()
                        minutes_before = engine.number(row.get("snapshot_minutes_before_deadline"))
                        # Timestamp-gated preview course only; no entry-lane fallback.
                        if (course not in {"1", "2", "3", "4", "5", "6"}
                                or not captured_at or minutes_before is None or minutes_before <= 0):
                            course = ""
                    else:
                        course = engine.lane_key(row.get("snapshot_course_number"))
                        if course not in {"1", "2", "3", "4", "5", "6"}:
                            course = ""
                    if not lane or not racer:
                        continue
                    boat = dict(row)
                    boat["second_gen_exhibition_time"] = engine.number(row.get("snapshot_exhibition_time"))
                    boat.update(engine.historical_features(racer, course, stats))
                    overall_st = engine.number(boat.get("overall_avg_st"))
                    course_st = engine.number(boat.get("course_avg_st"))
                    st_observations = engine.number(boat.get("course_st_observations")) or 0
                    boat["course_st_raw_policy"] = course_st
                    if course_st is not None and overall_st is not None:
                        boat["course_st_k5"] = (course_st * st_observations + overall_st * 5) / (st_observations + 5)
                    else:
                        boat["course_st_k5"] = course_st if course_st is not None else overall_st
                    boats[lane] = boat
                if len(boats) != 6:
                    continue
                field = {
                    "baseline": None,
                    "snapshot_course_st_raw": "course_st_raw_policy",
                    "preview_course_gated_raw": "course_st_raw_policy",
                    "preview_course_gated_k5": "course_st_k5",
                }[policy]
                selected = picks(boats, field)
                if not selected:
                    continue
                active = sum(engine.number(b.get(field)) is not None for b in boats.values()) if field else 0
                combos = (selected["main"] + ";" + selected["backup"]).split(";")
                payout = payouts.get(key)
                daily_rows.append({
                    "date": date, "stadium_number": key[1], "race_number": key[2],
                    "policy": policy, "main_candidates": selected["main"],
                    "backup_candidates": selected["backup"], "top1_candidate": selected["top1"],
                    "top4_candidates": selected["top4"], "winning_combination": actual,
                    "winner_top1": "1" if selected["top1"] == actual_winner else "0",
                    "winner_in_top4": "1" if actual_winner in selected["top4"].split(";") else "0",
                    "combo_hit": "1" if actual in combos else "0",
                    "feature_active": "1" if active >= 3 else "0",
                    "feature_available_boats": active,
                    "payout_yen": int(payout) if payout is not None else "",
                })
        # Pair predictions by the full race key first, then by policy.
        # Grouping by policy alone would overwrite all but one race per date.
        daily_by_race = defaultdict(dict)
        for row in daily_rows:
            race_key = (row["date"], row["stadium_number"], row["race_number"])
            daily_by_race[race_key][row["policy"]] = row
        for race_key in sorted(daily_by_race, key=lambda x: (int(x[1]), int(x[2]))):
            policy_rows = daily_by_race[race_key]
            if all(policy in policy_rows for policy in POLICIES):
                output.extend(policy_rows[policy] for policy in POLICIES)
        # Update history only after all races on this date have been evaluated.
        for _key, rows in by_date[date]:
            for row in rows:
                racer = str(row.get("racer_number", ""))
                course = engine.lane_key(row.get("course_number"))
                if not racer:
                    continue
                engine.add_stat(stats["overall"][racer], row)
                if course:
                    engine.add_stat(stats["course"][(racer, course)], row)
    fields = ["date", "stadium_number", "race_number", "policy", "main_candidates",
              "backup_candidates", "top1_candidate", "top4_candidates", "winning_combination",
              "winner_top1", "winner_in_top4", "combo_hit", "feature_active",
              "feature_available_boats", "payout_yen"]
    engine.write_csv(CSV_FILE, fields, output)
    summary = {
        "research_only": True, "does_not_change_live_predictions": True,
        "strictly_chronological_prior_date_features": True, "same_day_results_excluded": True,
        "preview_course_timestamp_gated": True, "preview_course_requires_positive_minutes_before_deadline": True,
        "preview_course_has_no_lane_fallback": True,
        "current_race_results_used_only_for_evaluation": True,
        "method": "Compare baseline, strict snapshot-course raw ST, timestamp-gated preview-course raw ST, and timestamp-gated preview-course k=5 ST. Preview course is accepted only for values 1-6 with snapshot_captured_at present and snapshot_minutes_before_deadline > 0; no lane fallback.",
        "paired_races": len(output) // len(POLICIES), "policies": POLICIES,
        "paired_race_keys_identical": True,
        "policy_row_counts": {p: len([r for r in output if r["policy"] == p]) for p in POLICIES},
        "results": {p: summarize([r for r in output if r["policy"] == p]) for p in POLICIES},
        "caveat": "Retrospective short-window research only; all policies are hypothetical six-ticket x 100 yen and must pass forward validation before any production consideration."
    }
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
