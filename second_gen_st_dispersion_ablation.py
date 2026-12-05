#!/usr/bin/env python3
"""Research-only comparison of base metrics with hierarchical prior-date ST."""
import csv
import json
import statistics
from collections import defaultdict
from itertools import permutations
from pathlib import Path

import second_gen_backtest as engine

HISTORY = Path("data/racer_history.csv")
RESULTS = Path("data/race_results.csv")
OUTPUT = Path("data/second_gen_st_dispersion_ablation.csv")
SUMMARY = Path("data/second_gen_st_dispersion_ablation.json")
THRESHOLDS = (5,)
PRIOR_STRENGTH = 5.0
BASE = [
    ("national_win_rate", True, 2, 6),
    ("local_win_rate", True, 1, 6),
    ("motor_top_2_percent", True, 2, 6),
    ("average_start_timing", False, 1, 6),
    ("second_gen_exhibition_time", False, 2, 6),
]
VARIANTS = ["base_only", "base_plus_hier_t5_mean", "base_plus_hier_t5_std", "base_plus_hier_t5_combined"]


def picks(boats, variant):
    metrics = list(BASE)
    if variant != "base_only":
        parts = variant.split("_")
        threshold = int(parts[3][1:])
        kind = parts[4]
        if kind in ("mean", "combined"):
            metrics.append((f"hier_t{threshold}_mean", False, 2, 3))
        if kind in ("std", "combined"):
            metrics.append((f"hier_t{threshold}_std", False, 1, 3))
    scores = {str(i): 0 for i in range(1, 7)}
    used = 0
    for field, higher, weight, minimum in metrics:
        points = engine.rank_points(boats, field, higher, weight, minimum)
        if points:
            used += 1
            for lane, score in points.items():
                scores[lane] += score
    if used < 3:
        return None
    top = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = [(scores[a]*3 + scores[b]*2 + scores[c], a, b, c)
              for a, b, c in permutations(top, 3)]
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    main = combos[:3]
    if len(main) != 3:
        return None
    main_keys = {tuple(x[1:]) for x in main}
    backup = [
        x for x in combos
        if x[1] != main[0][1] and tuple(x[1:]) not in main_keys
    ][:3]
    if len(backup) != 3:
        return None
    return {
        "main": ";".join("-".join(x[1:]) for x in main),
        "backup": ";".join("-".join(x[1:]) for x in backup),
        "top1": top[0],
        "top4": ";".join(top),
    }


def summary(rows):
    n = len(rows)
    hits = sum(x["combo_hit"] == "1" for x in rows)
    top1 = sum(x["winner_top1"] == "1" for x in rows)
    top3 = sum(x["winner_in_top4"] == "1" for x in rows)
    settled = [x for x in rows if x["payout_yen"] != ""]
    stake = len(settled) * 600
    returned = sum(int(x["payout_yen"]) for x in settled if x["combo_hit"] == "1")
    return {
        "races": n,
        "winner_top1_percent": round(100*top1/n, 2) if n else None,
        "winner_in_top4_percent": round(100*top3/n, 2) if n else None,
        "six_ticket_hit_percent": round(100*hits/n, 2) if n else None,
        "payout_matched_races": len(settled),
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned-stake,
        "assumed_roi_percent": round(100*returned/stake, 2) if stake else None,
    }


