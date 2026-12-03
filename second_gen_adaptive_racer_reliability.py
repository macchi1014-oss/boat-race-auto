#!/usr/bin/env python3
"""Research-only adaptive reliability weighting for chronological racer profiles.

Each race uses racer history strictly before its target date. Profile influence is
shrunk according to each racer's prior start count; current outcomes are evaluation only.
"""
import csv
import json
import statistics
from collections import defaultdict
from itertools import permutations
from pathlib import Path

import second_gen_prior_racer_style_validation as base

HISTORY = Path("data/racer_history.csv")
PICKS = Path("data/second_gen_hierarchical_st_combo.csv")
CSV_OUT = Path("data/second_gen_adaptive_racer_reliability.csv")
JSON_OUT = Path("data/second_gen_adaptive_racer_reliability.json")
WEIGHTS = (0.25, 0.5, 1.0)
SHRINK_K = (2, 5, 10, 20)


def tickets(order):
    top4 = order[:4]
    combos = sorted(permutations(top4, 3), key=lambda p: (
        3 * top4.index(p[0]) + 2 * top4.index(p[1]) + top4.index(p[2]),
        tuple(int(x) for x in p)))
    return ["-".join(p) for p in combos[:6]]


def summarize(rows):
    n = len(rows)
    stake = n * 600
    returned = sum(
        r["payout_yen"] * r.get("winning_ticket_multiplicity", 1)
        for r in rows if r["hit"]
    )
    return {
        "races": n,
        "top1_percent": round(sum(r["top1"] for r in rows) / n * 100, 2) if n else 0,
        "top4_percent": round(sum(r["top4"] for r in rows) / n * 100, 2) if n else 0,
        "six_ticket_hit_percent": round(sum(r["hit"] for r in rows) / n * 100, 2) if n else 0,
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(returned / stake * 100, 2) if stake else 0,
        "history_coverage_percent": round(sum(r["history_boats"] > 0 for r in rows) / n * 100, 2) if n else 0,
    }


