#!/usr/bin/env python3
"""Paired six-ticket axis challenger backtest; research only.

Compares saved live six-ticket picks with a deterministic first-axis swap to
the score-ranked runner-up, on the identical settled non-lane-1-axis races.
The abstention variant bets only when the original top-two lane score gap >= 10.
"""
import csv, json
from pathlib import Path

PRED = Path("data/predictions.csv")
RESULT = Path("data/race_results.csv")
AUDIT = Path("data/first_axis_reliability_audit.csv")
OUT = Path("data/paired_axis_swap_backtest.json")
STAKE = 600
GAP_THRESHOLD = 10

def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def key(r):
    return (r.get("date", ""), str(r.get("stadium_number", "")), str(r.get("race_number", "")))

def ranked_combos(details):
    scores = {str(i): 0.0 for i in range(1, 7)}
    for metric in details.values():
        if not isinstance(metric, dict):
            continue
        points = metric.get("points") or {}
        if isinstance(points, dict):
            for lane, value in points.items():
                if lane in scores:
                    try: scores[lane] += float(value or 0)
                    except (TypeError, ValueError): pass
    ranked = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = []
    for first in ranked:
        for second in ranked:
            for third in ranked:
                if len({first, second, third}) != 3:
                    continue
                score = scores[first] * 3 + scores[second] * 2 + scores[third]
                combos.append((score, first, second, third))
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    return ranked, combos

def make_six(combos, axis):
    main = [x for x in combos if x[1] == axis][:3]
    backup = [x for x in combos if x[1] != axis][:3]
    return ["-".join(x[1:]) for x in main + backup]

def summarize(rows, hit_key):
    n = len(rows)
    if not n: return {"races": 0}
    hits = sum(r[hit_key] for r in rows)
    returned = sum(r["payout"] for r in rows if r[hit_key])
    stake = n * STAKE
    ordered = sorted(rows, key=lambda r: (r["date"], r["key"]))
    cumulative = peak = max_dd = 0
    losing = max_losing = 0
    for row in ordered:
        cumulative += (row["payout"] if row[hit_key] else 0) - STAKE
        peak = max(peak, cumulative)
        max_dd = max(max_dd, peak - cumulative)
        losing = 0 if row[hit_key] else losing + 1
        max_losing = max(max_losing, losing)
    return {
        "races": n, "hits": hits, "hit_rate_pct": round(100 * hits / n, 2),
        "stake_yen": stake, "return_yen": returned,
        "roi_pct": round(100 * returned / stake, 2),
        "net_yen": returned - stake, "max_drawdown_yen": max_dd,
        "max_losing_streak": max_losing,
    }

def main():
    results = {key(r): r for r in read(RESULT) if r.get("winning_combination")}
    audits = {key(r): r for r in read(AUDIT)}
    records = []
    for p in read(PRED):
        k = key(p); result = results.get(k); audit = audits.get(k)
        if not result or not audit or audit.get("axis_is_lane1") != "0":
            continue
        if not p.get("generated_at") or not p.get("closed_at") or p["generated_at"] >= p["closed_at"]:
            continue
        try: details = json.loads(p.get("evaluation_details") or "{}")
        except (TypeError, json.JSONDecodeError): continue
        if not isinstance(details, dict): continue
        ranked, combos = ranked_combos(details)
        if len(ranked) < 2 or ranked[0] != audit.get("axis_lane") or ranked[1] != audit.get("runner_up_lane"):
            continue
        current = [x for x in (p.get("main_candidates", "") + ";" + p.get("backup_candidates", "")).split(";") if x]
        swapped = make_six(combos, ranked[1])
        winner = result.get("winning_combination", "")
        payout = int(float(result.get("payout_yen") or 0))
        records.append({
            "key": "|".join(k), "date": k[0], "venue": k[1],
            "score_gap": float(audit.get("score_gap") or 0),
            "current_hit": winner in current, "swap_hit": winner in swapped,
            "payout": payout,
        })
    output = {
        "research_only": True, "same_race_paired": True,
        "method": "Keep existing six tickets as baseline; swap main first axis to score-ranked runner-up and fill six unique ranked combinations using the same score formula.",
        "abstention_rule": f"Only bet when score gap >= {GAP_THRESHOLD}; no bet otherwise.",
        "all_non_lane1": {
            "current": summarize(records, "current_hit"),
            "runner_up_swap": summarize(records, "swap_hit"),
        },
        "gap_ge_10_abstention": {
            "races_bet": sum(r["score_gap"] >= GAP_THRESHOLD for r in records),
            "current": summarize([r for r in records if r["score_gap"] >= GAP_THRESHOLD], "current_hit"),
            "runner_up_swap": summarize([r for r in records if r["score_gap"] >= GAP_THRESHOLD], "swap_hit"),
        },
        "paired_outcomes": {
            "current_only_hits": sum(r["current_hit"] and not r["swap_hit"] for r in records),
            "swap_only_hits": sum(r["swap_hit"] and not r["current_hit"] for r in records),
            "both_hit": sum(r["current_hit"] and r["swap_hit"] for r in records),
            "neither_hit": sum(not r["current_hit"] and not r["swap_hit"] for r in records),
        },
        "score_gap_bands": {},
        "daily": {},
    }
    for label, lo, hi in [("0-4.9", 0, 5), ("5-9.9", 5, 10), ("10-14.9", 10, 15), ("15+", 15, float("inf"))]:
        subset = [r for r in records if lo <= r["score_gap"] < hi]
        output["score_gap_bands"][label] = {
            "n": len(subset), "current": summarize(subset, "current_hit"),
            "runner_up_swap": summarize(subset, "swap_hit"),
        }
    by_day = {}
    for r in records:
        d = by_day.setdefault(r["date"], {"races": 0, "current_hits": 0, "swap_hits": 0, "current_return": 0, "swap_return": 0})
        d["races"] += 1
        d["current_hits"] += int(r["current_hit"])
        d["swap_hits"] += int(r["swap_hit"])
        d["current_return"] += r["payout"] if r["current_hit"] else 0
        d["swap_return"] += r["payout"] if r["swap_hit"] else 0
    output["daily"] = by_day
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
