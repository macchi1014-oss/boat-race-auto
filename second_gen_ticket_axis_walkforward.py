#!/usr/bin/env python3
# Daily policy selection is frozen per target date using prior settled races only.
"""Research-only daily walk-forward test for backup first-place-axis breadth.

For each target calendar date, select an axis-count policy using settled races
from strictly earlier dates only. Freeze that choice for the entire target day.
"""
import csv
import json
from collections import defaultdict
from itertools import permutations
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_ticket_axis_walkforward.json")
OUT_CSV = Path("data/second_gen_ticket_axis_walkforward.csv")
VARIANT = "base_only"
MIN_TRAIN_RACES = 100


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def build_backup(main, top4, target_axes):
    rank = {lane: i for i, lane in enumerate(top4)}
    ordered = sorted(
        ((3 * rank[a] + 2 * rank[b] + rank[c], a, b, c)
         for a, b, c in permutations(top4, 3)),
        key=lambda x: (x[0], int(x[1]), int(x[2]), int(x[3])))
    main_set = set(main)
    candidates = [x for x in ordered if "-".join(x[1:]) not in main_set]
    backup, axes = [], set()
    for item in candidates:
        combo = "-".join(item[1:])
        if item[1] not in axes:
            backup.append(combo)
            axes.add(item[1])
            if len(axes) >= target_axes:
                break
    for item in candidates:
        combo = "-".join(item[1:])
        if combo not in backup:
            backup.append(combo)
        if len(backup) == 3:
            break
    if len(backup) != 3 or len(set(main + backup)) != 6:
        raise ValueError("Invalid six-ticket construction")
    return set(main + backup)


