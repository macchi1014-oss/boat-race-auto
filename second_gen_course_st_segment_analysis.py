#!/usr/bin/env python3
"""Research-only paired diagnostics for course-ST feature availability segments."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_course_st_reliability.csv")
OUT_JSON = Path("data/second_gen_course_st_segment_analysis.json")
OUT_CSV = Path("data/second_gen_course_st_segment_analysis.csv")
POLICIES = ("baseline", "course_st_raw")
STAKE = 600


def metric(rows):
    n = len(rows)
    hits = sum(int(r["combo_hit"]) for r in rows)
    returned = sum(int(r["payout_yen"] or 0) for r in rows if int(r["combo_hit"]))
    invested = n * STAKE
    return {
        "races": n, "hits": hits,
        "hit_rate_pct": round(hits / n * 100, 2) if n else 0.0,
        "investment_yen": invested, "return_yen": returned,
        "profit_yen": returned - invested,
        "roi_pct": round(returned / invested * 100, 2) if invested else 0.0,
        "winner_top1_pct": round(sum(int(r["winner_top1"]) for r in rows) / n * 100, 2) if n else 0.0,
        "winner_top4_pct": round(sum(int(r["winner_in_top4"]) for r in rows) / n * 100, 2) if n else 0.0,
    }


def main():
    if not SOURCE.exists():
        raise SystemExit("Course ST reliability CSV is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    by_race = defaultdict(dict)
    for row in rows:
        key = (row["date"], row["stadium_number"], row["race_number"])
        by_race[key][row["policy"]] = row
    if not by_race:
        raise SystemExit("No course ST race rows found")
    paired = []
    for key, policies in by_race.items():
        if not all(p in policies for p in POLICIES):
            raise SystemExit(f"Missing paired policy rows: {key}")
        raw = policies["course_st_raw"]
        base = policies["baseline"]
        if raw["winning_combination"] != base["winning_combination"] or raw["payout_yen"] != base["payout_yen"]:
            raise SystemExit(f"Outcome mismatch in paired race: {key}")
        paired.append((key, base, raw))

    def summarize_group(items, dimension, label):
        base_rows = [x[1] for x in items]
        raw_rows = [x[2] for x in items]
        b, r = metric(base_rows), metric(raw_rows)
        return {
            "dimension": dimension, "segment": str(label), "races": len(items),
            "feature_active_races": sum(int(x[2]["feature_active"]) for x in items),
            "baseline": b, "course_st_raw": r,
            "delta_roi_points": round(r["roi_pct"] - b["roi_pct"], 2),
            "delta_profit_yen": r["profit_yen"] - b["profit_yen"],
            "delta_hits": r["hits"] - b["hits"],
        }

    active = [x for x in paired if int(x[2]["feature_active"]) == 1]
    inactive = [x for x in paired if int(x[2]["feature_active"]) == 0]
    groups = []
    for label, items in (("feature_active", active), ("feature_inactive", inactive)):
        groups.append(summarize_group(items, "availability", label))
    dimensions = {
        "venue": lambda x: f"stadium_{x[0][1]}",
        "race_segment": lambda x: ("R1-R4" if int(x[0][2]) <= 4 else
                                   "R5-R8" if int(x[0][2]) <= 8 else "R9-R12"),
        "available_boats": lambda x: f"{x[2]['feature_available_boats']}_boats",
    }
    for dimension, getter in dimensions.items():
        buckets = defaultdict(list)
        for item in active:
            buckets[getter(item)].append(item)
        for label, items in sorted(buckets.items()):
            groups.append(summarize_group(items, dimension, label))

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_chronological_prior_date_features": True,
        "same_day_results_excluded": True,
        "current_race_results_used_only_for_evaluation": True,
        "paired_policy_comparison": True,
        "paired_races": len(paired),
        "feature_active_races": len(active),
        "feature_inactive_races": len(inactive),
        "stake_per_race_yen": STAKE,
        "method": "Baseline and raw course-ST policies are compared on identical race IDs; segment ROI uses six hypothetical tickets at 100 yen each.",
        "groups": groups,
        "caveat": "Descriptive subgroup diagnostics on a short retrospective window; small groups are unstable and are not evidence for production adoption."
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = ["dimension", "segment", "races", "feature_active_races",
              "baseline_roi_pct", "raw_roi_pct", "delta_roi_points",
              "baseline_hits", "raw_hits", "delta_hits",
              "baseline_profit_yen", "raw_profit_yen", "delta_profit_yen",
              "baseline_winner_top1_pct", "raw_winner_top1_pct",
              "baseline_winner_top4_pct", "raw_winner_top4_pct"]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for g in groups:
            writer.writerow({
                "dimension": g["dimension"], "segment": g["segment"],
                "races": g["races"], "feature_active_races": g["feature_active_races"],
                "baseline_roi_pct": g["baseline"]["roi_pct"],
                "raw_roi_pct": g["course_st_raw"]["roi_pct"],
                "delta_roi_points": g["delta_roi_points"],
                "baseline_hits": g["baseline"]["hits"], "raw_hits": g["course_st_raw"]["hits"],
                "delta_hits": g["delta_hits"],
                "baseline_profit_yen": g["baseline"]["profit_yen"],
                "raw_profit_yen": g["course_st_raw"]["profit_yen"],
                "delta_profit_yen": g["delta_profit_yen"],
                "baseline_winner_top1_pct": g["baseline"]["winner_top1_pct"],
                "raw_winner_top1_pct": g["course_st_raw"]["winner_top1_pct"],
                "baseline_winner_top4_pct": g["baseline"]["winner_top4_pct"],
                "raw_winner_top4_pct": g["course_st_raw"]["winner_top4_pct"],
            })
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
