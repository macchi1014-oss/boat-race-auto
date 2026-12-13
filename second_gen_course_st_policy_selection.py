#!/usr/bin/env python3
"""Strict expanding-window selection among course-ST correction strengths.

Research-only: every target date's policy is selected using earlier dates only.
The production prediction code is not imported or modified.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_course_st_reliability.csv")
OUT_JSON = Path("data/second_gen_course_st_policy_selection.json")
OUT_CSV = Path("data/second_gen_course_st_policy_selection.csv")
STAKE = 600
WARMUP_DATES = 5
MIN_SAMPLES = (25, 50)
GROUPS = ("segment", "venue", "venue_segment")
CANDIDATES = (
    "course_st_raw", "course_st_shrink_k2", "course_st_shrink_k5",
    "course_st_shrink_k10", "course_st_shrink_k20",
)


def load_races():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    grouped = defaultdict(dict)
    for row in rows:
        key = (row["date"], str(row["stadium_number"]), str(row["race_number"]))
        grouped[key][row["policy"]] = row
    races = []
    for key, policies in grouped.items():
        if "baseline" not in policies:
            continue
        base = policies["baseline"]
        outcome = (base["winning_combination"], base["payout_yen"])
        for policy in CANDIDATES:
            if policy in policies and (
                policies[policy]["winning_combination"],
                policies[policy]["payout_yen"],
            ) != outcome:
                raise SystemExit(f"Outcome mismatch for {key}, {policy}")
        missing = [p for p in CANDIDATES if p not in policies]
        if missing:
            raise SystemExit(f"Missing candidate policies for {key}: {missing}")
        race_number = int(key[2])
        races.append({
            "date": key[0], "venue": key[1], "race": race_number,
            "segment": "R1-R8" if race_number <= 8 else "R9-R12",
            "payout": int(float(base["payout_yen"] or 0)),
            "hits": {p: int(policies[p]["combo_hit"]) for p in ("baseline",) + CANDIDATES},
        })
    return sorted(races, key=lambda r: (r["date"], int(r["venue"]), r["race"]))


def group_key(race, mode):
    if mode == "segment":
        return race["segment"]
    if mode == "venue":
        return race["venue"]
    return (race["venue"], race["segment"])


def metric(rows, policy):
    n = len(rows)
    hits = sum(r["hits"][policy] for r in rows)
    returned = sum(r["payout"] for r in rows if r["hits"][policy])
    investment = n * STAKE
    return {
        "races": n, "hits": hits,
        "hit_rate_pct": round(hits / n * 100, 2) if n else None,
        "investment_yen": investment, "return_yen": returned,
        "profit_yen": returned - investment,
        "roi_pct": round(returned / investment * 100, 2) if investment else None,
    }


def choose_policy(training, minimum):
    base = metric(training, "baseline")
    eligible = []
    for policy in CANDIDATES:
        candidate = metric(training, policy)
        if candidate["hits"] >= base["hits"] + 1 and candidate["return_yen"] > base["return_yen"]:
            eligible.append((candidate["hits"], candidate["return_yen"], policy))
    if not eligible:
        return "baseline"
    # Hit rate is primary; payout/ROI breaks ties. Stable policy order resolves exact ties.
    eligible.sort(key=lambda x: (x[0], x[1], -CANDIDATES.index(x[2])), reverse=True)
    return eligible[0][2]


def main():
    races = load_races()
    dates = sorted({r["date"] for r in races})
    if len(dates) <= WARMUP_DATES:
        raise SystemExit("Insufficient unique dates for expanding-window test")
    test_dates = dates[WARMUP_DATES:]
    test_races = [r for r in races if r["date"] in set(test_dates)]
    policies = ["baseline", *CANDIDATES]
    summaries = {p: metric(test_races, p) for p in policies}
    output = []
    daily = {}
    gate_counts = {}

    for minimum in MIN_SAMPLES:
        for mode in GROUPS:
            name = f"{mode}_min{minimum}"
            selected_rows = []
            gate_counts[name] = defaultdict(int)
            daily[name] = {}
            for date in test_dates:
                training = [r for r in races if r["date"] < date]
                target = [r for r in races if r["date"] == date]
                groups = defaultdict(list)
                for r in training:
                    groups[group_key(r, mode)].append(r)
                decisions = {}
                for key, group in groups.items():
                    if len(group) >= minimum:
                        decisions[key] = choose_policy(group, minimum)
                day_rows = []
                for r in target:
                    chosen = decisions.get(group_key(r, mode), "baseline")
                    selected = {**r, "chosen_policy": chosen}
                    selected_rows.append(selected)
                    day_rows.append(selected)
                    gate_counts[name][chosen] += 1
                    output.append({
                        "date": date, "selection_policy": name, "grouping": mode,
                        "minimum_training_races": minimum, "venue": r["venue"],
                        "race_number": r["race"], "segment": r["segment"],
                        "chosen_course_st_policy": chosen,
                        "baseline_hit": r["hits"]["baseline"],
                        "selected_hit": r["hits"][chosen], "payout_yen": r["payout"],
                    })
                daily[name][date] = {
                    "races": len(day_rows),
                    "baseline": metric(day_rows, "baseline"),
                    "selected": {
                        "races": len(day_rows),
                        "hits": sum(x["hits"][x["chosen_policy"]] for x in day_rows),
                        "hit_rate_pct": round(
                            sum(x["hits"][x["chosen_policy"]] for x in day_rows) / len(day_rows) * 100, 2
                        ) if day_rows else None,
                        "investment_yen": len(day_rows) * STAKE,
                        "return_yen": sum(
                            x["payout"] for x in day_rows if x["hits"][x["chosen_policy"]]
                        ),
                    },
                    "eligible_groups": len(decisions),
                    "training_dates": len({r["date"] for r in training}),
                }
                daily[name][date]["selected"]["profit_yen"] = (
                    daily[name][date]["selected"]["return_yen"] - len(day_rows) * STAKE
                )
                daily[name][date]["selected"]["roi_pct"] = round(
                    daily[name][date]["selected"]["return_yen"] / (len(day_rows) * STAKE) * 100, 2
                ) if day_rows else None

            chosen_hits = sum(r["hits"][r["chosen_policy"]] for r in selected_rows)
            returned = sum(r["payout"] for r in selected_rows if r["hits"][r["chosen_policy"]])
            investment = len(selected_rows) * STAKE
            summaries[name] = {
                "races": len(selected_rows), "hits": chosen_hits,
                "hit_rate_pct": round(chosen_hits / len(selected_rows) * 100, 2),
                "investment_yen": investment, "return_yen": returned,
                "profit_yen": returned - investment,
                "roi_pct": round(returned / investment * 100, 2),
                "selected_policy_race_counts": dict(gate_counts[name]),
            }

    report = {
        "research_only": True,
        "production_model_changed": False,
        "strict_expanding_window": True,
        "same_day_results_excluded_from_policy_selection": True,
        "source_races": len(races), "unique_dates": len(dates),
        "warmup_dates": dates[:WARMUP_DATES], "test_dates": test_dates,
        "test_races": len(test_races), "candidate_policies": list(CANDIDATES),
        "selection_rule": (
            "Within each historical group, choose a non-baseline course-ST policy only if it "
            "has at least one more six-ticket hit and higher total return than baseline. Among "
            "eligible policies, maximize hits first and return second. Otherwise use baseline. "
            "All decisions use strictly earlier dates."
        ),
        "summaries": summaries, "daily": daily,
        "caveat": "Small groups and short date history can overfit. All ROI values below 100% remain unprofitable.",
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = list(output[0]) if output else [
        "date", "selection_policy", "grouping", "minimum_training_races", "venue",
        "race_number", "segment", "chosen_course_st_policy", "baseline_hit",
        "selected_hit", "payout_yen",
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
