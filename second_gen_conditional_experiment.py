#!/usr/bin/env python3
"""Research-only conditional ST fallback test using paired ablation rows.

No live prediction code is changed. The input rows were generated with
chronological, no-same-day-leakage history by second_gen_ablation.py.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/second_gen_ablation.csv")
OUTPUT = Path("data/second_gen_conditional.csv")
SUMMARY = Path("data/second_gen_conditional_summary.json")
STAKE = 600
BASE = "baseline"
FALLBACK = "st_consistency_fallback_only"


def summarize(rows):
    n = len(rows)
    settled = [r for r in rows if r["payout_yen"] != ""]
    hits = [r for r in settled if r["combo_hit"] == "1"]
    returned = sum(int(float(r["payout_yen"])) for r in hits)
    top1 = sum(r["winner_top1"] == "1" for r in rows)
    top4 = sum(r["winner_in_top4"] == "1" for r in rows)
    combo_hits = sum(r["combo_hit"] == "1" for r in rows)
    stake = len(settled) * STAKE
    return {
        "races": n,
        "winner_top1": top1,
        "winner_top1_rate_percent": round(top1 / n * 100, 2) if n else 0,
        "winner_in_top4": top4,
        "winner_in_top4_rate_percent": round(top4 / n * 100, 2) if n else 0,
        "six_ticket_hits": combo_hits,
        "six_ticket_hit_rate_percent": round(combo_hits / n * 100, 2) if n else 0,
        "payout_matched_races": len(settled),
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(returned / stake * 100, 2) if stake else 0,
    }


def band(race_no):
    if race_no <= 4:
        return "R1-R4"
    if race_no <= 8:
        return "R5-R8"
    return "R9-R12"


def main():
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        source = list(csv.DictReader(f))
    if not source:
        raise SystemExit("Ablation input is empty")

    by_race = defaultdict(dict)
    for row in source:
        key = (row["date"], row["stadium_number"], row["race_number"])
        by_race[key][row["variant"]] = row

    output = []
    strategies = defaultdict(list)
    for key, variants in sorted(by_race.items()):
        if BASE not in variants or FALLBACK not in variants:
            raise SystemExit(f"Missing paired baseline/fallback row: {key}")
        base = variants[BASE]
        fallback = variants[FALLBACK]
        race_band = band(int(key[2]))
        candidates = {
            "baseline": base,
            "fallback_all_races": fallback,
            "fallback_R5_R8_only": fallback if race_band == "R5-R8" else base,
        }
        for strategy, row in candidates.items():
            result = {
                "date": row["date"], "stadium_number": row["stadium_number"],
                "race_number": row["race_number"], "strategy": strategy,
                "race_band": race_band, "main_candidates": row["main_candidates"],
                "backup_candidates": row["backup_candidates"],
                "winning_combination": row["winning_combination"],
                "winner_top1": row["winner_top1"], "winner_in_top4": row["winner_in_top4"],
                "combo_hit": row["combo_hit"], "payout_yen": row["payout_yen"],
            }
            output.append(result)
            strategies[strategy].append(result)

    fields = [
        "date", "stadium_number", "race_number", "strategy", "race_band",
        "main_candidates", "backup_candidates", "winning_combination",
        "winner_top1", "winner_in_top4", "combo_hit", "payout_yen",
    ]
    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)

    dates = sorted({key[0] for key in by_race})
    split = max(1, len(dates) // 2)
    early, late = set(dates[:split]), set(dates[split:])
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "method": "paired strategies from same chronological no-same-day-leakage ablation rows",
        "date_range": [dates[0], dates[-1]],
        "date_splits": {
            "early": [min(early), max(early)],
            "late": [min(late), max(late)] if late else None,
        },
        "overall": {name: summarize(rows) for name, rows in strategies.items()},
        "by_race_band": {},
        "by_period": {},
        "paired_deltas": {},
        "caveat": "7日程度の探索的検証。条件別成績は選択バイアスと少数標本の影響があり、本番採用・会場別固定設定には使わない。",
    }
    for b in ("R1-R4", "R5-R8", "R9-R12"):
        summary["by_race_band"][b] = {
            name: summarize([r for r in rows if r["race_band"] == b])
            for name, rows in strategies.items()
        }
    for period, date_set in (("early", early), ("late", late)):
        summary["by_period"][period] = {
            name: summarize([r for r in rows if r["date"] in date_set])
            for name, rows in strategies.items()
        }
    for subset_name, selector in (
        ("overall", lambda r: True),
        ("R1-R4", lambda r: r["race_band"] == "R1-R4"),
        ("R5-R8", lambda r: r["race_band"] == "R5-R8"),
        ("R9-R12", lambda r: r["race_band"] == "R9-R12"),
        ("early", lambda r: r["date"] in early),
        ("late", lambda r: r["date"] in late),
    ):
        base_rows = [r for r in strategies["baseline"] if selector(r)]
        conditional_rows = [r for r in strategies["fallback_R5_R8_only"] if selector(r)]
        a, b = summarize(base_rows), summarize(conditional_rows)
        summary["paired_deltas"][subset_name] = {
            "paired_races": len(base_rows),
            "roi_delta_points": round(b["assumed_roi_percent"] - a["assumed_roi_percent"], 2),
            "hit_rate_delta_points": round(b["six_ticket_hit_rate_percent"] - a["six_ticket_hit_rate_percent"], 2),
            "profit_delta_yen": b["assumed_profit_yen"] - a["assumed_profit_yen"],
        }
    expected = len(by_race) * 3
    if len(output) != expected or any(len(v) != len(by_race) for v in strategies.values()):
        raise SystemExit("Paired strategy row counts do not reconcile")
    if any(len(strategies[s]) != len(by_race) for s in strategies):
        raise SystemExit("Strategy race counts differ")
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Conditional ST fallback experiment complete: {len(by_race)} paired races")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
