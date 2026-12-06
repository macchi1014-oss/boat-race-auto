#!/usr/bin/env python3
"""Research-only chronological gate test for raw course-ST correction by race number."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_course_st_reliability.csv")
OUT_JSON = Path("data/second_gen_course_st_race_segment_gate_validation.json")
OUT_CSV = Path("data/second_gen_course_st_race_segment_gate_validation.csv")
POLICIES = ("baseline", "course_st_raw")
STAKE = 600
TRAIN_FRACTION = 0.60
MIN_DATES_PER_SPLIT = 3


def metric(rows):
    n = len(rows)
    hits = sum(int(r["combo_hit"]) for r in rows)
    returned = sum(int(r["payout_yen"] or 0) for r in rows if int(r["combo_hit"]))
    invested = n * STAKE
    return {
        "races": n,
        "hits": hits,
        "hit_rate_pct": round(hits / n * 100, 2) if n else 0.0,
        "investment_yen": invested,
        "return_yen": returned,
        "profit_yen": returned - invested,
        "roi_pct": round(returned / invested * 100, 2) if invested else 0.0,
    }


def paired_rows():
    if not SOURCE.exists():
        raise SystemExit("Course-ST reliability CSV is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        source_rows = list(csv.DictReader(f))
    by_race = defaultdict(dict)
    for row in source_rows:
        key = (row["date"], row["stadium_number"], row["race_number"])
        by_race[key][row["policy"]] = row
    paired = []
    for key, policies in by_race.items():
        if not all(name in policies for name in POLICIES):
            raise SystemExit(f"Missing paired policy rows: {key}")
        base, raw = policies["baseline"], policies["course_st_raw"]
        if (base["winning_combination"] != raw["winning_combination"] or
                base["payout_yen"] != raw["payout_yen"]):
            raise SystemExit(f"Outcome mismatch in paired race: {key}")
        paired.append({
            "date": key[0], "stadium_number": key[1], "race_number": int(key[2]),
            "baseline": base, "course_st_raw": raw,
        })
    return sorted(paired, key=lambda x: (x["date"], x["stadium_number"], x["race_number"]))


def segment(row):
    return "R1-R8" if row["race_number"] <= 8 else "R9-R12"


def policy_row(row, selected_segment):
    return row["course_st_raw"] if segment(row) == selected_segment else row["baseline"]


def summarize(rows, selector):
    return metric([selector(row) for row in rows])


def main():
    rows = paired_rows()
    dates = sorted({row["date"] for row in rows})
    split_index = int(len(dates) * TRAIN_FRACTION)
    if split_index < MIN_DATES_PER_SPLIT or len(dates) - split_index < MIN_DATES_PER_SPLIT:
        raise SystemExit(
            f"Insufficient chronological dates: {len(dates)} total, "
            f"{split_index} train, {len(dates) - split_index} test"
        )
    train_dates = dates[:split_index]
    test_dates = dates[split_index:]
    train = [r for r in rows if r["date"] in set(train_dates)]
    test = [r for r in rows if r["date"] in set(test_dates)]
    if max(train_dates) >= min(test_dates):
        raise SystemExit("Chronological train/test boundary is invalid")

    training_segments = {}
    for name in ("R1-R8", "R9-R12"):
        group = [r for r in train if segment(r) == name]
        base = summarize(group, lambda r: r["baseline"])
        raw = summarize(group, lambda r: r["course_st_raw"])
        training_segments[name] = {
            "baseline": base, "course_st_raw": raw,
            "delta_roi_points": round(raw["roi_pct"] - base["roi_pct"], 2),
        }
    # Select only from prior-date training data. Stable tie order favors R1-R8.
    selected_segment = max(
        ("R1-R8", "R9-R12"),
        key=lambda name: training_segments[name]["delta_roi_points"],
    )
    test_baseline = summarize(test, lambda r: r["baseline"])
    test_raw = summarize(test, lambda r: r["course_st_raw"])
    test_gated = summarize(test, lambda r: policy_row(r, selected_segment))
    test_by_segment = {}
    for name in ("R1-R8", "R9-R12"):
        group = [r for r in test if segment(r) == name]
        test_by_segment[name] = {
            "baseline": summarize(group, lambda r: r["baseline"]),
            "course_st_raw": summarize(group, lambda r: r["course_st_raw"]),
        }

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_date_split": True,
        "gate_selected_from_training_dates_only": True,
        "test_dates_excluded_from_gate_selection": True,
        "same_paired_race_ids_for_all_policies": True,
        "feature_is_raw_course_st_only": True,
        "method": (
            "Split unique settled dates chronologically (first 60% train, remaining dates test). "
            "Choose R1-R8 or R9-R12 using training-period ROI improvement of raw course-ST "
            "over baseline, then apply raw course-ST only to that pre-known race-number segment "
            "on untouched later dates; use baseline elsewhere."
        ),
        "source_races": len(rows),
        "unique_dates": len(dates),
        "train_dates": train_dates,
        "test_dates": test_dates,
        "train_races": len(train),
        "test_races": len(test),
        "training_segment_comparison": training_segments,
        "selected_segment": selected_segment,
        "test": {
            "baseline": test_baseline,
            "course_st_raw_all_races": test_raw,
            "training_selected_gate": test_gated,
            "delta_roi_vs_baseline_points": round(
                test_gated["roi_pct"] - test_baseline["roi_pct"], 2
            ),
            "delta_profit_vs_baseline_yen": (
                test_gated["profit_yen"] - test_baseline["profit_yen"]
            ),
            "by_segment": test_by_segment,
        },
        "caveat": (
            "Short historical window; the race-number gate is selected from a small training "
            "period and tested once on a later period. All tickets are hypothetical six-ticket "
            "sets at 100 yen each. ROI below 100% is unprofitable. Continue forward validation; "
            "do not adopt in live predictions."
        ),
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = ["date", "stadium_number", "race_number", "segment", "selected_segment",
              "policy_used", "baseline_tickets", "course_st_raw_tickets",
              "selected_tickets", "winning_combination", "combo_hit", "payout_yen"]
    output = []
    for row in test:
        chosen = policy_row(row, selected_segment)
        output.append({
            "date": row["date"], "stadium_number": row["stadium_number"],
            "race_number": row["race_number"], "segment": segment(row),
            "selected_segment": selected_segment,
            "policy_used": "course_st_raw" if segment(row) == selected_segment else "baseline",
            "baseline_tickets": row["baseline"]["main_candidates"] + ";" + row["baseline"]["backup_candidates"],
            "course_st_raw_tickets": row["course_st_raw"]["main_candidates"] + ";" + row["course_st_raw"]["backup_candidates"],
            "selected_tickets": chosen["main_candidates"] + ";" + chosen["backup_candidates"],
            "winning_combination": chosen["winning_combination"],
            "combo_hit": chosen["combo_hit"], "payout_yen": chosen["payout_yen"],
        })
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