def score(rows, policy_key):
    settled = [r for r in rows if r["payout_yen"] not in ("", None)]
    hits = [r for r in settled if r["winning_combination"] in r[policy_key]]
    returned = sum(int(r["payout_yen"]) for r in hits)
    stake = len(settled) * 600
    return {
        "races": len(rows),
        "settled_races": len(settled),
        "hits": len(hits),
        "hit_rate_percent": round(100 * len(hits) / len(settled), 2) if settled else None,
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def main():
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        source = list(csv.DictReader(handle))

    grouped = {}
    source_variant_rows = 0
    for row in source:
        if row.get("variant") != VARIANT:
            continue
        source_variant_rows += 1
        key = (row["date"], row["stadium_number"], row["race_number"])
        if key in grouped:
            raise SystemExit(f"Duplicate {VARIANT} race row: {key}")
        grouped[key] = row

    if source_variant_rows != len(grouped):
        raise SystemExit("Source variant row count does not reconcile with unique race keys")

    records = []
    for (date, stadium, race), row in sorted(grouped.items()):
        main_t = split(row.get("main_candidates"))
        backup = list(dict.fromkeys(x for x in split(row.get("backup_candidates")) if x not in main_t))
        top4 = split(row.get("top4_candidates"))
        if len(main_t) != 3 or len(backup) != 3 or len(top4) != 4:
            continue
        records.append({
            "date": date, "stadium_number": stadium, "race_number": race,
            "winning_combination": row.get("winning_combination", ""),
            "payout_yen": row.get("payout_yen", ""),
            "baseline": set(main_t + backup),
            "axes_1": build_backup(main_t, top4, 1),
            "axes_2": build_backup(main_t, top4, 2),
            "axes_3": build_backup(main_t, top4, 3),
        })

    dates = sorted({r["date"] for r in records})
    daily = []
    evaluated = []
    for date in dates:
        train = [r for r in records if r["date"] < date and r["payout_yen"] not in ("", None)]
        target = [r for r in records if r["date"] == date]
        if len(train) < MIN_TRAIN_RACES or not target:
            continue
        train_metrics = {f"axes_{a}": score(train, f"axes_{a}") for a in (1, 2, 3)}
        selected = max((1, 2, 3), key=lambda a: (
            train_metrics[f"axes_{a}"]["roi_percent"] if train_metrics[f"axes_{a}"]["roi_percent"] is not None else -1,
            -abs(a - 2)))
        selected_key = f"axes_{selected}"
        row = {
            "date": date, "train_races": len(train), "target_races": len(target),
            "selected_axis_count": selected,
            "train_roi_axes_1": train_metrics["axes_1"]["roi_percent"],
            "train_roi_axes_2": train_metrics["axes_2"]["roi_percent"],
            "train_roi_axes_3": train_metrics["axes_3"]["roi_percent"],
            "selected_test": score(target, selected_key),
            "baseline_test": score(target, "baseline"),
            "axes_1_test": score(target, "axes_1"),
            "axes_2_test": score(target, "axes_2"),
            "axes_3_test": score(target, "axes_3"),
        }
        daily.append(row)
        for race_row in target:
            evaluated_row = dict(race_row)
            evaluated_row["walkforward_selected"] = race_row[selected_key]
            evaluated.append(evaluated_row)

    if not daily:
        raise SystemExit(f"No walk-forward dates have at least {MIN_TRAIN_RACES} prior settled races")

    aggregate = {
        "walkforward_selected": score(evaluated, "walkforward_selected"),
        "baseline": score(evaluated, "baseline"),
        "axes_1": score(evaluated, "axes_1"),
        "axes_2": score(evaluated, "axes_2"),
        "axes_3": score(evaluated, "axes_3"),
    }
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_calendar_dates_only": True,
        "policy_selected_using_prior_settled_races_only": True,
        "policy_frozen_for_entire_target_date": True,
        "pre_race_ticket_inputs_only": True,
        "payout_used_only_as_outcome_label": True,
        "variant": VARIANT,
        "source_variant_rows": source_variant_rows,
        "unique_source_races": len(grouped),
        "duplicate_race_keys": 0,
        "usable_ticket_races": len(records),
        "minimum_prior_settled_races": MIN_TRAIN_RACES,
        "evaluated_date_range": [daily[0]["date"], daily[-1]["date"]],
        "evaluated_dates": len(daily),
        "daily_decisions": daily,
        "aggregate_test_metrics": aggregate,
        "selected_policy_vs_baseline_roi_delta_points": round(
            aggregate["walkforward_selected"]["roi_percent"] - aggregate["baseline"]["roi_percent"], 2
        ) if aggregate["walkforward_selected"]["roi_percent"] is not None and aggregate["baseline"]["roi_percent"] is not None else None,
        "caveats": [
            "Walk-forward evaluation is still limited by the available historical date range.",
            "Hypothetical stake is six tickets x 100 yen per settled race.",
            "No production prediction or ticket logic is modified."
        ],
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        fields = [
            "date", "train_races", "target_races", "selected_axis_count",
            "train_roi_axes_1", "train_roi_axes_2", "train_roi_axes_3",
            "selected_hits", "selected_hit_rate_percent", "selected_roi_percent", "selected_profit_yen",
            "baseline_hits", "baseline_hit_rate_percent", "baseline_roi_percent", "baseline_profit_yen",
            "axes_1_roi_percent", "axes_2_roi_percent", "axes_3_roi_percent",
        ]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for d in daily:
            writer.writerow({
                "date": d["date"], "train_races": d["train_races"], "target_races": d["target_races"],
                "selected_axis_count": d["selected_axis_count"],
                "train_roi_axes_1": d["train_roi_axes_1"], "train_roi_axes_2": d["train_roi_axes_2"],
                "train_roi_axes_3": d["train_roi_axes_3"],
                "selected_hits": d["selected_test"]["hits"],
                "selected_hit_rate_percent": d["selected_test"]["hit_rate_percent"],
                "selected_roi_percent": d["selected_test"]["roi_percent"],
                "selected_profit_yen": d["selected_test"]["profit_yen"],
                "baseline_hits": d["baseline_test"]["hits"],
                "baseline_hit_rate_percent": d["baseline_test"]["hit_rate_percent"],
                "baseline_roi_percent": d["baseline_test"]["roi_percent"],
                "baseline_profit_yen": d["baseline_test"]["profit_yen"],
                "axes_1_roi_percent": d["axes_1_test"]["roi_percent"],
                "axes_2_roi_percent": d["axes_2_test"]["roi_percent"],
                "axes_3_roi_percent": d["axes_3_test"]["roi_percent"],
            })
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
