#!/usr/bin/env python3
"""Research-only risk and variance audit for chronological second-gen backtests.

Uses the already generated, paired backtest rows. It does not change live picks.
Each race is treated as a hypothetical fixed 600-yen six-ticket portfolio.
"""
import csv
import json
import math
import os
import random
import statistics
from collections import defaultdict

INPUT = "data/second_gen_backtest.csv"
SUMMARY = "data/second_gen_risk_audit.json"
DAILY = "data/second_gen_risk_audit_daily.csv"
STAKE = 600
BOOTSTRAPS = 5000
SEED = 20261202


def num(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def percentile(values, p):
    if not values:
        return None
    ordered = sorted(values)
    pos = (len(ordered) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)


def summarize(rows, model):
    selected = [r for r in rows if r["model"] == model]
    selected.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    if not selected:
        return {"model": model, "races": 0}

    net = [r["return_yen"] - STAKE for r in selected]
    returns = [r["return_yen"] for r in selected]
    cumulative = 0
    peak = 0
    max_drawdown = 0
    max_losing_streak = 0
    losing_streak = 0
    for value in net:
        cumulative += value
        peak = max(peak, cumulative)
        max_drawdown = max(max_drawdown, peak - cumulative)
        if value < 0:
            losing_streak += 1
            max_losing_streak = max(max_losing_streak, losing_streak)
        else:
            losing_streak = 0

    total_return = sum(returns)
    total_stake = len(selected) * STAKE
    rng = random.Random(SEED)
    boot_roi = []
    boot_mean_net = []
    n = len(net)
    for _ in range(BOOTSTRAPS):
        sample = [net[rng.randrange(n)] for _ in range(n)]
        sample_profit = sum(sample)
        boot_mean_net.append(sample_profit / n)
        boot_roi.append((sample_profit + total_stake) / total_stake * 100)

    sorted_returns = sorted(returns, reverse=True)
    daily_groups = defaultdict(list)
    for row in selected:
        daily_groups[row["date"]].append(row)

    daily_rows = []
    for date, day in sorted(daily_groups.items()):
        day_return = sum(r["return_yen"] for r in day)
        day_stake = len(day) * STAKE
        daily_rows.append({
            "date": date,
            "model": model,
            "races": len(day),
            "hits": sum(r["return_yen"] > 0 for r in day),
            "hit_rate_percent": round(sum(r["return_yen"] > 0 for r in day) / len(day) * 100, 2),
            "stake_yen": day_stake,
            "return_yen": day_return,
            "profit_yen": day_return - day_stake,
            "roi_percent": round(day_return / day_stake * 100, 2),
        })

    positive_days = sum(r["profit_yen"] > 0 for r in daily_rows)

    # Resample whole dates, not individual races, to preserve within-day dependence.
    date_groups = list(daily_groups.values())
    cluster_rng = random.Random(SEED + 1)
    cluster_roi = []
    for _ in range(BOOTSTRAPS):
        sampled_days = [date_groups[cluster_rng.randrange(len(date_groups))]
                        for _ in range(len(date_groups))]
        sampled_races = [race for day in sampled_days for race in day]
        sampled_stake = len(sampled_races) * STAKE
        sampled_return = sum(r["return_yen"] for r in sampled_races)
        if sampled_stake:
            cluster_roi.append(sampled_return / sampled_stake * 100)

    leave_one_date_out = []
    for omitted_date in sorted(daily_groups):
        retained = [r for r in selected if r["date"] != omitted_date]
        retained_stake = len(retained) * STAKE
        retained_return = sum(r["return_yen"] for r in retained)
        leave_one_date_out.append({
            "omitted_date": omitted_date,
            "races": len(retained),
            "profit_yen": retained_return - retained_stake,
            "roi_percent": round(retained_return / retained_stake * 100, 2)
            if retained_stake else None,
        })

    return {
        "model": model,
        "races": n,
        "dates": len(daily_rows),
        "assumed_stake_per_race_yen": STAKE,
        "assumed_stake_yen": total_stake,
        "assumed_return_yen": total_return,
        "assumed_profit_yen": total_return - total_stake,
        "assumed_roi_percent": round(total_return / total_stake * 100, 2),
        "hit_races": sum(x > 0 for x in returns),
        "hit_rate_percent": round(sum(x > 0 for x in returns) / n * 100, 2),
        "mean_profit_per_race_yen": round(statistics.mean(net), 2),
        "median_profit_per_race_yen": round(statistics.median(net), 2),
        "max_drawdown_yen": int(max_drawdown),
        "max_consecutive_miss_races": max_losing_streak,
        "positive_days": positive_days,
        "positive_day_rate_percent": round(positive_days / len(daily_rows) * 100, 2) if daily_rows else 0,
        "largest_single_return_yen": max(returns),
        "top_1_return_share_percent": round(sorted_returns[0] / total_return * 100, 2) if total_return > 0 else None,
        "top_3_return_share_percent": round(sum(sorted_returns[:3]) / total_return * 100, 2) if total_return > 0 else None,
        "bootstrap": {
            "replicates": BOOTSTRAPS,
            "seed": SEED,
            "roi_percentile_95_percent": [
                round(percentile(boot_roi, 0.025), 2),
                round(percentile(boot_roi, 0.975), 2),
            ],
            "mean_profit_per_race_yen_percentile_95": [
                round(percentile(boot_mean_net, 0.025), 2),
                round(percentile(boot_mean_net, 0.975), 2),
            ],
            "warning": "IID race-level bootstrap; does not model dependence by date, venue, weather, or race meeting.",
        },
        "date_cluster_bootstrap": {
            "replicates": BOOTSTRAPS,
            "seed": SEED + 1,
            "clusters": len(date_groups),
            "roi_percentile_95_percent": [
                round(percentile(cluster_roi, 0.025), 2),
                round(percentile(cluster_roi, 0.975), 2),
            ],
            "warning": "Whole-date cluster bootstrap preserves within-day dependence but has few date clusters; interval is exploratory.",
        },
        "leave_one_date_out": leave_one_date_out,
        "leave_one_date_out_roi_range_percent": [
            min(x["roi_percent"] for x in leave_one_date_out),
            max(x["roi_percent"] for x in leave_one_date_out),
        ] if leave_one_date_out else [None, None],
    }, daily_rows


def main():
    if not os.path.exists(INPUT):
        raise SystemExit(f"Missing input: {INPUT}")
    with open(INPUT, newline="", encoding="utf-8-sig") as f:
        source = list(csv.DictReader(f))
    required = {"date", "stadium_number", "race_number", "model", "combo_hit", "payout_yen"}
    if not source or not required.issubset(source[0]):
        raise SystemExit("Backtest CSV is empty or missing required columns")

    seen = set()
    rows = []
    for r in source:
        model = r.get("model", "")
        if model not in {"baseline", "second_gen"}:
            continue
        key = (r.get("date", ""), r.get("stadium_number", ""), r.get("race_number", ""), model)
        if key in seen:
            raise SystemExit(f"Duplicate model/race row: {key}")
        seen.add(key)
        payout = num(r.get("payout_yen"))
        if payout is None:
            continue
        hit = r.get("combo_hit") == "1"
        if hit and payout <= 0:
            raise SystemExit(f"Winning ticket has invalid payout: {key}")
        rows.append({
            "date": r["date"],
            "stadium_number": r["stadium_number"],
            "race_number": r["race_number"],
            "model": model,
            "return_yen": int(round(payout)) if hit else 0,
        })

    summaries = {}
    daily_all = []
    for model in ("baseline", "second_gen"):
        summary, daily = summarize(rows, model)
        summaries[model] = summary
        daily_all.extend(daily)

    if not summaries["baseline"].get("races") or not summaries["second_gen"].get("races"):
        raise SystemExit("Both models need settled races for paired risk audit")
    if summaries["baseline"]["races"] != summaries["second_gen"]["races"]:
        raise SystemExit("Baseline and second-gen race counts are not paired")

    output = {
        "method": "chronological_backtest_fixed_600_yen_per_race",
        "research_only": True,
        "does_not_change_live_predictions": True,
        "hypothetical_only_not_actual_bets": True,
        "same_race_set_for_both_models": True,
        "stake_yen_per_race": STAKE,
        "bootstrap_method": "race-level percentile bootstrap with fixed seed",
        "caveats": [
            "Short historical window; risk estimates are exploratory.",
            "Race-level IID bootstrap ignores same-day and same-venue dependence; date-cluster bootstrap is also reported.",
            "Date-cluster bootstrap has only a small number of day clusters and remains exploratory.",
            "High-payout concentration can make ROI highly unstable.",
            "No staking policy is recommended from this report alone.",
        ],
        "models": summaries,
    }
    with open(SUMMARY, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    fields = ["date", "model", "races", "hits", "hit_rate_percent", "stake_yen",
              "return_yen", "profit_yen", "roi_percent"]
    with open(DAILY, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(daily_all)
    print("Research-only risk audit complete.")
    for model, item in summaries.items():
        print(
            f"{model}: races={item['races']} ROI={item['assumed_roi_percent']}% "
            f"max_drawdown={item['max_drawdown_yen']} yen "
            f"max_miss_streak={item['max_consecutive_miss_races']} "
            f"bootstrap_ROI_95={item['bootstrap']['roi_percentile_95_percent']}"
        )


if __name__ == "__main__":
    main()
