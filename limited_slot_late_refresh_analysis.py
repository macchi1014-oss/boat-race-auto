#!/usr/bin/env python3
"""Research-only evaluation of replacing one or two backup tickets with late-shadow candidates.

No live prediction, staking, or production files are modified.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/official_beforeinfo_late_shadow_history.csv")
OUTPUT_JSON = Path("data/limited_slot_late_refresh_analysis.json")
OUTPUT_CSV = Path("data/limited_slot_late_refresh_races.csv")


def split_candidates(value):
    return [item.strip() for item in str(value or "").split(";") if item.strip() and item.strip().lower() != "nan"]


def unique_in_order(values):
    result = []
    for value in values:
        if value not in result:
            result.append(value)
    return result


def limited_slot_candidates(baseline_main, baseline_backup, shadow_backup, slots):
    """Keep all three main tickets; replace only 1 or 2 backup positions."""
    main = split_candidates(baseline_main)
    backup = split_candidates(baseline_backup)
    shadow = split_candidates(shadow_backup)
    if len(main) != 3 or len(backup) != 3 or slots not in (1, 2):
        return []
    if len(set(main + backup)) != 6:
        return []

    kept_backup = 3 - slots
    picks = main + backup[:kept_backup]
    for candidate in shadow:
        if candidate not in picks and len(picks) < 6:
            picks.append(candidate)

    # If shadow candidates do not provide enough unique tickets, fill from the
    # remaining baseline backup order, then any remaining shadow backup order.
    for candidate in backup[kept_backup:] + shadow:
        if candidate not in picks and len(picks) < 6:
            picks.append(candidate)
    picks = unique_in_order(picks)
    return picks if len(picks) == 6 else []


def as_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def race_key(row):
    return (row.get("date", ""), str(row.get("stadium_number", "")), str(row.get("race_number", "")))


def latest_current_policy_rows(rows):
    latest = {}
    for row in rows:
        if row.get("baseline_source", "").strip() not in ("race_snapshot", "predictions_csv"):
            continue
        key = race_key(row)
        previous = latest.get(key)
        stamp = row.get("snapshot_at", "")
        if previous is None or stamp > previous.get("snapshot_at", ""):
            latest[key] = row
    return list(latest.values())


def build_evaluation_rows(history_rows):
    result = []
    for row in latest_current_policy_rows(history_rows):
        winning = row.get("winning_combination", "").strip()
        if not winning or not row.get("payout_yen"):
            continue
        payout = as_float(row.get("payout_yen"))
        base_main = split_candidates(row.get("baseline_main_candidates"))
        base_backup = split_candidates(row.get("baseline_backup_candidates"))
        shadow_backup = split_candidates(row.get("shadow_backup_candidates"))
        baseline_picks = base_main + base_backup
        if len(base_main) != 3 or len(base_backup) != 3 or len(set(baseline_picks)) != 6:
            continue

        evaluated = dict(row)
        evaluated["baseline_picks"] = baseline_picks
        evaluated["baseline_return_calc"] = payout if winning in baseline_picks else 0.0
        evaluated["baseline_hit_calc"] = int(winning in baseline_picks)
        for slots in (1, 2):
            picks = limited_slot_candidates(
                row.get("baseline_main_candidates"),
                row.get("baseline_backup_candidates"),
                row.get("shadow_backup_candidates"),
                slots,
            )
            if len(picks) != 6:
                raise ValueError(f"Could not build six unique picks for {race_key(row)} / {slots} slots")
            evaluated[f"limited{slots}_picks"] = picks
            evaluated[f"limited{slots}_return"] = payout if winning in picks else 0.0
            evaluated[f"limited{slots}_hit"] = int(winning in picks)
        evaluated["baseline_return"] = as_float(row.get("baseline_return_yen"))
        evaluated["baseline_hit"] = int(as_float(row.get("baseline_hit")))
        result.append(evaluated)
    return result


def summarize(rows, hit_key, return_key):
    count = len(rows)
    stake = count * 600
    hits = sum(int(row[hit_key]) for row in rows)
    returned = sum(as_float(row[return_key]) for row in rows)
    return {
        "races": count,
        "hits": hits,
        "hit_rate_percent": round(hits / count * 100, 3) if count else 0.0,
        "stake_yen": stake,
        "return_yen": round(returned, 2),
        "profit_yen": round(returned - stake, 2),
        "roi_percent": round(returned / stake * 100, 3) if stake else 0.0,
    }


def delta_diagnostics(rows, variant_return_key, variant_hit_key):
    deltas = [as_float(row[variant_return_key]) - as_float(row["baseline_return"]) for row in rows]
    top5_positive = sum(sorted((value for value in deltas if value > 0), reverse=True)[:5])
    daily = defaultdict(float)
    for row, delta in zip(rows, deltas):
        daily[row.get("date", "")] += delta
    return {
        "return_delta_yen": round(sum(deltas), 2),
        "top_five_positive_race_deltas_yen": round(top5_positive, 2),
        "return_delta_excluding_top_five_positive_races_yen": round(sum(deltas) - top5_positive, 2),
        "new_only_hits": sum(int(row[variant_hit_key]) == 1 and int(row["baseline_hit"]) == 0 for row in rows),
        "baseline_only_hits": sum(int(row[variant_hit_key]) == 0 and int(row["baseline_hit"]) == 1 for row in rows),
        "both_hit": sum(int(row[variant_hit_key]) == 1 and int(row["baseline_hit"]) == 1 for row in rows),
        "neither_hit": sum(int(row[variant_hit_key]) == 0 and int(row["baseline_hit"]) == 0 for row in rows),
        "positive_days": sum(value > 0 for value in daily.values()),
        "negative_days": sum(value < 0 for value in daily.values()),
        "flat_days": sum(value == 0 for value in daily.values()),
        "days": len(daily),
    }


def time_window(minutes):
    value = as_float(minutes, -1)
    if value < 2:
        return "<2"
    if value < 5:
        return "2-5"
    if value < 10:
        return "5-10"
    if value < 15:
        return "10-15"
    if value < 20:
        return "15-20"
    return ">=20"


def evaluate(history_rows):
    rows = build_evaluation_rows(history_rows)
    variants = {
        "baseline": ("baseline_hit", "baseline_return"),
        "limited_one_backup_slot": ("limited1_hit", "limited1_return"),
        "limited_two_backup_slots": ("limited2_hit", "limited2_return"),
    }
    overall = {}
    for name, (hit_key, return_key) in variants.items():
        overall[name] = summarize(rows, hit_key, return_key)
    diagnostics = {
        "limited_one_backup_slot": delta_diagnostics(rows, "limited1_return", "limited1_hit"),
        "limited_two_backup_slots": delta_diagnostics(rows, "limited2_return", "limited2_hit"),
    }

    grouped = defaultdict(list)
    for row in rows:
        grouped[time_window(row.get("minutes_left"))].append(row)
    windows = {}
    for window, group in grouped.items():
        windows[window] = {
            "baseline": summarize(group, "baseline_hit", "baseline_return"),
            "limited_one_backup_slot": summarize(group, "limited1_hit", "limited1_return"),
            "limited_two_backup_slots": summarize(group, "limited2_hit", "limited2_return"),
            "one_slot_delta": delta_diagnostics(group, "limited1_return", "limited1_hit"),
            "two_slot_delta": delta_diagnostics(group, "limited2_return", "limited2_hit"),
        }

    return {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "live_prediction_model_changed": False,
        "method": {
            "baseline": "Keep baseline main3 + baseline backup3.",
            "limited_one_backup_slot": "Keep baseline main3 + first 2 baseline backups; replace backup3 with first distinct shadow backup candidate.",
            "limited_two_backup_slots": "Keep baseline main3 + first baseline backup; replace backup2 and backup3 with first 2 distinct shadow backup candidates.",
            "fallback": "If shadow backup candidates cannot fill six unique tickets, fill from remaining baseline backup order, then remaining shadow backup order.",
            "stake": "Six trifecta tickets at 100 yen each per race; fixed 600 yen stake.",
            "cohort": "Explicit baseline_source only; latest snapshot event per race; settled rows only.",
        },
        "counts": {
            "current_policy_unique_races": len(latest_current_policy_rows(history_rows)),
            "settled_paired_races": len(rows),
            "source_counts": {
                source: sum(row.get("baseline_source", "").strip() == source for row in history_rows)
                for source in ("race_snapshot", "predictions_csv")
            },
            "dates": len({row.get("date", "") for row in rows}),
        },
        "overall": overall,
        "delta_vs_baseline": diagnostics,
        "by_minutes_left": windows,
        "decision": "research_only_no_adoption",
    }, rows


def main():
    with INPUT.open(encoding="utf-8-sig", newline="") as handle:
        history = list(csv.DictReader(handle))
    report, rows = evaluate(history)
    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUTPUT_CSV.open("w", encoding="utf-8-sig", newline="") as handle:
        fields = [
            "date", "stadium_number", "race_number", "baseline_source", "snapshot_at",
            "minutes_left", "winning_combination", "payout_yen", "baseline_hit",
            "baseline_return", "limited1_hit", "limited1_return", "limited1_picks",
            "limited2_hit", "limited2_return", "limited2_picks",
        ]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            output = {key: row.get(key, "") for key in fields}
            output["limited1_picks"] = ";".join(row["limited1_picks"])
            output["limited2_picks"] = ";".join(row["limited2_picks"])
            writer.writerow(output)
    print(json.dumps({"counts": report["counts"], "overall": report["overall"],
                      "delta_vs_baseline": report["delta_vs_baseline"],
                      "by_minutes_left": report["by_minutes_left"]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
