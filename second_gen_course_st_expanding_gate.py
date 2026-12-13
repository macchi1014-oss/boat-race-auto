#!/usr/bin/env python3
"""Research-only expanding-window gate for course-ST correction.

Every target date is evaluated using decisions learned strictly from earlier
calendar dates. No current-day result can influence its gate. Production is untouched.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_course_st_reliability.csv")
OUT_JSON = Path("data/second_gen_course_st_expanding_gate.json")
OUT_CSV = Path("data/second_gen_course_st_expanding_gate.csv")
STAKE = 600
WARMUP_DATES = 5
MIN_SAMPLES = (15, 25)
GROUPS = ("segment", "venue", "venue_segment")


def read_paired():
    if not SOURCE.exists():
        raise SystemExit("Course-ST reliability CSV is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        source = list(csv.DictReader(f))
    by_race = defaultdict(dict)
    for row in source:
        key = (row["date"], str(row["stadium_number"]), str(row["race_number"]))
        by_race[key][row["policy"]] = row
    paired = []
    for key, policies in by_race.items():
        if "baseline" not in policies or "course_st_raw" not in policies:
            raise SystemExit(f"Missing paired policy rows: {key}")
        b, s = policies["baseline"], policies["course_st_raw"]
        if b["winning_combination"] != s["winning_combination"] or b["payout_yen"] != s["payout_yen"]:
            raise SystemExit(f"Outcome mismatch: {key}")
        rn = int(key[2])
        paired.append({
            "date": key[0], "venue": key[1], "race": rn,
            "segment": "R1-R8" if rn <= 8 else "R9-R12",
            "baseline_hit": int(b["combo_hit"]),
            "raw_hit": int(s["combo_hit"]),
            "payout": int(float(b["payout_yen"] or 0)),
        })
    return sorted(paired, key=lambda x: (x["date"], int(x["venue"]), x["race"]))


def metric(rows, field):
    n = len(rows)
    hits = sum(r[field] for r in rows)
    returned = sum(r["payout"] for r in rows if r[field])
    invested = n * STAKE
    return {
        "races": n, "hits": hits,
        "hit_rate_pct": round(hits / n * 100, 2) if n else None,
        "investment_yen": invested, "return_yen": returned,
        "profit_yen": returned - invested,
        "roi_pct": round(returned / invested * 100, 2) if invested else None,
    }


def group_key(row, mode):
    if mode == "segment":
        return row["segment"]
    if mode == "venue":
        return row["venue"]
    return (row["venue"], row["segment"])


def main():
    rows = read_paired()
    dates = sorted({r["date"] for r in rows})
    if len(dates) <= WARMUP_DATES:
        raise SystemExit(f"Need more than {WARMUP_DATES} unique dates; found {len(dates)}")

    output = []
    daily = {}
    gate_stats = {}
    for minimum in MIN_SAMPLES:
        for mode in GROUPS:
            gate_stats[f"{mode}_min{minimum}"] = {
                "decisions_enabled": 0, "decisions_disabled": 0,
                "eligible_groups": 0, "target_dates": 0,
            }

    for date_index, date in enumerate(dates):
        if date_index < WARMUP_DATES:
            continue
        train = [r for r in rows if r["date"] < date]
        target = [r for r in rows if r["date"] == date]
        if not train or not target:
            continue
        daily_key = {}
        for minimum in MIN_SAMPLES:
            for mode in GROUPS:
                policy_name = f"{mode}_min{minimum}"
                stats = gate_stats[policy_name]
                stats["target_dates"] += 1
                train_groups = defaultdict(list)
                for r in train:
                    train_groups[group_key(r, mode)].append(r)
                decisions = {}
                for key, group in train_groups.items():
                    if len(group) < minimum:
                        continue
                    stats["eligible_groups"] += 1
                    base = metric(group, "baseline_hit")
                    raw = metric(group, "raw_hit")
                    enabled = (
                        raw["hits"] >= base["hits"] + 1
                        and raw["roi_pct"] > base["roi_pct"]
                    )
                    decisions[key] = enabled
                    if enabled:
                        stats["decisions_enabled"] += 1
                    else:
                        stats["decisions_disabled"] += 1

                chosen = []
                enabled_races = 0
                for r in target:
                    use_raw = decisions.get(group_key(r, mode), False)
                    chosen.append({**r, "chosen_hit": r["raw_hit"] if use_raw else r["baseline_hit"],
                                   "gate_enabled": int(use_raw)})
                    enabled_races += int(use_raw)
                daily_key[policy_name] = {
                    "summary": metric(chosen, "chosen_hit"),
                    "gate_enabled_races": enabled_races,
                    "target_races": len(target),
                    "training_dates": date_index,
                    "eligible_groups": len(decisions),
                }
                for r in chosen:
                    output.append({
                        "date": date, "policy": policy_name, "minimum_training_races": minimum,
                        "grouping": mode, "venue": r["venue"], "race_number": r["race"],
                        "segment": r["segment"], "gate_enabled": r["gate_enabled"],
                        "baseline_hit": r["baseline_hit"], "raw_course_st_hit": r["raw_hit"],
                        "selected_hit": r["chosen_hit"], "payout_yen": r["payout"],
                    })
        daily[date] = {
            "races": len(target),
            "baseline": metric(target, "baseline_hit"),
            "raw_course_st_all": metric(target, "raw_hit"),
            "gates": daily_key,
        }

    test_dates = sorted(daily)
    test_rows = [r for r in rows if r["date"] in set(test_dates)]
    summaries = {
        "baseline": metric(test_rows, "baseline_hit"),
        "raw_course_st_all": metric(test_rows, "raw_hit"),
    }
    for minimum in MIN_SAMPLES:
        for mode in GROUPS:
            name = f"{mode}_min{minimum}"
            selected = [r for r in output if r["policy"] == name]
            summaries[name] = metric(
                [{"baseline_hit": r["selected_hit"], "payout": r["payout_yen"]} for r in selected],
                "baseline_hit",
            )
            summaries[name]["gate_enabled_races"] = sum(r["gate_enabled"] for r in selected)

    report = {
        "research_only": True,
        "production_model_changed": False,
        "strict_expanding_window": True,
        "same_day_results_excluded_from_gate": True,
        "same_paired_race_ids": True,
        "method": (
            "For each target date after a five-date warmup, learn gates from all strictly prior "
            "dates only. Enable raw course-ST for a group only if prior group sample meets the "
            "minimum, raw has at least one more six-ticket hit, and raw ROI exceeds baseline. "
            "Compare segment-only, venue-only, and venue-by-segment gates at minimum samples 15 and 25."
        ),
        "source_races": len(rows), "unique_dates": len(dates),
        "warmup_dates": dates[:WARMUP_DATES], "test_dates": test_dates,
        "test_races": len(test_rows), "summaries": summaries,
        "gate_decision_totals": gate_stats, "daily": daily,
        "caveat": (
            "Research-only hypothetical six-ticket sets at 100 yen each. Small and changing "
            "group samples can overfit; expanding-window results are not a production approval. "
            "ROI below 100% remains unprofitable."
        ),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = list(output[0]) if output else [
        "date", "policy", "minimum_training_races", "grouping", "venue", "race_number",
        "segment", "gate_enabled", "baseline_hit", "raw_course_st_hit", "selected_hit", "payout_yen"
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
