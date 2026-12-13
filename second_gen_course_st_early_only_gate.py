#!/usr/bin/env python3
"""Research-only early-race course-ST gate; late races remain baseline.

For each target date, decide whether to use raw course-ST on R1-R8 from
strictly earlier R1-R8 races only. R9-R12 always use baseline in this test.
Production prediction logic is not imported or modified.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_course_st_reliability.csv")
OUT_JSON = Path("data/second_gen_course_st_early_only_gate.json")
OUT_CSV = Path("data/second_gen_course_st_early_only_gate.csv")
STAKE = 600
WARMUP_DATES = 5
MIN_SAMPLES = (50, 100, 200)


def load_races():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    grouped = defaultdict(dict)
    for row in rows:
        key = (row["date"], str(row["stadium_number"]), str(row["race_number"]))
        grouped[key][row["policy"]] = row
    races = []
    for key, policies in grouped.items():
        if "baseline" not in policies or "course_st_raw" not in policies:
            continue
        b, raw = policies["baseline"], policies["course_st_raw"]
        if (b["winning_combination"], b["payout_yen"]) != (raw["winning_combination"], raw["payout_yen"]):
            raise SystemExit(f"Outcome mismatch for {key}")
        rn = int(key[2])
        races.append({
            "date": key[0], "venue": key[1], "race": rn,
            "early": rn <= 8,
            "baseline_hit": int(b["combo_hit"]),
            "raw_hit": int(raw["combo_hit"]),
            "payout": int(float(b["payout_yen"] or 0)),
        })
    return sorted(races, key=lambda r: (r["date"], int(r["venue"]), r["race"]))


def metric(rows, hit_key):
    n = len(rows)
    hits = sum(r[hit_key] for r in rows)
    returned = sum(r["payout"] for r in rows if r[hit_key])
    invested = n * STAKE
    return {
        "races": n, "hits": hits,
        "hit_rate_pct": round(hits / n * 100, 2) if n else None,
        "investment_yen": invested, "return_yen": returned,
        "profit_yen": returned - invested,
        "roi_pct": round(returned / invested * 100, 2) if invested else None,
    }


def main():
    races = load_races()
    dates = sorted({r["date"] for r in races})
    test_dates = dates[WARMUP_DATES:]
    test_set = set(test_dates)
    test = [r for r in races if r["date"] in test_set]
    summaries = {
        "baseline_all": metric(test, "baseline_hit"),
        "raw_course_st_all": metric(test, "raw_hit"),
        "raw_early_baseline_late_fixed_diagnostic": metric(
            [{**r, "chosen_hit": r["raw_hit"] if r["early"] else r["baseline_hit"]} for r in test],
            "chosen_hit",
        ),
    }
    daily = {}
    decisions = []
    csv_rows = []
    for minimum in MIN_SAMPLES:
        selected = []
        policy_name = f"early_raw_min{minimum}_late_baseline"
        daily[policy_name] = {}
        for date in test_dates:
            train = [r for r in races if r["date"] < date and r["early"]]
            target = [r for r in races if r["date"] == date]
            enabled = False
            train_b = metric(train, "baseline_hit")
            train_raw = metric(train, "raw_hit")
            if len(train) >= minimum:
                enabled = (
                    train_raw["hits"] >= train_b["hits"] + 1
                    and train_raw["return_yen"] > train_b["return_yen"]
                )
            day = []
            for r in target:
                use_raw = bool(r["early"] and enabled)
                chosen = r["raw_hit"] if use_raw else r["baseline_hit"]
                item = {**r, "chosen_hit": chosen}
                day.append(item)
                selected.append(item)
                csv_rows.append({
                    "date": date, "policy": policy_name, "training_early_races": len(train),
                    "gate_enabled_for_early": int(enabled), "venue": r["venue"],
                    "race_number": r["race"], "segment": "R1-R8" if r["early"] else "R9-R12",
                    "chosen_policy": "course_st_raw" if use_raw else "baseline",
                    "baseline_hit": r["baseline_hit"], "raw_hit": r["raw_hit"],
                    "selected_hit": chosen, "payout_yen": r["payout"],
                })
            daily[policy_name][date] = {
                "target_races": len(day), "training_early_races": len(train),
                "gate_enabled_for_early": enabled,
                "baseline": metric(day, "baseline_hit"),
                "selected": metric(day, "chosen_hit"),
            }
            decisions.append({"date": date, "policy": policy_name, "enabled": enabled,
                              "training_early_races": len(train),
                              "training_baseline_hits": train_b["hits"],
                              "training_raw_hits": train_raw["hits"],
                              "training_baseline_return": train_b["return_yen"],
                              "training_raw_return": train_raw["return_yen"]})
        summaries[policy_name] = metric(selected, "chosen_hit")
        summaries[policy_name]["early_raw_races"] = sum(
            1 for r in selected if r["early"] and r["chosen_hit"] == r["raw_hit"]
        )
    report = {
        "research_only": True,
        "production_model_changed": False,
        "strict_expanding_window": True,
        "same_day_results_excluded_from_gate": True,
        "late_races_always_baseline": True,
        "source_races": len(races), "unique_dates": len(dates),
        "warmup_dates": dates[:WARMUP_DATES], "test_dates": test_dates,
        "test_races": len(test),
        "method": (
            "For each target date, use only strictly earlier R1-R8 races to decide whether "
            "raw course-ST has at least one more six-ticket hit and higher total return than "
            "baseline. If the minimum sample threshold is met, apply raw only to R1-R8. "
            "R9-R12 always use baseline. Compare minimum training samples 50, 100, and 200."
        ),
        "summaries": summaries, "daily": daily, "decisions": decisions,
        "caveat": "Small historical window; this is shadow research only. ROI below 100% is unprofitable.",
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = list(csv_rows[0]) if csv_rows else [
        "date", "policy", "training_early_races", "gate_enabled_for_early", "venue",
        "race_number", "segment", "chosen_policy", "baseline_hit", "raw_hit",
        "selected_hit", "payout_yen",
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(csv_rows)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
