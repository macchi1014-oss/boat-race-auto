#!/usr/bin/env python3
"""Research-only decomposition of six-ticket misses into axis/position/pairing causes."""
import csv
import json
from collections import defaultdict
from pathlib import Path

PRED = Path("data/second_gen_hierarchical_st_combo.csv")
HISTORY = Path("data/racer_history.csv")
OUT_JSON = Path("data/second_gen_miss_cause_analysis.json")
OUT_CSV = Path("data/second_gen_miss_cause_analysis.csv")
VARIANT = "base_only"
HIGH_PAYOUT = 10000


def read(path):
    if not path.exists():
        raise SystemExit(f"Missing input: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def key(r):
    return (r.get("date", ""), str(r.get("stadium_number", "")), str(r.get("race_number", "")))


def lanes(combo):
    parts = (combo or "").strip().split("-")
    return parts if len(parts) == 3 and all(x in {"1", "2", "3", "4", "5", "6"} for x in parts) else None


def ticket_set(value):
    return [parsed for x in (value or "").split(";")
            if (parsed := lanes(x.strip())) is not None]


def rate(n, d):
    return round(100 * n / d, 2) if d else None


def summarize(items):
    n = len(items)
    categories = defaultdict(int)
    for r in items:
        categories[r["miss_cause"]] += 1
    hits = categories["hit"]
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": rate(hits, n),
        "first_axis_miss": categories["first_axis_miss"],
        "second_position_miss": categories["second_position_miss"],
        "third_position_miss": categories["third_position_miss"],
        "pairing_miss": categories["pairing_miss"],
        "first_axis_correct_miss": sum(categories[x] for x in (
            "second_position_miss", "third_position_miss", "pairing_miss")),
        "first_axis_accuracy_percent": rate(sum(
            1 for r in items if r["axis_correct"]), n),
        "second_place_position_coverage_percent": rate(sum(
            1 for r in items if r["second_covered"]), n),
        "third_place_position_coverage_percent": rate(sum(
            1 for r in items if r["third_covered"]), n),
        "high_payout_races": sum(r["high_payout"] for r in items),
    }


def main():
    predictions = read(PRED)
    history = read(HISTORY)
    participants = defaultdict(list)
    for r in history:
        if all(key(r)):
            participants[key(r)].append(r)

    rows = []
    seen = set()
    for p in predictions:
        if p.get("variant") != VARIANT:
            continue
        k = key(p)
        if k in seen:
            continue
        seen.add(k)
        actual = lanes(p.get("winning_combination"))
        if not actual:
            continue
        payout = int(float(p.get("payout_yen") or 0))
        main = ticket_set(p.get("main_candidates"))
        backup = ticket_set(p.get("backup_candidates"))
        tickets = main + backup
        if len(tickets) != 6:
            continue

        axis = str(p.get("top1_candidate") or "")
        axis_correct = axis == actual[0]
        second_covered = any(t[1] == actual[1] for t in tickets)
        third_covered = any(t[2] == actual[2] for t in tickets)
        exact_hit = any(t == actual for t in tickets)

        if exact_hit:
            cause = "hit"
        elif not axis_correct:
            cause = "first_axis_miss"
        elif not second_covered:
            cause = "second_position_miss"
        elif not third_covered:
            cause = "third_position_miss"
        else:
            cause = "pairing_miss"

        rows.append({
            "date": k[0], "stadium_number": k[1], "race_number": k[2],
            "payout_yen": payout, "high_payout": int(payout >= HIGH_PAYOUT),
            "actual_combo": "-".join(actual), "top1_candidate": axis,
            "axis_correct": int(axis_correct), "second_covered": int(second_covered),
            "third_covered": int(third_covered), "six_ticket_hit": int(exact_hit),
            "miss_cause": cause,
        })

    if not rows:
        raise SystemExit("No settled base_only races with six complete tickets")

    groups = {
        "all_races": rows,
        "high_payout_10000_plus": [r for r in rows if r["high_payout"]],
        "below_10000": [r for r in rows if not r["high_payout"]],
    }
    summary = {name: summarize(group) for name, group in groups.items()}
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "variant": VARIANT,
        "payout_threshold_yen": HIGH_PAYOUT,
        "race_count": len(rows),
        "cause_definitions": {
            "first_axis_miss": "Actual winner differs from predicted top1 axis.",
            "second_position_miss": "Axis is correct, but actual second-place lane appears in none of the six ticket second positions.",
            "third_position_miss": "Axis and second-position lane are covered, but actual third-place lane appears in none of the six ticket third positions.",
            "pairing_miss": "Axis, second-place lane and third-place lane are each covered in their respective positions, but their exact combination is absent.",
            "hit": "Exact winning combination appears in one of the six tickets."
        },
        "groups": summary,
        "caveats": [
            "Retrospective diagnostic only; actual finishing positions are labels, never prediction inputs.",
            "Cause categories are mutually exclusive and ordered: axis, second-position, third-position, then pairing.",
            "High-payout subgroup sizes may be small; percentages are descriptive, not stable forecasts.",
            "No live prediction logic, ticket construction, or main.py is modified."
        ]
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        fields = list(rows[0])
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
