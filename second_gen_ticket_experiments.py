#!/usr/bin/env python3
"""Exploratory six-ticket allocation tests using frozen chronological backtest rows.

This script does not change prediction scores or production logic. It compares
fixed six-ticket allocation rules against the same races and payouts.
"""
import csv
import itertools
import json
import os
from collections import defaultdict

SOURCE = "data/second_gen_backtest.csv"
OUTPUT = "research_provenance/outputs/ticket_experiments.json"
STAKE = 600


def read_rows():
    with open(SOURCE, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def score_combo(combo, scores):
    return 3 * scores[combo[0]] + 2 * scores[combo[1]] + scores[combo[2]]


def ordered_combos(lanes, scores):
    combos = list(itertools.permutations(lanes, 3))
    return sorted(combos, key=lambda c: (-score_combo(c, scores), tuple(map(int, c))))


def current_tickets(row):
    return (row["main_candidates"] + ";" + row["backup_candidates"]).split(";")


def strategies(row):
    lanes = row["all_boat_ranking"].split(";")
    scores = {str(k): int(v) for k, v in json.loads(row["all_boat_scores"]).items()}
    if len(lanes) != 6 or len(scores) != 6:
        raise ValueError("Expected six ranked boats and six scores")
    current = current_tickets(row)
    rank4 = lanes[:4]
    rank5 = lanes[:5]
    ranked4 = ordered_combos(rank4, scores)
    ranked5 = ordered_combos(rank5, scores)

    # Reconstruct the existing algorithm as a consistency check.
    main = ranked4[:3]
    axis = main[0][0]
    backup = []
    for combo in ranked4:
        if combo[0] == axis or combo in main:
            continue
        backup.append(combo)
        if len(backup) == 3:
            break
    reconstructed = ["-".join(c) for c in main + backup]
    if reconstructed != current:
        # Current backtest ordering includes the same score/tie ordering.
        raise ValueError("Full-score reconstruction did not match saved six tickets")

    # Five tickets from the current set plus one fifth-ranked boat as third.
    fifth = lanes[4]
    fifth_as_third = [c for c in itertools.permutations(rank4, 2)]
    fifth_as_third = [(a, b, fifth) for a, b in fifth_as_third]
    best_fifth_third = sorted(
        fifth_as_third, key=lambda c: (-score_combo(c, scores), tuple(map(int, c)))
    )[0]

    # Five current tickets plus the strongest combination containing rank five
    # in any finishing position.
    fifth_any = [c for c in itertools.permutations(rank5, 3) if fifth in c]
    best_fifth_any = sorted(
        fifth_any, key=lambda c: (-score_combo(c, scores), tuple(map(int, c)))
    )[0]

    current_scores = [score_combo(tuple(c.split("-")), scores) for c in current]
    weakest_index = min(range(6), key=lambda i: (current_scores[i], i))
    force_third = current.copy()
    force_third[weakest_index] = "-".join(best_fifth_third)
    force_any = current.copy()
    force_any[weakest_index] = "-".join(best_fifth_any)

    # Position-aware fifth-candidate policies. Keep all three main tickets,
    # replace only the weakest backup ticket, and choose the fifth-ranked
    # boat's finishing position from a fixed lane-based rule.
    backup_scores = [score_combo(tuple(ticket.split("-")), scores) for ticket in current[3:]]
    weakest_backup = min(range(3), key=lambda i: (backup_scores[i], i))

    def position_policy(position_by_lane):
        position = position_by_lane[int(fifth)]
        candidates = []
        for first, second in itertools.permutations(rank4, 2):
            combo = [None, None, None]
            combo[position - 1] = fifth
            remaining = [i for i in range(3) if combo[i] is None]
            combo[remaining[0]] = first
            combo[remaining[1]] = second
            candidates.append(tuple(combo))
        best = sorted(
            candidates,
            key=lambda c: (-score_combo(c, scores), tuple(map(int, c)))
        )[0]
        tickets = current.copy()
        tickets[3 + weakest_backup] = "-".join(best)
        return tickets

    lane1_second_others_third = position_policy({1: 2, 2: 3, 3: 3, 4: 3, 5: 3, 6: 3})
    inner_lanes_first_outer_third = position_policy({1: 1, 2: 1, 3: 1, 4: 3, 5: 3, 6: 3})

    # Six highest weighted combinations from five candidates, without
    # imposing an axis-diversity rule.
    top5_six = ["-".join(c) for c in ranked5[:6]]

    # Alternative first-axis ticket distributions. Within each axis, use the
    # highest-scoring ordered second/third pairs.
    allocations = {}
    for allocation in ((3, 3, 0, 0), (3, 2, 1, 0), (5, 0, 1, 0),
                       (4, 1, 1, 0), (2, 3, 1, 0), (3, 1, 1, 1)):
        selected = []
        for axis, count in zip(rank4, allocation):
            options = [c for c in ranked4 if c[0] == axis]
            selected.extend(options[:count])
        allocations["allocation_" + "_".join(map(str, allocation))] = [
            "-".join(c) for c in selected
        ]

    # Conditional activation experiments: only use the lane-aware fifth-boat
    # ticket when its score is close to the fourth-ranked boat. Thresholds are
    # fixed in advance here for diagnostics, not tuned on the full sample.
    gap = scores[lanes[3]] - scores[fifth]
    conditional_all_lanes = current.copy()
    if gap <= 3:
        conditional_all_lanes[3 + weakest_backup] = "-".join(best_fifth_third)
    fifth_as_first = [(fifth, a, b) for a, b in itertools.permutations(rank4, 2)]
    best_fifth_first = sorted(
        fifth_as_first, key=lambda c: (-score_combo(c, scores), tuple(map(int, c)))
    )[0]
    conditional_inner_lanes = current.copy()
    if int(fifth) <= 3 and gap <= 3:
        conditional_inner_lanes[3 + weakest_backup] = "-".join(best_fifth_first)

    return {
        "current": current,
        "top4_six_highest_score": ["-".join(c) for c in ranked4[:6]],
        "top5_six_highest_score": top5_six,
        "top5_force_third": force_third,
        "top5_force_any": force_any,
        "lane1_second_others_third": lane1_second_others_third,
        "inner_lanes_first_outer_third": inner_lanes_first_outer_third,
        "conditional_gap_le_3_all_lanes": conditional_all_lanes,
        "conditional_inner_lane_gap_le_3": conditional_inner_lanes,
        **allocations,
    }


def summarize(records, strategy):
    matched = [r for r in records if r["payout_yen"] not in ("", None)]
    hits = [r for r in matched if r["winning_combination"] in r[strategy]]
    returned = sum(int(float(r["payout_yen"])) for r in hits)
    stake = len(matched) * STAKE
    return {
        "races": len(records),
        "payout_matched_races": len(matched),
        "hits": len(hits),
        "hit_rate_percent": round(len(hits) / len(matched) * 100, 2) if matched else 0,
        "return_yen": returned,
        "stake_yen": stake,
        "roi_percent": round(returned / stake * 100, 2) if stake else 0,
    }


def main():
    rows = [r for r in read_rows() if r["model"] == "second_gen"]
    by_strategy = defaultdict(list)
    for row in rows:
        row["strategies"] = strategies(row)
        for name, tickets in row["strategies"].items():
            by_strategy[name].append({
                **row,
                name: tickets,
            })

    summary = {}
    for name, records in by_strategy.items():
        summary[name] = {
            "all_period": summarize(records, name),
            "by_month": {},
        }
        months = sorted({r["date"][:7] for r in records})
        for month in months:
            summary[name]["by_month"][month] = summarize(
                [r for r in records if r["date"][:7] == month], name
            )

        stadiums = sorted({r["stadium_number"] for r in records}, key=int)
        summary[name]["by_stadium"] = {}
        for stadium in stadiums:
            summary[name]["by_stadium"][stadium] = summarize(
                [r for r in records if r["stadium_number"] == stadium], name
            )

    payload = {
        "purpose": "exploratory_ticket_allocation_only_no_prediction_score_changes",
        "paired_races": len(rows),
        "stake_yen_per_race": STAKE,
        "strategies": summary,
        "caveat": "Exploratory comparison on one historical sample. Do not select a strategy using the full period and treat the same period as out-of-sample validation.",
    }
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
