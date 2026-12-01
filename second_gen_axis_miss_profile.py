#!/usr/bin/env python3
"""Research-only profile of the actual winner versus the predicted first-place axis."""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PREDICTIONS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_axis_miss_profile.json")
OUT_CSV = Path("data/second_gen_axis_miss_profile.csv")
VARIANT = "base_only"
HIGH_PAYOUT = 10000
FEATURES = {
    "national_win_rate": ("national_win_rate", "higher"),
    "local_win_rate": ("local_win_rate", "higher"),
    "motor_top_2_percent": ("motor_top_2_percent", "higher"),
    "average_start_timing": ("average_start_timing", "lower"),
    "pre_race_start_timing": ("snapshot_start_timing", "lower"),
    "exhibition_time": ("snapshot_exhibition_time", "lower"),
}


def num(v):
    try:
        if v is None or str(v).strip() == "":
            return None
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def key(r):
    return (r.get("date", ""), str(r.get("stadium_number", "")),
            str(r.get("race_number", "")))


def read(path):
    if not path.exists():
        raise SystemExit(f"Missing input: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def value(row, feature):
    source, _ = FEATURES[feature]
    if feature == "pre_race_start_timing":
        x = num(row.get("snapshot_start_timing"))
        return x if x is not None else num(row.get("race_preview_start_timing"))
    if feature == "exhibition_time":
        x = num(row.get("snapshot_exhibition_time"))
        return x if x is not None else num(row.get("race_preview_exhibition_time"))
    return num(row.get(source))


def mean(xs):
    return round(statistics.mean(xs), 4) if xs else None


def rate(n, d):
    return round(100 * n / d, 2) if d else None


def summarize(rows):
    result = {"races": len(rows)}
    for feature, (_, direction) in FEATURES.items():
        diffs = [r[feature + "_winner_minus_axis"] for r in rows
                 if r.get(feature + "_winner_minus_axis") is not None]
        better = sum(r[feature + "_winner_better"] == 1 for r in rows
                     if r.get(feature + "_winner_better") is not None)
        result[feature + "_paired_n"] = len(diffs)
        result[feature + "_winner_minus_axis_mean"] = mean(diffs)
        result[feature + "_winner_better_count"] = better
        result[feature + "_winner_better_percent"] = rate(better, len(diffs))
    result["six_ticket_hits"] = sum(r.get("six_ticket_hit") == 1 for r in rows)
    result["axis_miss_races"] = sum(r.get("axis_miss") == 1 for r in rows)
    for rank in range(1, 5):
        result[f"winner_top4_rank_{rank}_count"] = sum(
            r.get("winner_top4_rank") == rank for r in rows
        )
    for name in ("winner_in_top4", "winner_pre_race_course_known",
                 "axis_pre_race_course_known", "winner_course_changed",
                 "axis_course_changed"):
        count = sum(r.get(name) == 1 for r in rows)
        result[name + "_count"] = count
        result[name + "_percent"] = rate(count, len(rows))
    return result


def main():
    history_rows = read(HISTORY)
    prediction_rows = read(PREDICTIONS)
    history = defaultdict(list)
    for row in history_rows:
        if all(key(row)):
            history[key(row)].append(row)

    races, seen = [], set()
    for pred in prediction_rows:
        if pred.get("variant") != VARIANT:
            continue
        k = key(pred)
        if k in seen:
            continue
        seen.add(k)
        field = history.get(k, [])
        if len(field) < 6:
            continue
        payout = num(pred.get("payout_yen"))
        if payout is None:
            continue
        try:
            axis_lane = str(int(float(pred.get("top1_candidate", ""))))
        except (TypeError, ValueError):
            continue
        winner = next((r for r in field if num(r.get("place_number")) == 1), None)
        axis = next((r for r in field if num(r.get("entry_number")) == float(axis_lane)), None)
        if winner is None or axis is None:
            continue
        axis_correct = str(int(float(winner.get("entry_number")))) == axis_lane
        top4 = {x.strip() for x in (pred.get("top4_candidates") or "").split(";") if x.strip()}
        winner_lane = str(int(float(winner.get("entry_number"))))
        top4_list = [x.strip() for x in (pred.get("top4_candidates") or "").split(";") if x.strip()]
        winner_top4_rank = top4_list.index(winner_lane) + 1 if winner_lane in top4_list else None
        winning_combo = pred.get("winning_combination", "")
        all_tickets = [x.strip() for x in (pred.get("main_candidates", "") + ";" + pred.get("backup_candidates", "")).split(";") if x.strip()]
        six_ticket_hit = int(winning_combo in all_tickets)
        row = {
            "date": k[0], "stadium_number": k[1], "race_number": k[2],
            "payout_yen": int(payout), "high_payout": int(payout >= HIGH_PAYOUT),
            "axis_lane": axis_lane, "winner_lane": winner_lane,
            "axis_correct": int(axis_correct), "axis_miss": int(not axis_correct),
            "six_ticket_hit": six_ticket_hit,
            "winner_in_top4": int(winner_lane in top4),
            "winner_top4_rank": winner_top4_rank,
        }
        for feature, (_, direction) in FEATURES.items():
            av, wv = value(axis, feature), value(winner, feature)
            diff = round(wv - av, 5) if av is not None and wv is not None else None
            row[feature + "_axis"] = av
            row[feature + "_winner"] = wv
            row[feature + "_winner_minus_axis"] = diff
            row[feature + "_winner_better"] = (
                int(wv > av) if direction == "higher" and diff is not None else
                int(wv < av) if direction == "lower" and diff is not None else None
            )
        def precourse(r):
            x = num(r.get("snapshot_course_number"))
            return x if x is not None else num(r.get("race_preview_course_number"))
        ac, wc = precourse(axis), precourse(winner)
        ae, we = num(axis.get("entry_number")), num(winner.get("entry_number"))
        row["axis_pre_race_course"] = ac
        row["winner_pre_race_course"] = wc
        row["axis_pre_race_course_known"] = int(ac is not None)
        row["winner_pre_race_course_known"] = int(wc is not None)
        row["axis_course_changed"] = int(ac != ae) if ac is not None and ae is not None else None
        row["winner_course_changed"] = int(wc != we) if wc is not None and we is not None else None
        row["axis_pre_race_course_known"] = int(ac is not None)
        row["winner_pre_race_course_known"] = int(wc is not None)
        races.append(row)

    groups = {
        "all_races": races,
        "high_payout_all": [r for r in races if r["high_payout"]],
        "high_payout_axis_misses_unhit": [r for r in races if r["high_payout"] and r["axis_miss"] and not r["six_ticket_hit"]],
        "high_payout_axis_misses_but_hit": [r for r in races if r["high_payout"] and r["axis_miss"] and r["six_ticket_hit"]],
        "high_payout_axis_correct": [r for r in races if r["high_payout"] and not r["axis_miss"]],
        "below_10000_axis_misses": [r for r in races if not r["high_payout"] and r["axis_miss"]],
    }
    summary = {name: summarize(group) for name, group in groups.items()}
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_descriptive": True,
        "pre_race_predictor_fields_only": True,
        "variant": VARIANT,
        "high_payout_threshold_yen": HIGH_PAYOUT,
        "matched_races": len(races),
        "groups": summary,
        "definitions": {
            "winner_minus_axis": "Actual winner's pre-race metric minus predicted axis's pre-race metric; direction of better is separately defined per metric.",
            "course_change": "Pre-race snapshot/preview course differs from entry lane; actual finishing course is not used.",
            "winner_in_top4": "Actual winner's entry lane was included in the model's pre-race top-four candidate list."
        },
        "caveats": [
            "Actual winner and payout are outcome labels only, not predictor inputs.",
            "Axis-miss groups separate cases rescued by a backup ticket from cases where all six tickets missed.",
            "Snapshot fields fall back to race-preview fields; missing paired values are excluded per metric.",
            "Descriptive retrospective comparison, not a validated predictor or profitability claim.",
            "No main.py or live ticket/prediction logic is modified."
        ]
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        fields = list(races[0])
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(races)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
