#!/usr/bin/env python3
"""Strict forward audit for the locked official-odds backup replacement policy.

Research only. Never changes production predictions.
Policy locked from the prior exploratory split: preserve all 3 main tickets,
replace exactly 2 backup tickets with the two shortest-odds combinations
not already present in the original six tickets.
"""
from __future__ import annotations

import csv
import json
import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SNAPSHOTS = DATA / "official_trifecta_odds_snapshots.jsonl"
PREDICTIONS = Path(os.environ.get("OFFICIAL_ODDS_PREDICTIONS_PATH", str(DATA / "predictions.csv")))
RESULTS = DATA / "race_results.csv"
STAKE_PER_RACE = 600
MAX_MINUTES_TO_DEADLINE = 15.0
REPLACED_BACKUPS = 2


def parse_jst(value: str) -> datetime:
    value = value.strip().replace("Z", "+00:00")
    if "T" not in value and " " in value:
        value = value.replace(" ", "T", 1) + "+09:00"
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        from datetime import timezone, timedelta
        dt = dt.replace(tzinfo=timezone(timedelta(hours=9)))
    return dt


def read_csv(path: Path) -> dict[tuple[str, str, str], dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        return {
            (r["date"], r["stadium_number"], r["race_number"]): r
            for r in rows
        }


def candidates(row: dict[str, str]) -> list[str]:
    return [
        x.strip()
        for x in (row.get("main_candidates", "") + ";" + row.get("backup_candidates", "")).split(";")
        if x.strip()
    ]


def evaluate(rows: list[dict], replacement_count: int) -> dict:
    hits = 0
    returned = 0
    for item in rows:
        tickets = item["tickets"][:]
        if replacement_count:
            favorites = sorted(item["odds"].items(), key=lambda pair: pair[1])
            additions = [combo for combo, _ in favorites if combo not in tickets][:replacement_count]
            tickets = tickets[:3] + tickets[3:6-replacement_count] + additions
        if item["winner"] in tickets:
            hits += 1
            returned += item["payout"]
    n = len(rows)
    stake = n * STAKE_PER_RACE
    return {
        "races": n,
        "hits": hits,
        "hit_rate_pct": round(hits / n * 100, 2) if n else None,
        "return_yen": returned,
        "stake_yen": stake,
        "roi_pct": round(returned / stake * 100, 2) if stake else None,
        "profit_yen": returned - stake,
    }


def paired_bootstrap(rows: list[dict], replacement_count: int, iterations: int = 20000) -> dict:
    """Paired date-cluster ROI bootstrap; avoids treating same-day races as independent."""
    import random

    if not rows:
        return {"iterations": 0, "mean_roi_delta_pp": None, "ci95_pp": None, "cluster_count": 0}
    deltas_by_date = defaultdict(list)
    for item in rows:
        baseline_return = item["payout"] if item["winner"] in item["tickets"] else 0
        tickets = item["tickets"][:]
        favorites = sorted(item["odds"].items(), key=lambda pair: pair[1])
        additions = [combo for combo, _ in favorites if combo not in tickets][:replacement_count]
        changed = tickets[:3] + tickets[3:6-replacement_count] + additions
        changed_return = item["payout"] if item["winner"] in changed else 0
        deltas_by_date[item["date"]].append(
            (changed_return - baseline_return) / STAKE_PER_RACE * 100
        )

    dates = sorted(deltas_by_date)
    all_deltas = [value for values in deltas_by_date.values() for value in values]
    mean_delta = sum(all_deltas) / len(all_deltas)
    result = {
        "iterations": iterations if len(dates) >= 2 else 0,
        "bootstrap_unit": "date_cluster",
        "cluster_count": len(dates),
        "mean_roi_delta_pp": round(mean_delta, 2),
        "ci95_pp": None,
        "positive_races": sum(x > 0 for x in all_deltas),
        "negative_races": sum(x < 0 for x in all_deltas),
        "unchanged_races": sum(x == 0 for x in all_deltas),
    }
    # A single date cannot estimate between-date variation. Keep its result
    # descriptive rather than presenting a misleadingly narrow confidence interval.
    if len(dates) < 2:
        result["ci_note"] = "Insufficient independent date clusters for a confidence interval."
        return result

    rng = random.Random(20261206 + replacement_count + len(rows))
    cluster_count = len(dates)
    means = []
    for _ in range(iterations):
        sampled_dates = [dates[rng.randrange(cluster_count)] for _ in range(cluster_count)]
        sampled_values = [value for date in sampled_dates for value in deltas_by_date[date]]
        means.append(sum(sampled_values) / len(sampled_values))
    means.sort()
    low = means[int(iterations * 0.025)]
    high = means[min(iterations - 1, int(iterations * 0.975))]
    result["ci95_pp"] = [round(low, 2), round(high, 2)]
    return result


def high_payout_capture(rows: list[dict], replacement_count: int, threshold_yen: int) -> dict:
    """Measure whether favorite replacements retain or discard large-payout winners."""
    high = [item for item in rows if item["payout"] >= threshold_yen]
    baseline_captured = replacement_captured = newly_captured = dropped = 0
    baseline_return = replacement_return = 0
    for item in high:
        winner = item["winner"]
        original = item["tickets"]
        changed = original[:]
        if replacement_count:
            favorites = sorted(item["odds"].items(), key=lambda pair: pair[1])
            additions = [combo for combo, _ in favorites if combo not in original][:replacement_count]
            changed = original[:3] + original[3:6-replacement_count] + additions
        in_baseline = winner in original
        in_replacement = winner in changed
        baseline_captured += int(in_baseline)
        replacement_captured += int(in_replacement)
        newly_captured += int(not in_baseline and in_replacement)
        dropped += int(in_baseline and not in_replacement)
        if in_baseline:
            baseline_return += item["payout"]
        if in_replacement:
            replacement_return += item["payout"]
    return {
        "threshold_payout_yen": threshold_yen,
        "high_payout_races": len(high),
        "baseline_captured": baseline_captured,
        "replacement_captured": replacement_captured,
        "newly_captured": newly_captured,
        "dropped": dropped,
        "baseline_captured_payout_yen": baseline_return,
        "replacement_captured_payout_yen": replacement_return,
    }


def main() -> None:
    all_predictions = read_csv(PREDICTIONS)
    minimum_generated_at = os.environ.get("OFFICIAL_ODDS_MIN_GENERATED_AT")
    if minimum_generated_at:
        cutoff = parse_jst(minimum_generated_at)
        predictions = {
            key: row for key, row in all_predictions.items()
            if row.get("generated_at") and parse_jst(row["generated_at"]) >= cutoff
        }
    else:
        predictions = all_predictions
    results = read_csv(RESULTS)
    latest: dict[tuple[str, str, str], dict] = {}
    with SNAPSHOTS.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            snap = json.loads(line)
            if snap.get("mapping_verified") is not True:
                continue
            key = (str(snap["date"]), str(snap["stadium_number"]), str(snap["race_number"]))
            if key not in latest or snap["captured_at"] > latest[key]["captured_at"]:
                latest[key] = snap

    eligible = []
    exclusions = defaultdict(int)
    for key, snap in latest.items():
        pred, result = predictions.get(key), results.get(key)
        if not pred or not result:
            exclusions["missing_prediction_or_result"] += 1
            continue
        if not snap.get("odds") or len(snap["odds"]) != 120:
            exclusions["incomplete_odds"] += 1
            continue
        captured = parse_jst(snap["captured_at"])
        generated = parse_jst(pred["generated_at"])
        closed = parse_jst(snap["closed_at"])
        try:
            minutes = float(snap["minutes_to_deadline"])
        except (TypeError, ValueError):
            exclusions["invalid_deadline_minutes"] += 1
            continue
        if captured < generated:
            exclusions["odds_before_prediction"] += 1
            continue
        if captured >= closed:
            exclusions["snapshot_after_close"] += 1
            continue
        if minutes < 0 or minutes > MAX_MINUTES_TO_DEADLINE:
            exclusions["outside_15_minute_window"] += 1
            continue
        ticket_list = candidates(pred)
        if len(ticket_list) != 6:
            exclusions["invalid_six_ticket_prediction"] += 1
            continue
        eligible.append({
            "key": key,
            "date": key[0],
            "tickets": ticket_list,
            "odds": {str(k): float(v) for k, v in snap["odds"].items()},
            "winner": result["winning_combination"],
            "payout": int(float(result.get("payout_yen") or 0)),
            "minutes": minutes,
        })

    eligible.sort(key=lambda x: x["key"])
    daily = defaultdict(list)
    for item in eligible:
        daily[item["date"]].append(item)

    report = {
        "research_only": True,
        "locked_policy": "replace exactly 2 backup tickets with the two lowest-odds combinations not in original six",
        "eligibility": {
            "strict_temporal_order": "prediction_generated_at <= odds_captured_at < closed_at",
            "max_minutes_to_deadline": MAX_MINUTES_TO_DEADLINE,
            "verified_mapping_only": True,
            "required_odds_combinations": 120,
            "eligible_races": len(eligible),
            "prediction_rows_source": len(all_predictions),
            "prediction_rows_current_run": len(predictions),
            "minimum_prediction_generated_at": minimum_generated_at,
            "exclusions": dict(exclusions),
            "capture_minutes_median": round(median(x["minutes"] for x in eligible), 2) if eligible else None,
        },
        "overall": {
            "baseline": evaluate(eligible, 0),
            "locked_replace_2": evaluate(eligible, REPLACED_BACKUPS),
            "paired_bootstrap_replace_2_vs_baseline": paired_bootstrap(eligible, REPLACED_BACKUPS),
        },
        "high_payout_capture": {
            str(threshold): high_payout_capture(eligible, REPLACED_BACKUPS, threshold)
            for threshold in (10000, 30000)
        },
        "high_payout_capture_by_replacement_count": {
            str(count): {
                str(threshold): high_payout_capture(eligible, count, threshold)
                for threshold in (10000, 30000)
            }
            for count in (0, 1, 2, 3)
        },
        "replacement_count_sensitivity": {
            str(count): {
                "results": evaluate(eligible, count),
                "paired_bootstrap_vs_baseline": paired_bootstrap(eligible, count),
            }
            for count in (0, 1, 2, 3)
        },
        "by_date": {},
    }

    # Descriptive timing slices: evaluate the same frozen two-backup replacement
    # policy by how close to closing the official odds were captured. These slices
    # are diagnostics only; they do not tune or change the locked policy.
    timing_groups = defaultdict(list)
    daily_timing_groups = defaultdict(lambda: defaultdict(list))
    for item in eligible:
        minutes = item["minutes"]
        bucket = "0-5" if minutes <= 5 else "5-10" if minutes <= 10 else "10-15"
        timing_groups[bucket].append(item)
        daily_timing_groups[item["date"]][bucket].append(item)

    def timing_summary(items: list[dict]) -> dict:
        baseline = evaluate(items, 0)
        replacement = evaluate(items, REPLACED_BACKUPS)
        return {
            "races": len(items),
            "baseline": baseline,
            "locked_replace_2": replacement,
            "profit_delta_yen": replacement["profit_yen"] - baseline["profit_yen"],
            "roi_delta_pp": round(replacement["roi_pct"] - baseline["roi_pct"], 2)
                if baseline["roi_pct"] is not None and replacement["roi_pct"] is not None else None,
        }

    report["by_minutes_to_deadline"] = {
        bucket: timing_summary(items)
        for bucket, items in sorted(timing_groups.items())
    }
    report["by_date_and_minutes_to_deadline"] = {
        date: {
            bucket: timing_summary(items)
            for bucket, items in sorted(groups.items())
        }
        for date, groups in sorted(daily_timing_groups.items())
    }
    report["timing_analysis_note"] = (
        "Descriptive only. Minute buckets are not independent holdouts and must not "
        "be used to select a new policy without a separate prospective test."
    )

    for date, items in sorted(daily.items()):
        report["by_date"][date] = {
            "baseline": evaluate(items, 0),
            "locked_replace_2": evaluate(items, REPLACED_BACKUPS),
            "paired_bootstrap_replace_2_vs_baseline": paired_bootstrap(items, REPLACED_BACKUPS),
            "replacement_count_sensitivity": {
                str(count): {
                    "results": evaluate(items, count),
                    "paired_bootstrap_vs_baseline": {"iterations": 0, "bootstrap_unit": "not_applicable_within_single_date", "cluster_count": 1, "mean_roi_delta_pp": paired_bootstrap(items, count, iterations=0)["mean_roi_delta_pp"], "ci95_pp": None},
                }
                for count in (0, 1, 2, 3)
            },
        }

    output = DATA / "official_odds_locked_policy_audit.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
