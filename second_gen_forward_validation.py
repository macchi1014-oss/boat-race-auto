#!/usr/bin/env python3
"""Forward-only validation of the fixed R5-R8 conditional ST strategy.

Research only. Keeps settled race records permanently and never rewrites an
already-recorded race/strategy pair. No live prediction code is changed.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_conditional.csv")
OUTPUT = Path("data/second_gen_forward_validation.csv")
SUMMARY = Path("data/second_gen_forward_validation_summary.json")
VALIDATION_START_DATE = "2026-12-02"
STAKE_PER_RACE = 600

FIELDS = [
    "date", "stadium_number", "race_number", "strategy", "race_band",
    "main_candidates", "backup_candidates", "winning_combination",
    "winner_top1", "winner_in_top4", "combo_hit", "payout_yen",
]


def read_rows(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def stats(rows):
    n = len(rows)
    hits = sum(row["combo_hit"] == "1" for row in rows)
    returned = sum(int(float(row["payout_yen"])) for row in rows
                   if row["combo_hit"] == "1")
    stake = n * STAKE_PER_RACE
    return {
        "settled_races": n,
        "six_ticket_hits": hits,
        "hit_rate_percent": round(hits / n * 100, 2) if n else 0,
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(returned / stake * 100, 2) if stake else 0,
    }


def main():
    source_rows = read_rows(SOURCE)
    if not source_rows:
        raise SystemExit("Conditional experiment output is missing or empty.")

    existing = read_rows(OUTPUT)
    stored = {
        (r["date"], r["stadium_number"], r["race_number"], r["strategy"])
        for r in existing
    }
    by_race = defaultdict(dict)
    for row in source_rows:
        if row.get("date", "") < VALIDATION_START_DATE:
            continue
        if row.get("strategy") not in ("baseline", "fallback_R5_R8_only"):
            continue
        # Only finalized races with a known payout enter the forward test.
        if not row.get("winning_combination") or row.get("payout_yen", "") == "":
            continue
        key = (row["date"], row["stadium_number"], row["race_number"])
        by_race[key][row["strategy"]] = row

    added = []
    for key, variants in sorted(by_race.items()):
        if set(variants) != {"baseline", "fallback_R5_R8_only"}:
            continue
        for source_strategy, output_strategy in (
            ("baseline", "baseline"),
            ("fallback_R5_R8_only", "fixed_R5_R8_ST_fallback"),
        ):
            unique = (*key, output_strategy)
            if unique in stored:
                continue
            row = variants[source_strategy]
            added.append({
                "date": row["date"],
                "stadium_number": row["stadium_number"],
                "race_number": row["race_number"],
                "strategy": output_strategy,
                "race_band": row["race_band"],
                "main_candidates": row["main_candidates"],
                "backup_candidates": row["backup_candidates"],
                "winning_combination": row["winning_combination"],
                "winner_top1": row["winner_top1"],
                "winner_in_top4": row["winner_in_top4"],
                "combo_hit": row["combo_hit"],
                "payout_yen": row["payout_yen"],
            })
            stored.add(unique)

    OUTPUT.parent.mkdir(exist_ok=True)
    combined = existing + added
    combined.sort(key=lambda r: (
        r["date"], int(r["stadium_number"]), int(r["race_number"]), r["strategy"]
    ))
    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(combined)

    strategies = ("baseline", "fixed_R5_R8_ST_fallback")
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "validation_start_date": VALIDATION_START_DATE,
        "fixed_rule": "Use st_consistency_fallback_only only for R5-R8; use baseline for all other race numbers.",
        "stake_assumption": "600 yen per race (six tickets x 100 yen); simulated, not actual betting records.",
        "append_only": True,
        "new_records_added": len(added),
        "overall": {
            name: stats([r for r in combined if r["strategy"] == name])
            for name in strategies
        },
        "by_date": {},
        "caveat": "前向き検証専用。開始日より前のレースは含めず、確定済みレースのみ追記する。十分な標本数が集まるまで本番採用判断に使わない。",
    }
    dates = sorted({r["date"] for r in combined if r["date"] >= VALIDATION_START_DATE})
    for date in dates:
        summary["by_date"][date] = {
            name: stats([r for r in combined
                         if r["date"] == date and r["strategy"] == name])
            for name in strategies
        }

    if any(r["date"] < VALIDATION_START_DATE for r in combined):
        raise SystemExit("Pre-validation data detected in forward validation file.")
    for name in strategies:
        keys = [(r["date"], r["stadium_number"], r["race_number"])
                for r in combined if r["strategy"] == name]
        if len(keys) != len(set(keys)):
            raise SystemExit(f"Duplicate race records detected for {name}.")
    if len(combined) % 2:
        raise SystemExit("Forward validation strategy rows are not paired.")
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Forward validation updated: {len(dates)} dates, {len(added)} new strategy rows.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
