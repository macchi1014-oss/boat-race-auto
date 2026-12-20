#!/usr/bin/env python3
"""Chronological research backtest for the independent second-generation model.

Only records from earlier calendar days are used as racer history for a race.
The first-generation-style baseline and second-generation scores are evaluated
on the same races and with the same six-ticket structure.
"""
import csv
import hashlib
import json
import math
import os
import platform
import shutil
import statistics
import subprocess
from datetime import datetime, timezone
from collections import defaultdict, deque
from itertools import permutations

DATA_DIR = "data"
HISTORY_FILE = os.path.join(DATA_DIR, "racer_history.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
OUTPUT_FILE = os.path.join(DATA_DIR, "second_gen_backtest.csv")
SUMMARY_FILE = os.path.join(DATA_DIR, "second_gen_backtest_summary.json")
STAKE_PER_RACE = 600
PRIOR_STRENGTH = 5


def number(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def lane_key(value):
    try:
        return str(int(float(value)))
    except (TypeError, ValueError):
        return ""


def new_stat():
    return {"starts": 0, "first": 0, "top2": 0, "top3": 0,
            "places": [], "sts": [], "course_changes": 0}


def add_stat(stat, row):
    place = number(row.get("place_number"))
    if place is None or place < 1 or place > 6:
        return
    stat["starts"] += 1
    stat["first"] += int(place == 1)
    stat["top2"] += int(place <= 2)
    stat["top3"] += int(place <= 3)
    stat["places"].append(place)
    if len(stat["places"]) > 30:
        stat["places"].pop(0)
    st = number(row.get("result_start_timing"))
    if st is not None and 0 < st <= 1:
        stat["sts"].append(st)
        if len(stat["sts"]) > 30:
            stat["sts"].pop(0)
    entry = lane_key(row.get("entry_number"))
    actual_course = lane_key(row.get("course_number"))
    if entry and actual_course:
        stat["course_changes"] += int(entry != actual_course)


def smoothed_rate(successes, starts, prior_rate, strength=PRIOR_STRENGTH):
    return (successes + strength * prior_rate) / (starts + strength)


def historical_features(racer_number, course, stats):
    overall = stats["overall"].get(racer_number)
    by_course = stats["course"].get((racer_number, course))
    if not overall or overall["starts"] == 0:
        return {}
    global_top2 = overall["top2"] / overall["starts"]
    global_top3 = overall["top3"] / overall["starts"]
    features = {
        "prior_starts": overall["starts"],
        "prior_top2_rate": global_top2,
        "prior_top3_rate": global_top3,
        "prior_course_change_rate": overall["course_changes"] / overall["starts"],
    }
    if overall["places"]:
        features["recent_avg_finish"] = statistics.mean(overall["places"][-10:])
    if overall["sts"]:
        features["overall_avg_st"] = statistics.mean(overall["sts"])
        if len(overall["sts"]) >= 3:
            features["overall_st_stddev"] = statistics.pstdev(overall["sts"])
    if by_course and by_course["starts"]:
        n = by_course["starts"]
        features["course_starts"] = n
        features["course_top2_smoothed"] = smoothed_rate(
            by_course["top2"], n, global_top2
        )
        features["course_top3_smoothed"] = smoothed_rate(
            by_course["top3"], n, global_top3
        )
        if by_course["sts"]:
            # Shrinkage must use valid ST observations, not course starts.
            features["course_st_observations"] = len(by_course["sts"])
            features["course_avg_st"] = statistics.mean(by_course["sts"])
            if len(by_course["sts"]) >= 3:
                features["course_st_stddev"] = statistics.pstdev(by_course["sts"])
    return features


def rank_points(boats, field, higher, weight, minimum=3):
    values = []
    for lane, boat in boats.items():
        value = number(boat.get(field))
        if value is not None:
            values.append((lane, value))
    if len(values) < minimum:
        return {}
    values.sort(key=lambda item: item[1], reverse=higher)
    return {lane: (len(values) - index) * weight
            for index, (lane, _value) in enumerate(values)}


def make_picks(boats, use_history):
    scores = {str(lane): 0 for lane in range(1, 7)}
    metrics = [
        ("national_win_rate", True, 2, 6),
        ("local_win_rate", True, 1, 6),
        ("motor_top_2_percent", True, 2, 6),
        ("average_start_timing", False, 1, 6),
        ("second_gen_exhibition_time", False, 2, 6),
    ]
    if use_history:
        metrics += [
            ("course_top2_smoothed", True, 2, 3),
            ("recent_avg_finish", False, 1, 3),
            ("course_avg_st", False, 1, 3),
            ("course_st_stddev", False, 1, 3),
            ("snapshot_start_timing", False, 1, 3),
        ]
    used = 0
    for field, higher, weight, minimum in metrics:
        points = rank_points(boats, field, higher, weight, minimum)
        if points:
            used += 1
            for lane, value in points.items():
                scores[lane] += value
    if used < 3:
        return None

    top_boats = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = []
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
        "all_boats": ";".join(sorted(scores, key=lambda lane: (-scores[lane], int(lane)))),
        "all_scores": json.dumps(scores, sort_keys=True),
        "score_gap": scores[top_boats[0]] - scores[top_boats[1]],
        "metrics_used": used,
    }


def winning_combo(rows):
    finishers = []
    for row in rows:
        place = number(row.get("place_number"))
        lane = lane_key(row.get("entry_number"))
        if place in (1, 2, 3) and lane:
            finishers.append((int(place), lane))
    if len(finishers) != 3:
        return ""
    finishers.sort()
    return "-".join(lane for _place, lane in finishers)


def summarize(model_rows, model_name):
    selected = [row for row in model_rows if row["model"] == model_name]
    total = len(selected)
    top1 = sum(row["winner_top1"] == "1" for row in selected)
    top4 = sum(row["winner_in_top4"] == "1" for row in selected)
    combo_hits = sum(row["combo_hit"] == "1" for row in selected)
    settled = [row for row in selected if row["payout_yen"] != ""]
    stake = len(settled) * STAKE_PER_RACE
    returned = sum(number(row["payout_yen"]) or 0
                   for row in settled if row["combo_hit"] == "1")
    matched_hits = sum(row["combo_hit"] == "1" for row in settled)
    return {
        "model": model_name,
        "races": total,
        "winner_top1": top1,
        "winner_top1_rate_percent": round(top1 / total * 100, 2) if total else 0,
        "winner_in_top4": top4,
        "winner_in_top4_rate_percent": round(top4 / total * 100, 2) if total else 0,
        "six_ticket_hits": combo_hits,
        "six_ticket_hit_rate_percent": round(combo_hits / total * 100, 2) if total else 0,
        "payout_matched_races": len(settled),
        "payout_coverage_percent": round(len(settled) / total * 100, 2) if total else 0,
        "six_ticket_hits_on_payout_matched_races": matched_hits,
        "six_ticket_hit_rate_on_payout_matched_races_percent": round(
            matched_hits / len(settled) * 100, 2
        ) if settled else 0,
        "assumed_stake_yen": stake,
        "assumed_return_yen": int(returned),
        "assumed_profit_yen": int(returned - stake),
        "assumed_roi_percent": round(returned / stake * 100, 2) if stake else 0,
    }


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    provenance_dir = "research_provenance"
    frozen_history = os.path.join(provenance_dir, "inputs", "racer_history.csv")
    frozen_results = os.path.join(provenance_dir, "inputs", "race_results.csv")
    for path in (HISTORY_FILE, RESULT_FILE, frozen_history, frozen_results):
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            raise SystemExit(f"再現性検査に必要な入力ファイルがありません: {path}")

    # Verify that the exact inputs about to be evaluated match the immutable
    # copies captured by the workflow at checkout/history-generation time.
    input_hashes = {
        "racer_history": file_sha256(HISTORY_FILE),
        "race_results": file_sha256(RESULT_FILE),
    }
    frozen_hashes = {
        "racer_history": file_sha256(frozen_history),
        "race_results": file_sha256(frozen_results),
    }
    if input_hashes != frozen_hashes:
        raise SystemExit(
            "バックテスト入力が保存済みスナップショットと一致しません。"
            f" current={input_hashes}; frozen={frozen_hashes}"
        )

    history = read_csv(HISTORY_FILE)
    if not history:
        raise SystemExit("racer_history.csv が空か、読み込めません。")
    result_rows = read_csv(RESULT_FILE)
    result_keys = [
        (r.get("date", ""), str(r.get("stadium_number", "")),
         str(r.get("race_number", "")))
        for r in result_rows
    ]
    nonempty_result_keys = [key for key in result_keys if all(key)]
    if len(nonempty_result_keys) != len(set(nonempty_result_keys)):
        raise SystemExit("race_results.csv に重複したレースキーがあります。払戻の上書きを防ぐため中止します。")

    payout_map = {
        (r.get("date", ""), str(r.get("stadium_number", "")),
         str(r.get("race_number", ""))): number(r.get("payout_yen"))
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

    stats = {"overall": defaultdict(new_stat), "course": defaultdict(new_stat)}
    output = []
    for date in sorted(daily):
        # Every race on a date sees only history from earlier dates.
        todays_predictions = []
        for key, rows in sorted(daily[date], key=lambda item: (int(item[0][1]), int(item[0][2]))):
            boats = {}
            actual = winning_combo(rows)
            if not actual:
                continue
            for row in rows:
                lane = lane_key(row.get("entry_number"))
                racer = str(row.get("racer_number", ""))
                # Only timestamped pre-deadline snapshots may override entry lane.
                course = lane_key(row.get("snapshot_course_number")) or lane
                if not lane or not racer:
                    continue
                boat = dict(row)
                boat["second_gen_exhibition_time"] = number(
                    row.get("snapshot_exhibition_time")
                )
                boat["snapshot_start_timing"] = number(
                    row.get("snapshot_start_timing")
                )
                boat.update(historical_features(racer, course, stats))
                boats[lane] = boat
            if len(boats) != 6:
                continue

            baseline = make_picks(boats, False)
            second = make_picks(boats, True)
            payout = payout_map.get(key)
            # Compare only races where both models produced a complete six-ticket set.
            if not baseline or not second:
                continue
            for model_name, picks in (("baseline", baseline), ("second_gen", second)):
                combinations = (picks["main"] + ";" + picks["backup"]).split(";")
                winner_lane = actual.split("-")[0]
                todays_predictions.append({
                    "date": date, "stadium_number": key[1], "race_number": key[2],
                    "model": model_name, "main_candidates": picks["main"],
                    "backup_candidates": picks["backup"], "top1_candidate": picks["top1"],
                    "top4_candidates": picks["top4"], "all_boat_ranking": picks["all_boats"],
                    "all_boat_scores": picks["all_scores"], "score_gap": picks["score_gap"],
                    "metrics_used": picks["metrics_used"], "winning_combination": actual,
                    "winner_top1": "1" if picks["top1"] == winner_lane else "0",
                    "winner_in_top4": "1" if winner_lane in picks["top4"].split(";") else "0",
                    "combo_hit": "1" if actual in combinations else "0",
                    "payout_yen": int(payout) if payout is not None else "",
                    "prior_history_rows": sum(number(b.get("prior_starts")) or 0 for b in boats.values()),
                })

        output.extend(todays_predictions)
        # Update historical statistics only after all races on this date are scored.
        for _key, rows in daily[date]:
            for row in rows:
                racer = str(row.get("racer_number", ""))
                course = lane_key(row.get("course_number"))
                if not racer:
                    continue
                add_stat(stats["overall"][racer], row)
                if course:
                    add_stat(stats["course"][(racer, course)], row)

    fields = [
        "date", "stadium_number", "race_number", "model",
        "main_candidates", "backup_candidates", "top1_candidate", "top4_candidates",
        "all_boat_ranking", "all_boat_scores", "score_gap", "metrics_used", "winning_combination",
        "winner_top1", "winner_in_top4", "combo_hit", "payout_yen",
        "prior_history_rows",
    ]
    write_csv(OUTPUT_FILE, fields, output)
    summary = {
        "method": "chronological_by_day_no_same_day_history",
        "history_rows": len(history),
        "race_groups": len(races_by_date),
        "paired_races": len(output) // 2,
        "evaluated_model_rows": len(output),
        "comparison_rule": "両モデルが予想を出せた同一レースのみを両モデル共通の評価対象とする",
        "baseline_note": "第1世代風の比較基準。展示タイム・展示ST・進入コースは、取得時刻と締切時刻を検証した締切前スナップショットのみを使用。スナップショットがない場合は展示情報を欠損扱いとし、進入コースは枠番を使用。現行main.pyと完全同一の実装とは限らない。",
        "baseline": summarize(output, "baseline"),
        "second_gen": summarize(output, "second_gen"),
        "caveat": "短期間の探索的バックテスト。実運用採用前に期間を延長し、会場・季節別の検証が必要。",
    }
    with open(SUMMARY_FILE, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)

    # Verify that neither input changed while the backtest was running.
    post_hashes = {
        "racer_history": file_sha256(HISTORY_FILE),
        "race_results": file_sha256(RESULT_FILE),
    }
    if post_hashes != input_hashes:
        raise SystemExit(
            "バックテスト実行中に入力データが変更されました。成果物の保存を中止します。"
            f" before={input_hashes}; after={post_hashes}"
        )

    # Preserve the evaluated outputs alongside the exact, hash-verified inputs.
    output_dir = os.path.join(provenance_dir, "outputs")
    os.makedirs(output_dir, exist_ok=True)
    shutil.copy2(OUTPUT_FILE, os.path.join(output_dir, os.path.basename(OUTPUT_FILE)))
    shutil.copy2(SUMMARY_FILE, os.path.join(output_dir, os.path.basename(SUMMARY_FILE)))

    history_groups = len(races_by_date)
    unique_result_keys = len(set(nonempty_result_keys))
    payout_rows = sum(number(row.get("payout_yen")) is not None for row in result_rows)
    input_manifest = {
        "racer_history": {
            "path": "data/racer_history.csv",
            "frozen_path": "research_provenance/inputs/racer_history.csv",
            "sha256": input_hashes["racer_history"],
            "size_bytes": os.path.getsize(HISTORY_FILE),
            "data_rows": len(history),
            "race_groups": history_groups,
        },
        "race_results": {
            "path": "data/race_results.csv",
            "frozen_path": "research_provenance/inputs/race_results.csv",
            "sha256": input_hashes["race_results"],
            "size_bytes": os.path.getsize(RESULT_FILE),
            "data_rows": len(result_rows),
            "unique_nonempty_race_keys": unique_result_keys,
            "rows_with_numeric_payout": payout_rows,
        },
    }
    manifest = {
        "schema_version": 1,
        "purpose": "reproduce_second_generation_chronological_backtest",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "workflow": os.environ.get("GITHUB_WORKFLOW", "Precision Research"),
        "run_id": os.environ.get("GITHUB_RUN_ID"),
        "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "run_number": os.environ.get("GITHUB_RUN_NUMBER"),
        "ref": os.environ.get("GITHUB_REF"),
        "source_commit_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "github_event_sha": os.environ.get("GITHUB_SHA"),
        "python_version": platform.python_version(),
        "inputs": input_manifest,
        "outputs": {
            "backtest_csv": "research_provenance/outputs/second_gen_backtest.csv",
            "summary_json": "research_provenance/outputs/second_gen_backtest_summary.json",
        },
        "backtest": {
            "paired_races": len(output) // 2,
            "evaluated_model_rows": len(output),
            "baseline": summary["baseline"],
            "second_gen": summary["second_gen"],
        },
        "reproducibility": {
            "frozen_input_hashes_match": True,
            "duplicate_result_keys": 0,
            "same_day_history_excluded": True,
        },
    }
    with open(os.path.join(provenance_dir, "manifest.json"), "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)

    print("第2世代 時系列バックテスト完了")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
