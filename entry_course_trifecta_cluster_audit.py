#!/usr/bin/env python3
"""Date-cluster robustness audit for entry-course imputation shadow results."""
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/entry_course_trifecta_shadow_predictions.csv")
OUT = Path("data/entry_course_trifecta_cluster_audit.json")
BOOTSTRAPS = 20000
SEED = 20261230


def read_rows():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def summarize(rows):
    n = len(rows)
    if not n:
        return {"races": 0, "hit_delta_points": None, "roi_delta_points": None}
    bh = sum(int(r["baseline_hit"]) for r in rows)
    ch = sum(int(r["candidate_hit"]) for r in rows)
    br = sum(int(r["payout"]) for r in rows if int(r["baseline_hit"]))
    cr = sum(int(r["payout"]) for r in rows if int(r["candidate_hit"]))
    return {
        "races": n,
        "baseline_hits": bh,
        "candidate_hits": ch,
        "baseline_hit_rate_percent": round(100 * bh / n, 4),
        "candidate_hit_rate_percent": round(100 * ch / n, 4),
        "hit_delta_points": round(100 * (ch - bh) / n, 4),
        "baseline_roi_percent": round(100 * br / (600 * n), 4),
        "candidate_roi_percent": round(100 * cr / (600 * n), 4),
        "roi_delta_points": round(100 * (cr - br) / (600 * n), 4),
        "baseline_return_yen": br,
        "candidate_return_yen": cr,
        "return_delta_yen": cr - br,
        "candidate_only_hits": sum(int(r["candidate_hit"]) and not int(r["baseline_hit"]) for r in rows),
        "baseline_only_hits": sum(int(r["baseline_hit"]) and not int(r["candidate_hit"]) for r in rows),
    }


def cluster_audit(rows, rng):
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)
    dates = sorted(by_date)
    full = summarize(rows)
    daily = [{"date": d, **summarize(by_date[d])} for d in dates]
    hit_samples, roi_samples = [], []
    for _ in range(BOOTSTRAPS):
        sampled = [rng.choice(dates) for _ in dates]
        sample_rows = [r for d in sampled for r in by_date[d]]
        s = summarize(sample_rows)
        hit_samples.append(s["hit_delta_points"])
        roi_samples.append(s["roi_delta_points"])

    def interval(values):
        values = sorted(values)
        return [round(values[int(.025 * (len(values) - 1))], 4),
                round(values[int(.975 * (len(values) - 1))], 4)]

    return {
        "overall": full,
        "date_clusters": len(dates),
        "positive_hit_delta_days": sum(x["hit_delta_points"] > 0 for x in daily),
        "positive_roi_delta_days": sum(x["roi_delta_points"] > 0 for x in daily),
        "hit_delta_cluster_bootstrap_95_percentile_interval": interval(hit_samples),
        "roi_delta_cluster_bootstrap_95_percentile_interval": interval(roi_samples),
        "daily": daily,
    }


def main():
    rows = read_rows()
    exact = [r for r in rows if r["baseline_reproduced"] == "1"]
    missing = [r for r in exact if int(r["unknown_course_boats"]) > 0]
    no_missing = [r for r in exact if int(r["unknown_course_boats"]) == 0]
    candidate_only_wins = [
        r for r in missing
        if int(r["candidate_hit"]) and not int(r["baseline_hit"])
    ]
    largest = max(candidate_only_wins, key=lambda r: int(r["payout"]), default=None)
    without_largest = [r for r in missing if r is not largest] if largest else missing
    rng = random.Random(SEED)
    result = {
        "research_only": True,
        "source": str(SOURCE),
        "bootstrap_unit": "calendar date cluster; resample dates with replacement",
        "bootstrap_replicates": BOOTSTRAPS,
        "seed": SEED,
        "all_matched_races": cluster_audit(rows, rng),
        "exact_baseline_reproduction": cluster_audit(exact, rng),
        "exact_with_unknown_course": cluster_audit(missing, rng),
        "exact_without_unknown_course": cluster_audit(no_missing, rng),
        "unknown_course_without_largest_candidate_only_hit": {
            "excluded_race": ({
                "date": largest["date"], "venue": largest["venue"],
                "race": largest["race"], "payout_yen": int(largest["payout"])
            } if largest else None),
            "metrics": summarize(without_largest),
        },
        "interpretation": (
            "Exploratory only. Primary comparison is the exact-baseline-reproduction subset. "
            "Few date clusters and payout sensitivity limit inference. No production change."
        ),
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
