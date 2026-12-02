#!/usr/bin/env python3
"""Research-only daily adaptive-reliability walk-forward on matched race samples."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_adaptive_racer_reliability.csv")
PICKS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_adaptive_reliability_walkforward.json")
OUT_CSV = Path("data/second_gen_adaptive_reliability_walkforward.csv")
VARIANT = "base_only"
MIN_TRAIN_RACES = 100


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def metric(rows):
    n = len(rows)
    hits = sum(int(r["hit"]) for r in rows)
    returned = sum(int(float(r["payout_yen"])) for r in rows if int(r["hit"]))
    stake = n * 600
    return {
        "races": n, "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2) if n else None,
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def race_key(row):
    return (row["date"], row["stadium_number"], row["race_number"])


def main():
    with PICKS.open(newline="", encoding="utf-8-sig") as f:
        picks = list(csv.DictReader(f))
    base_rows = {}
    for row in picks:
        if row.get("variant") != VARIANT:
            continue
        key = race_key(row)
        if key in base_rows:
            raise SystemExit(f"Duplicate baseline race key: {key}")
        base_rows[key] = row

    eligible = {}
    for key, row in base_rows.items():
        main_t = split(row.get("main_candidates"))
        backup = list(dict.fromkeys(x for x in split(row.get("backup_candidates"))
                                    if x not in main_t))
        top4 = split(row.get("top4_candidates"))
        if (len(main_t) == 3 and len(set(main_t)) == 3
                and len(backup) == 3 and len(top4) == 4
                and row.get("payout_yen") not in ("", None)
                and row.get("winning_combination")):
            eligible[key] = {
                "row": row, "tickets": set(main_t + backup),
            }

    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        source = list(csv.DictReader(f))
    matched = []
    for row in source:
        key = race_key(row)
        if key not in eligible:
            continue
        baseline_row = eligible[key]["row"]
        if (row.get("winning_combination") != baseline_row.get("winning_combination")
                or int(float(row["payout_yen"])) != int(float(baseline_row["payout_yen"]))):
            raise SystemExit(f"Adaptive/baseline outcome labels differ: {key}")
        if row.get("six_unique") != "1" or len(split(row.get("six_tickets"))) != 6:
            raise SystemExit(f"Invalid adaptive six-ticket row: {race_key(row)}")
        matched.append(row)

    by_policy = defaultdict(list)
    for row in matched:
        by_policy[(row["weight"], row["shrink_k"])].append(row)
    policies = sorted(by_policy, key=lambda p: (float(p[0]), int(p[1])))
    if not policies:
        raise SystemExit("No matched adaptive policy rows")

    policy_keys = {}
    for policy, rows in by_policy.items():
        keys = [race_key(r) for r in rows]
        if len(keys) != len(set(keys)):
            raise SystemExit(f"Duplicate race keys for adaptive policy {policy}")
        policy_keys[policy] = set(keys)
    reference_keys = next(iter(policy_keys.values()))
    if any(keys != reference_keys for keys in policy_keys.values()):
        raise SystemExit("Adaptive policies do not use identical race samples")

    dates = sorted({r["date"] for r in matched})
    daily = []
    selected_rows = []
    baseline_rows = []
    fixed_rows = {p: [] for p in policies}

    for date in dates:
        train_by_policy = []
        for policy in policies:
            train = [r for r in by_policy[policy] if r["date"] < date]
            train_by_policy.append((policy, train, metric(train)))
        # Minimum history is measured as unique settled races, not policy rows.
        prior_count = len(train_by_policy[0][1])
        target_keys = {race_key(r) for r in by_policy[policies[0]]
                       if r["date"] == date}
        if prior_count < MIN_TRAIN_RACES or not target_keys:
            continue

        train_by_policy.sort(key=lambda item: (
            -(item[2]["roi_percent"] if item[2]["roi_percent"] is not None else -1),
            -(item[2]["hit_rate_percent"] if item[2]["hit_rate_percent"] is not None else -1),
            float(item[0][0]), int(item[0][1])))
        selected_policy, selected_train_rows, selected_train_metric = train_by_policy[0]
        target = [r for r in by_policy[selected_policy] if r["date"] == date]
        baseline = []
        for key in target_keys:
            base = eligible[key]
            row = base["row"]
            baseline.append({
                "hit": int(row["winning_combination"] in base["tickets"]),
                "payout_yen": row["payout_yen"],
            })
        if len(target) != len(baseline):
            raise SystemExit(f"Matched target sample mismatch on {date}")

        selected_metric = metric(target)
        baseline_metric = metric(baseline)
        selected_rows.extend(target)
        baseline_rows.extend(baseline)
        for policy in policies:
            fixed_rows[policy].extend(
                r for r in by_policy[policy] if r["date"] == date)
        daily.append({
            "date": date,
            "prior_settled_races": prior_count,
            "target_races": len(target),
            "selected_weight": float(selected_policy[0]),
            "selected_shrink_k": int(selected_policy[1]),
            "selected_train_roi_percent": selected_train_metric["roi_percent"],
            "selected_train_hit_rate_percent": selected_train_metric["hit_rate_percent"],
            "selected_test": selected_metric,
            "baseline_test": baseline_metric,
        })

    if not daily:
        raise SystemExit("No dates meet the minimum prior settled race count")
    selected_aggregate = metric(selected_rows)
    baseline_aggregate = metric(baseline_rows)
    if selected_aggregate["races"] != baseline_aggregate["races"]:
        raise SystemExit("Aggregate adaptive and baseline samples differ")

    fixed_aggregate = []
    for policy in policies:
        m = metric(fixed_rows[policy])
        fixed_aggregate.append({
            "weight": float(policy[0]), "shrink_k": int(policy[1]), **m,
        })

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_calendar_dates_only": True,
        "policy_selected_using_prior_settled_races_only": True,
        "policy_frozen_for_entire_target_date": True,
        "minimum_prior_races_measured_as_unique_races": True,
        "matched_six_ticket_baseline_sample": True,
        "all_adaptive_policies_use_identical_race_keys": True,
        "same_target_races_for_adaptive_and_baseline": True,
        "payout_used_only_as_outcome_label": True,
        "minimum_prior_settled_races": MIN_TRAIN_RACES,
        "eligible_matched_source_races": len(reference_keys),
        "evaluated_dates": len(daily),
        "evaluated_date_range": [daily[0]["date"], daily[-1]["date"]],
        "daily_decisions": daily,
        "aggregate_test_metrics": {
            "walkforward_selected": selected_aggregate,
            "baseline": baseline_aggregate,
            "roi_delta_vs_baseline_points": round(
                selected_aggregate["roi_percent"] - baseline_aggregate["roi_percent"], 2),
        },
        "fixed_policy_aggregates": fixed_aggregate,
        "caveats": [
            "Hypothetical six tickets x 100 yen per race; not actual purchase records.",
            "Short historical date range; no evidence of durable profitability.",
            "Adaptive ranking and ticket construction remain research-only.",
            "No production prediction logic is modified.",
        ],
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        fields = [
            "date", "prior_settled_races", "target_races",
            "selected_weight", "selected_shrink_k",
            "selected_train_roi_percent", "selected_train_hit_rate_percent",
            "selected_test_hits", "selected_test_hit_rate_percent",
            "selected_test_roi_percent", "selected_test_profit_yen",
            "baseline_test_hits", "baseline_test_hit_rate_percent",
            "baseline_test_roi_percent", "baseline_test_profit_yen",
        ]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for d in daily:
            writer.writerow({
                "date": d["date"], "prior_settled_races": d["prior_settled_races"],
                "target_races": d["target_races"],
                "selected_weight": d["selected_weight"],
                "selected_shrink_k": d["selected_shrink_k"],
                "selected_train_roi_percent": d["selected_train_roi_percent"],
                "selected_train_hit_rate_percent": d["selected_train_hit_rate_percent"],
                "selected_test_hits": d["selected_test"]["hits"],
                "selected_test_hit_rate_percent": d["selected_test"]["hit_rate_percent"],
                "selected_test_roi_percent": d["selected_test"]["roi_percent"],
                "selected_test_profit_yen": d["selected_test"]["profit_yen"],
                "baseline_test_hits": d["baseline_test"]["hits"],
                "baseline_test_hit_rate_percent": d["baseline_test"]["hit_rate_percent"],
                "baseline_test_roi_percent": d["baseline_test"]["roi_percent"],
                "baseline_test_profit_yen": d["baseline_test"]["profit_yen"],
            })
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
