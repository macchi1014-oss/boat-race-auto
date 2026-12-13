#!/usr/bin/env python3
"""Research-only venue-gated course-ST test using a chronological holdout."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_course_st_reliability.csv")
OUT_JSON = Path("data/second_gen_course_st_venue_gate_validation.json")
OUT_CSV = Path("data/second_gen_course_st_venue_gate_validation.csv")
STAKE = 600
TRAIN_FRACTION = 0.60
MIN_TRAIN_RACES = 25
# Limit this first test to R1-R8, the segment selected by the prior-date gate.
MAX_RACE_NUMBER = 8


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
    }


def read_paired():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        raw = list(csv.DictReader(f))
    by_race = defaultdict(dict)
    for row in raw:
        if int(row["race_number"]) > MAX_RACE_NUMBER:
            continue
        key = (row["date"], row["stadium_number"], row["race_number"])
        by_race[key][row["policy"]] = row
    paired = []
    for key, policies in by_race.items():
        if "baseline" not in policies or "course_st_raw" not in policies:
            raise SystemExit(f"Missing paired policy rows: {key}")
        b, s = policies["baseline"], policies["course_st_raw"]
        if (b["winning_combination"] != s["winning_combination"] or
                b["payout_yen"] != s["payout_yen"]):
            raise SystemExit(f"Outcome mismatch: {key}")
        paired.append({
            "date": key[0], "venue": key[1], "race_number": int(key[2]),
            "baseline": b, "raw": s,
        })
    return sorted(paired, key=lambda x: (x["date"], x["venue"], x["race_number"]))


def summarize(rows, use_raw=False):
    return metric([r["raw"] if use_raw else r["baseline"] for r in rows])


def main():
    if not SOURCE.exists():
        raise SystemExit("Course-ST reliability CSV missing")
    rows = read_paired()
    dates = sorted({r["date"] for r in rows})
    split = int(len(dates) * TRAIN_FRACTION)
    train_dates, test_dates = dates[:split], dates[split:]
    if split < 3 or len(dates) - split < 3:
        raise SystemExit("Insufficient dates for chronological split")
    train_set, test_set = set(train_dates), set(test_dates)
    train = [r for r in rows if r["date"] in train_set]
    test = [r for r in rows if r["date"] in test_set]
    if max(train_dates) >= min(test_dates):
        raise SystemExit("Chronological split invalid")

    train_by_venue = defaultdict(list)
    test_by_venue = defaultdict(list)
    for r in train:
        train_by_venue[r["venue"]].append(r)
    for r in test:
        test_by_venue[r["venue"]].append(r)

    decisions = {}
    for venue, group in sorted(train_by_venue.items(), key=lambda x: int(x[0])):
        base, raw = summarize(group), summarize(group, True)
        # Conservative training-only gate: enough observations, at least one
        # additional hit, and no ROI deterioration. No test outcomes used.
        enabled = (
            len(group) >= MIN_TRAIN_RACES
            and raw["hits"] >= base["hits"] + 1
            and raw["roi_pct"] > base["roi_pct"]
        )
        decisions[venue] = {
            "enabled": enabled, "training_races": len(group),
            "baseline": base, "course_st_raw": raw,
            "delta_hits": raw["hits"] - base["hits"],
            "delta_roi_points": round(raw["roi_pct"] - base["roi_pct"], 2),
        }

    chosen_test = [
        (r["raw"] if decisions.get(r["venue"], {}).get("enabled", False) else r["baseline"])
        for r in test
    ]
    baseline_test = [r["baseline"] for r in test]
    raw_test = [r["raw"] for r in test]
    gated = metric(chosen_test)
    baseline = metric(baseline_test)
    raw_all = metric(raw_test)

    venue_results = []
    for venue, group in sorted(test_by_venue.items(), key=lambda x: int(x[0])):
        use_raw = decisions.get(venue, {}).get("enabled", False)
        selected = [r["raw"] if use_raw else r["baseline"] for r in group]
        venue_results.append({
            "venue": venue, "gate_enabled_from_training": use_raw,
            "test_races": len(group), "selected": metric(selected),
            "baseline": metric([r["baseline"] for r in group]),
            "raw_course_st": metric([r["raw"] for r in group]),
        })

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_date_split": True,
        "gate_selected_from_training_dates_only": True,
        "test_dates_excluded_from_gate_selection": True,
        "same_paired_race_ids_for_all_policies": True,
        "race_segment": "R1-R8 only",
        "method": (
            "Split unique dates chronologically (first 60% train). For each venue, "
            "enable raw course-ST only when training has at least 25 paired races, "
            "raw course-ST has at least one more six-ticket hit than baseline, and "
            "training ROI is higher. Apply decisions unchanged to later R1-R8 races."
        ),
        "source_races": len(rows), "unique_dates": len(dates),
        "train_dates": train_dates, "test_dates": test_dates,
        "train_races": len(train), "test_races": len(test),
        "minimum_training_races_per_venue": MIN_TRAIN_RACES,
        "enabled_venues": [v for v, d in decisions.items() if d["enabled"]],
        "training_decisions": decisions,
        "test": {
            "baseline": baseline, "raw_course_st_all_venues": raw_all,
            "venue_gated": gated,
            "delta_hit_rate_vs_baseline_points": round(gated["hit_rate_pct"] - baseline["hit_rate_pct"], 2),
            "delta_roi_vs_baseline_points": round(gated["roi_pct"] - baseline["roi_pct"], 2),
            "delta_profit_vs_baseline_yen": gated["profit_yen"] - baseline["profit_yen"],
        },
        "test_by_venue": venue_results,
        "caveat": (
            "One short chronological holdout only; per-venue gates may still overfit. "
            "All tickets are hypothetical six-ticket sets at 100 yen each. ROI below "
            "100% is unprofitable. Research only; no live model changes."
        ),
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = ["date", "venue", "race_number", "gate_enabled", "policy_used",
              "baseline_tickets", "raw_tickets", "selected_tickets",
              "winning_combination", "combo_hit", "payout_yen"]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in test:
            enabled = decisions.get(r["venue"], {}).get("enabled", False)
            selected = r["raw"] if enabled else r["baseline"]
            writer.writerow({
                "date": r["date"], "venue": r["venue"], "race_number": r["race_number"],
                "gate_enabled": int(enabled),
                "policy_used": "course_st_raw" if enabled else "baseline",
                "baseline_tickets": r["baseline"]["main_candidates"] + ";" + r["baseline"]["backup_candidates"],
                "raw_tickets": r["raw"]["main_candidates"] + ";" + r["raw"]["backup_candidates"],
                "selected_tickets": selected["main_candidates"] + ";" + selected["backup_candidates"],
                "winning_combination": selected["winning_combination"],
                "combo_hit": selected["combo_hit"], "payout_yen": selected["payout_yen"],
            })
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