def main():
    history = base.read_csv(HISTORY)
    picks = base.read_csv(PICKS)
    history_by_date = defaultdict(list)
    for row in history:
        if row.get("date"):
            history_by_date[row["date"]].append(row)
    grouped = defaultdict(dict)
    for row in picks:
        if row.get("variant") in base.VARIANTS:
            grouped[base.race_key(row)][row["variant"]] = row

    races = []
    for key in sorted(grouped):
        models = grouped[key]
        if set(models) != set(base.VARIANTS):
            continue
        field = [r for r in history_by_date.get(key[0], [])
                 if str(r.get("stadium_number", "")) == key[1]
                 and str(r.get("race_number", "")) == key[2]]
        if len(field) != 6:
            continue
        prior = [r for date, rows in history_by_date.items() if date < key[0] for r in rows]
        records = {}
        for boat in field:
            lane = str(boat.get("entry_number", "")).strip()
            racer = str(boat.get("racer_number", "")).strip()
            if lane and racer:
                if lane in records:
                    raise SystemExit(f"Duplicate entry lane in target field: {key}, lane {lane}")
                record, _ = base.profile_score(prior, racer, lane)
                records[lane] = record
        if set(records) != {"1", "2", "3", "4", "5", "6"}:
            continue
        points = base.make_profile_points(records)
        row = models["base_only"]
        top4 = base.split(row.get("top4_candidates"))
        payout = base.num(row.get("payout_yen"))
        actual = row.get("winning_combination", "")
        if len(top4) != 4 or payout is None or not actual:
            continue
        base_points = {lane: 4-i for i, lane in enumerate(top4)}
        winner = actual.split("-")[0]
        history_boats = sum(v is not None for v in records.values())
        for k in SHRINK_K:
            for weight in WEIGHTS:
                adjusted = {}
                for lane, record in records.items():
                    if record is None:
                        adjusted[lane] = 0.0
                    else:
                        # Reliability increases with prior sample size, but never reaches
                        # full weight abruptly; missing profiles remain neutral.
                        reliability = record["starts"] / (record["starts"] + k)
                        adjusted[lane] = points.get(lane, 0.0) * reliability
                order = sorted(records, key=lambda lane: (
                    -(base_points.get(lane, 0) + weight * adjusted.get(lane, 0.0)),
                    int(lane)))
                picks6 = tickets(order)
                races.append({
                    "date": key[0], "stadium_number": key[1], "race_number": key[2],
                    "weight": weight, "shrink_k": k,
                    "winning_combination": actual, "payout_yen": int(payout),
                    "top1": int(winner == order[0]), "top4": int(winner in order[:4]),
                    "hit": int(actual in set(picks6)), "history_boats": history_boats,
                    "average_prior_starts": round(statistics.mean(
                        [v["starts"] for v in records.values() if v is not None]), 2)
                        if history_boats else 0,
                    "six_tickets": ";".join(picks6),
                    "six_unique": int(len(set(picks6)) == 6),
                })

    if not races:
        raise SystemExit("No paired chronological races available.")

    # Fail closed if any policy has missing/duplicate race rows or if a race's
    # outcome label differs between parameter variants.
    policy_keys = {}
    outcome_by_key = {}
    for row in races:
        policy = (row["weight"], row["shrink_k"])
        key = (row["date"], row["stadium_number"], row["race_number"])
        policy_keys.setdefault(policy, []).append(key)
        outcome = (row["winning_combination"], row["payout_yen"])
        if key in outcome_by_key and outcome_by_key[key] != outcome:
            raise SystemExit(f"Outcome label differs across adaptive policies: {key}")
        outcome_by_key[key] = outcome
    reference_keys = set(policy_keys[(WEIGHTS[0], SHRINK_K[0])])
    for policy, keys in policy_keys.items():
        if len(keys) != len(set(keys)):
            raise SystemExit(f"Duplicate adaptive race rows for policy {policy}")
        if set(keys) != reference_keys:
            raise SystemExit(f"Adaptive policy sample mismatch: {policy}")
    expected_policy_rows = len(reference_keys) * len(WEIGHTS) * len(SHRINK_K)
    if len(races) != expected_policy_rows:
        raise SystemExit("Adaptive policy row count does not reconcile")

    by_policy = {}
    for k in SHRINK_K:
        for weight in WEIGHTS:
            key = f"weight_{weight}_k_{k}"
            by_policy[key] = summarize([r for r in races if r["weight"] == weight and r["shrink_k"] == k])
    baseline_rows = []
    for key, models in grouped.items():
        if set(models) != set(base.VARIANTS):
            continue
        row = models["base_only"]
        actual, payout = row.get("winning_combination", ""), base.num(row.get("payout_yen"))
        main, backup = base.split(row.get("main_candidates")), base.split(row.get("backup_candidates"))
        if actual and payout is not None and len(main) == 3 and len(backup) == 3:
            winning_ticket_multiplicity = (main + backup).count(actual)
            baseline_rows.append({
                "hit": int(winning_ticket_multiplicity > 0),
                "winning_ticket_multiplicity": winning_ticket_multiplicity,
                "top1": int(actual.split("-")[0] == str(row.get("top1_candidate", ""))),
                "top4": int(actual.split("-")[0] in base.split(row.get("top4_candidates"))),
                "payout_yen": int(payout), "history_boats": 0,
            })
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_chronological_prior_date_features": True,
        "same_day_results_excluded": True,
        "current_race_results_used_only_for_evaluation": True,
        "all_policies_use_identical_race_keys": True,
        "no_duplicate_policy_race_keys": True,
        "outcome_labels_match_across_policies": True,
        "paired_races": len(reference_keys),
        "weights": list(WEIGHTS), "shrink_k": list(SHRINK_K),
        "baseline_live_ticket_reference": summarize(baseline_rows),
        "baseline_duplicate_winning_slot_races_counted": True,
        "baseline_duplicate_winning_slot_races": sum(
            r["winning_ticket_multiplicity"] > 1 for r in baseline_rows
        ),
        "baseline_winning_ticket_slots": sum(
            r["winning_ticket_multiplicity"] for r in baseline_rows
        ),
        "policies": by_policy,
        "method": "profile-rank contribution multiplied by starts/(starts+k), then added to fixed base ranking; no-history racers receive neutral contribution",
        "caveats": [
            "Research-only controlled ranking and six-ticket construction; not the production ticket generator.",
            "ROI is hypothetical at six tickets x 100 yen per race; no actual betting records.",
            "Historical sample is short and may be sparse; policy selection needs forward-only validation.",
            "No live prediction logic or main.py is modified."
        ]
    }
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(races[0]))
        writer.writeheader()
        writer.writerows(races)
    JSON_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
