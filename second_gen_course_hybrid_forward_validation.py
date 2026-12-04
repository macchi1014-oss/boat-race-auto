#!/usr/bin/env python3
"""Research-only course-aware hybrid reranking validation.

The baseline averages within-race ranks of national and local win rate.
The hybrid blends that baseline with timestamp-validated pre-race course
rank only when all six entrants have course data. The blend weight is
selected on earlier whole dates only. No live prediction code is changed.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/racer_history.csv")
OUT_JSON = Path("data/second_gen_course_hybrid_forward_validation.json")
OUT_CSV = Path("data/second_gen_course_hybrid_forward_validation.csv")
START_DATE = "2026-12-02"
WEIGHTS = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]


def num(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def rank_map(rows, field, higher):
    vals = [(r["entry_number"], num(r.get(field))) for r in rows]
    if any(v is None for _, v in vals):
        return None
    ordered = sorted(vals, key=lambda x: x[1], reverse=higher)
    ranks = {}
    for i, (lane, value) in enumerate(ordered, 1):
        ranks.setdefault(lane, []).append(i)
    return {lane: statistics.mean(pos) for lane, pos in ranks.items()}


def course_rank_map(rows):
    vals = [(r["entry_number"], num(r.get("snapshot_course_number"))) for r in rows]
    if any(v is None or not v.is_integer() or not 1 <= v <= 6 for _, v in vals):
        return None
    # A valid six-lane course assignment must contain each course exactly once.
    # Reject duplicates rather than silently turning them into artificial ranks.
    if {int(v) for _, v in vals} != set(range(1, 7)):
        return None
    ordered = sorted(vals, key=lambda x: (x[1], int(x[0])))
    return {lane: i for i, (lane, _) in enumerate(ordered, 1)}


def score(race, weight):
    base = race["baseline"]
    course = race["course"]
    # A zero course weight is the pure baseline and must remain scoreable
    # even when pre-race course snapshots are missing or incomplete.
    if weight == 0:
        scores = dict(base)
    else:
        if course is None:
            raise ValueError("Course features are required for a non-zero course weight")
        scores = {
            lane: (1 - weight) * base[lane] + weight * course[lane]
            for lane in base
        }
    order = sorted(scores, key=lambda lane: (scores[lane], int(lane)))
    rank = order.index(race["winner"]) + 1
    return {"rank": rank, "top1": int(rank == 1), "top2": int(rank <= 2),
            "top4": int(rank <= 4), "mrr": 1 / rank, "order": ";".join(order)}


def summarize(races, weight):
    if not races:
        return {"races": 0, "top1_percent": None, "top2_percent": None,
                "top4_percent": None, "mean_winner_rank": None, "mrr": None}
    scored = [score(r, weight) for r in races]
    n = len(scored)
    return {
        "races": n,
        "top1_percent": round(100 * sum(x["top1"] for x in scored) / n, 2),
        "top2_percent": round(100 * sum(x["top2"] for x in scored) / n, 2),
        "top4_percent": round(100 * sum(x["top4"] for x in scored) / n, 2),
        "mean_winner_rank": round(statistics.mean(x["rank"] for x in scored), 3),
        "mrr": round(statistics.mean(x["mrr"] for x in scored), 4),
    }


def main():
    if not SOURCE.exists():
        raise SystemExit("racer_history.csv is missing")
    grouped = defaultdict(list)
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = (row.get("date", ""), str(row.get("stadium_number", "")),
                   str(row.get("race_number", "")))
            if all(key):
                grouped[key].append(row)

    races = []
    for key, rows in grouped.items():
        if key[0] < START_DATE or len(rows) != 6:
            continue
        lanes = [str(int(num(r.get("entry_number")))) if num(r.get("entry_number")) else "" for r in rows]
        if len(set(lanes)) != 6 or "" in lanes:
            continue
        winners = [r for r in rows if num(r.get("place_number")) == 1]
        if len(winners) != 1:
            continue
        national = rank_map(rows, "national_win_rate", True)
        local = rank_map(rows, "local_win_rate", True)
        if national is None or local is None:
            continue
        course = course_rank_map(rows)
        baseline = {lane: statistics.mean([national[lane], local[lane]]) for lane in lanes}
        races.append({
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "winner": str(int(num(winners[0]["entry_number"]))),
            "baseline": baseline, "course": course,
        })
    races.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    dates = sorted({r["date"] for r in races})
    if len(dates) < 2:
        write_insufficient(races, dates, "At least two distinct validation dates are required.")
        return
    split = max(1, min(len(dates) - 1, int(len(dates) * 0.70)))
    train_dates, test_dates = set(dates[:split]), set(dates[split:])
    train_all = [r for r in races if r["date"] in train_dates]
    test_all = [r for r in races if r["date"] in test_dates]
    train = [r for r in train_all if r["course"] is not None]
    test = [r for r in test_all if r["course"] is not None]
    if len(train) < 30 or not test:
        write_insufficient(
            races, dates,
            f"Insufficient complete six-course races: train={len(train)}, test={len(test)}",
            train_dates, test_dates, len(train_all), len(test_all), len(train), len(test)
        )
        return

    leaderboard = []
    for w in WEIGHTS:
        leaderboard.append({"course_weight": w, "train_metrics": summarize(train, w)})
    chosen = max(leaderboard, key=lambda x: (
        x["train_metrics"]["top1_percent"], x["train_metrics"]["mrr"],
        x["train_metrics"]["top4_percent"], -x["course_weight"]
    ))
    weight = chosen["course_weight"]
    baseline_test = summarize(test, 0.0)
    hybrid_test = summarize(test, weight)
    baseline_all_test = summarize(test_all, 0.0)
    rows_out = []
    for race in test_all:
        eligible = race["course"] is not None
        s0 = score(race, 0.0)
        sh = score(race, weight) if eligible else None
        rows_out.append({
            "date": race["date"], "stadium_number": race["stadium_number"],
            "race_number": race["race_number"], "winner_lane": race["winner"],
            "course_feature_available": int(eligible),
            "baseline_winner_rank": s0["rank"],
            "hybrid_winner_rank": sh["rank"] if sh else "",
            "hybrid_course_weight": weight if sh else "",
        })

    result = {
        "status": "completed",
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_whole_date_split": True,
        "blend_weight_selected_on_training_only": True,
        "pre_race_course_only": True,
        "outcome_used_only_as_label": True,
        "validation_start_date": START_DATE,
        "dates": dates, "train_dates": sorted(train_dates), "test_dates": sorted(test_dates),
        "train_races_with_baseline": len(train_all), "test_races_with_baseline": len(test_all),
        "train_races_with_six_pre_race_courses": len(train),
        "test_races_with_six_pre_race_courses": len(test),
        "test_course_coverage_percent": round(100 * len(test) / len(test_all), 2) if test_all else None,
        "selected_course_weight": weight,
        "selected_train_metrics": chosen["train_metrics"],
        "test_baseline_same_course_eligible_subset": baseline_test,
        "test_hybrid_same_course_eligible_subset": hybrid_test,
        "test_hybrid_gain_percentage_points": {
            "top1": round(hybrid_test["top1_percent"] - baseline_test["top1_percent"], 2),
            "top2": round(hybrid_test["top2_percent"] - baseline_test["top2_percent"], 2),
            "top4": round(hybrid_test["top4_percent"] - baseline_test["top4_percent"], 2),
        },
        "test_baseline_all_races": baseline_all_test,
        "training_weight_leaderboard": leaderboard,
        "caveats": [
            "対象は指定開始日以降のレースのみ。締切前スナップショットのコースが6艇すべて揃うレースに限りハイブリッドを評価。",
            "同一対象レース集合でベースラインとハイブリッドを比較。全レース基準値は別掲。",
            "重みは訓練日だけで選択。テスト日での最適化は行わない。",
            "標本が少ない場合は参考値にとどめ、本番予想ロジックには採用しない。",
        ],
    }
    OUT_JSON.parent.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows_out[0]))
        writer.writeheader()
        writer.writerows(rows_out)
    print(json.dumps(result, ensure_ascii=False, indent=2))


def write_insufficient(races, dates, reason, train_dates=None, test_dates=None,
                       train_all=0, test_all=0, train_eligible=0, test_eligible=0):
    OUT_JSON.parent.mkdir(exist_ok=True)
    result = {
        "status": "insufficient_data",
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_whole_date_split": True,
        "blend_weight_selected_on_training_only": True,
        "pre_race_course_only": True,
        "outcome_used_only_as_label": True,
        "validation_start_date": START_DATE,
        "dates": dates,
        "train_dates": sorted(train_dates or []),
        "test_dates": sorted(test_dates or []),
        "train_races_with_baseline": train_all,
        "test_races_with_baseline": test_all,
        "train_races_with_six_pre_race_courses": train_eligible,
        "test_races_with_six_pre_race_courses": test_eligible,
        "test_course_coverage_percent": round(100 * test_eligible / test_all, 2) if test_all else None,
        "reason": reason,
        "caveat": "データ不足のためハイブリッド評価を実施していない。予測ロジックは変更していない。",
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = ["date", "stadium_number", "race_number", "winner_lane",
              "course_feature_available", "baseline_winner_rank",
              "hybrid_winner_rank", "hybrid_course_weight"]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        csv.DictWriter(f, fieldnames=fields).writeheader()
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