def main():
    history = engine.read_csv(str(HISTORY))
    if not history:
        raise SystemExit("racer_history.csv is empty")
    payout_map = {
        (r.get("date", ""), str(r.get("stadium_number", "")), str(r.get("race_number", ""))):
        engine.number(r.get("payout_yen"))
        for r in engine.read_csv(str(RESULTS))
    }
    by_date = defaultdict(list)
    for row in history:
        by_date[row.get("date", "")].append(row)

    venue_course = defaultdict(list)
    racer_course = defaultdict(list)
    racer_all = defaultdict(list)
    population = []
    output = []
    for date in sorted(by_date):
        today = by_date[date]
        # The prior-date population is fixed for the whole target date.
        # Cache its moments once instead of rescanning all historical STs per boat.
        pop_mean = statistics.mean(population) if population else 0.17
        pop_std = statistics.pstdev(population) if len(population) >= 2 else 0.04
        races = defaultdict(list)
        for row in today:
            races[(str(row.get("stadium_number", "")), str(row.get("race_number", "")))].append(row)
        daily_rows = []
        for (venue, race_no), rows in sorted(races.items()):
            actual = engine.winning_combo(rows)
            if not actual:
                continue
            boats = {}
            for row in rows:
                lane = engine.lane_key(row.get("entry_number"))
                racer = str(row.get("racer_number", "")).strip()
                course = engine.lane_key(row.get("snapshot_course_number")) or lane
                if not lane or not racer:
                    continue
                boat = dict(row)
                boat["second_gen_exhibition_time"] = engine.number(row.get("snapshot_exhibition_time"))
                levels = [
                    venue_course[(racer, venue, course)] if course else [],
                    racer_course[(racer, course)] if course else [],
                    racer_all[racer],
                    population,
                ]
                level_moments = {}
                for threshold in THRESHOLDS:
                    chosen = population
                    for values in levels:
                        if len(values) >= threshold:
                            chosen = values
                            break
                    cache_key = id(chosen)
                    if cache_key not in level_moments:
                        level_n = len(chosen)
                        level_moments[cache_key] = (
                            level_n,
                            sum(chosen),
                            statistics.pstdev(chosen) if level_n >= 2 else pop_std,
                        )
                    n, chosen_sum, chosen_std = level_moments[cache_key]
                    mean = (chosen_sum + PRIOR_STRENGTH*pop_mean)/(n+PRIOR_STRENGTH)
                    std = (chosen_std*n + PRIOR_STRENGTH*pop_std)/(n+PRIOR_STRENGTH)
                    boat[f"hier_t{threshold}_mean"] = mean
                    boat[f"hier_t{threshold}_std"] = std
                boats[lane] = boat
            if len(boats) != 6:
                continue
            all_picks = {name: picks(boats, name) for name in VARIANTS}
            if any(v is None for v in all_picks.values()):
                continue
            payout = payout_map.get((date, venue, race_no))
            winner_lane = actual.split("-")[0]
            for name, pick in all_picks.items():
                combos = (pick["main"] + ";" + pick["backup"]).split(";")
                daily_rows.append({
                    "date": date, "stadium_number": venue, "race_number": race_no,
                    "variant": name, "main_candidates": pick["main"],
                    "backup_candidates": pick["backup"], "top1_candidate": pick["top1"],
                    "top4_candidates": pick["top4"], "winning_combination": actual,
                    "winner_top1": "1" if pick["top1"] == winner_lane else "0",
                    "winner_in_top4": "1" if winner_lane in pick["top4"].split(";") else "0",
                    "combo_hit": "1" if actual in combos else "0",
                    "payout_yen": int(payout) if payout is not None else "",
                })
        output.extend(daily_rows)
        # Add this date's outcomes only after all target races on the date are scored.
        for row in today:
            racer = str(row.get("racer_number", "")).strip()
            st = engine.number(row.get("result_start_timing"))
            course = engine.lane_key(row.get("course_number"))
            venue = str(row.get("stadium_number", ""))
            place = engine.number(row.get("place_number"))
            if not racer or st is None or not 0 < st <= 1 or place is None or not 1 <= place <= 6:
                continue
            racer_all[racer].append(st)
            population.append(st)
            if course:
                racer_course[(racer, course)].append(st)
                venue_course[(racer, venue, course)].append(st)

    fields = [
        "date", "stadium_number", "race_number", "variant", "main_candidates",
        "backup_candidates", "top1_candidate", "top4_candidates", "winning_combination",
        "winner_top1", "winner_in_top4", "combo_hit", "payout_yen",
    ]
    engine.write_csv(str(OUTPUT), fields, output)
    by_variant = {name: summary([x for x in output if x["variant"] == name]) for name in VARIANTS}
    counts = {x["races"] for x in by_variant.values()}
    # Whole-date chronological split; later dates remain untouched during feature definition.
    dates = sorted(by_date)
    train_count = max(1, min(len(dates) - 1, int(len(dates) * 0.70)))
    train_dates, test_dates = set(dates[:train_count]), set(dates[train_count:])
    forward = {}
    for name in VARIANTS:
        variant_rows = [x for x in output if x["variant"] == name]
        forward[name] = {
            "train_dates": [min(train_dates), max(train_dates)],
            "test_dates": [min(test_dates), max(test_dates)],
            "train": summary([x for x in variant_rows if x["date"] in train_dates]),
            "test": summary([x for x in variant_rows if x["date"] in test_dates]),
        }
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_date_only": True,
        "same_day_results_excluded": True,
        "pre_race_course_only": True,
        "history_rows": len(history),
        "target_dates": len(by_date),
        "paired_races": next(iter(counts)) if len(counts) == 1 else 0,
        "variants": by_variant,
        "chronological_forward_validation": {
            "strict_whole_date_split": True,
            "train_only_dates": sorted(train_dates),
            "untouched_later_dates": sorted(test_dates),
            "train_fraction": 0.70,
            "variants": forward,
        },
        "definitions": {
            "base_only": "national/local win rate + motor top-2 + pre-race average ST + timestamped exhibition time",
            "hierarchical": "base metrics plus shrunk prior ST mean, shrunk prior ST standard deviation, or both; std-only excludes mean",
            "std_only": "isolates whether prior ST dispersion adds value without the prior ST mean",
            "thresholds": list(THRESHOLDS),
            "prior_strength": PRIOR_STRENGTH,
            "tickets": "3 main + 3 backup, 100 yen each; hypothetical only",
        },
        "caveats": [
            "Short-window exploratory comparison; ranking and six-ticket payout results are not proof of future ROI.",
            "All variants are paired on the same complete race set.",
            "The hierarchy uses only earlier dates; pre-race course snapshot is preferred and entry lane is fallback.",
            "ST mean and standard deviation are exploratory fixed-weight ranking features, not optimized on a holdout set.",
            "The standard-deviation-only variant is research-only and is not used in live predictions.",
            "The later chronological date block is evaluated once and must not be used to tune weights.",
        ],
    }
    SUMMARY.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["paired_races"]:
        raise SystemExit("No common paired races across hierarchical ST combinations")


if __name__ == "__main__":
    main()
