#!/usr/bin/env python3
"""Date-cluster robustness audit for the frozen racer top-three residual holdout."""
import csv, json, random
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/racer_top3_residual_forward.csv")
OUT_JSON = Path("data/racer_top3_residual_cluster_audit.json")
OUT_CSV = Path("data/racer_top3_residual_daily_audit.csv")
BOOTSTRAPS = 20000
SEED = 20261230

def read_rows():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def summarize(rows):
    n = len(rows)
    cand_hits = sum(int(r["hit"]) for r in rows)
    base_hits = sum(int(r["baseline_hit"]) for r in rows)
    cand_return = sum(int(r["return"]) for r in rows)
    base_return = sum(int(r["baseline_return"]) for r in rows)
    stake = n * 600
    return {
        "races": n,
        "candidate_hit_rate_percent": round(100*cand_hits/n, 4) if n else None,
        "baseline_hit_rate_percent": round(100*base_hits/n, 4) if n else None,
        "hit_delta_points": round(100*(cand_hits-base_hits)/n, 4) if n else None,
        "candidate_roi_percent": round(100*cand_return/stake, 4) if stake else None,
        "baseline_roi_percent": round(100*base_return/stake, 4) if stake else None,
        "roi_delta_points": round(100*(cand_return-base_return)/stake, 4) if stake else None,
        "candidate_profit_yen": cand_return-stake,
        "baseline_profit_yen": base_return-stake,
    }

def main():
    rows = read_rows()
    days = defaultdict(list)
    for r in rows:
        days[r["date"]].append(r)
    dates = sorted(days)
    if len(dates) < 5:
        raise SystemExit(f"Need at least 5 test dates; found {len(dates)}")
    daily = []
    for d in dates:
        s = summarize(days[d])
        daily.append({"date": d, **s})
    rng = random.Random(SEED)
    boot_hit, boot_roi = [], []
    for _ in range(BOOTSTRAPS):
        sample_dates = [rng.choice(dates) for _ in dates]
        sample = [r for d in sample_dates for r in days[d]]
        s = summarize(sample)
        boot_hit.append(s["hit_delta_points"])
        boot_roi.append(s["roi_delta_points"])
    def interval(values):
        values = sorted(values)
        return [round(values[int(.025*(len(values)-1))], 4),
                round(values[int(.975*(len(values)-1))], 4)]
    full = summarize(rows)
    positive_hit_days = sum(x["hit_delta_points"] > 0 for x in daily)
    positive_roi_days = sum(x["roi_delta_points"] > 0 for x in daily)
    loo = []
    for excluded in dates:
        s = summarize([r for d in dates if d != excluded for r in days[d]])
        loo.append({"excluded_date": excluded, **s})
    result = {
        "research_only": True,
        "source": str(SOURCE),
        "bootstrap_unit": "calendar date cluster; resample dates with replacement",
        "bootstrap_replicates": BOOTSTRAPS,
        "seed": SEED,
        "overall": full,
        "date_clusters": len(dates),
        "positive_hit_delta_days": positive_hit_days,
        "positive_roi_delta_days": positive_roi_days,
        "hit_delta_cluster_bootstrap_95_percentile_interval": interval(boot_hit),
        "roi_delta_cluster_bootstrap_95_percentile_interval": interval(boot_roi),
        "leave_one_date_out": loo,
        "interpretation": "Exploratory only. Nine date clusters are too few for a firm inference; ROI is payout-sensitive. No production change."
    }
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(daily[0]))
        w.writeheader()
        w.writerows(daily)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
