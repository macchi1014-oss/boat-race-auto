#!/usr/bin/env python3
"""Research-only paired test of average-rank handling for tied pre-race metrics.

Rebuilds both the production ordinal scoring and an average-rank alternative
from the pre-race evaluation_details saved in race_analysis.csv. Outcomes are
read only after tickets are generated and are used solely as evaluation labels.
No live prediction file is modified.
"""
import csv
import json
from collections import Counter
from itertools import permutations
from pathlib import Path

SOURCE = Path("data/race_analysis.csv")
OUT_JSON = Path("data/second_gen_tie_rank_forward_validation.json")
OUT_CSV = Path("data/second_gen_tie_rank_forward_validation.csv")
STAKE = 600


def rank_points(values, higher, weight, average_ties):
    ordered = sorted(values.items(), key=lambda x: x[1], reverse=higher)
    result = {}
    i = 0
    n = len(ordered)
    while i < n:
        j = i + 1
        while j < n and ordered[j][1] == ordered[i][1]:
            j += 1
        # Original ordinal points are n-i, n-i-1, ...; tied boats receive
        # their shared average when average_ties is enabled.
        if average_ties:
            points = (n - (i + j - 1) / 2) * weight
            for lane, _ in ordered[i:j]:
                result[lane] = points
        else:
            for offset, (lane, _) in enumerate(ordered[i:j]):
                result[lane] = (n - i - offset) * weight
        i = j
    return result


def build_tickets(details, average_ties):
    scores = {str(i): 0.0 for i in range(1, 7)}
    tie_groups = 0
    tied_boats = 0
    metric_count = 0
    for field, detail in details.items():
        values = detail.get("values") or {}
        clean = {str(k): float(v) for k, v in values.items()
                 if v is not None and str(k) in scores}
        if len(clean) != 6:
            continue
        metric_count += 1
        weight = float(detail.get("weight", 1))
        higher = bool(detail.get("higher_is_better", True))
        counts = Counter(clean.values())
        groups = [n for n in counts.values() if n > 1]
        tie_groups += len(groups)
        tied_boats += sum(groups)
        points = rank_points(clean, higher, weight, average_ties)
        for lane, value in points.items():
            scores[lane] += value
    if metric_count < 3:
        return None
    top4 = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = []
    for a, b, c in permutations(top4, 3):
        combos.append((scores[a] * 3 + scores[b] * 2 + scores[c], a, b, c))
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    main = combos[:3]
    if len(main) != 3:
        return None
    axis = main[0][1]
    main_set = {"-".join(x[1:]) for x in main}
    backup = []
    for item in combos:
        combo = "-".join(item[1:])
        if item[1] == axis or combo in main_set:
            continue
        backup.append(combo)
        if len(backup) == 3:
            break
    if len(backup) != 3:
        return None
    return {
        "tickets": set(main_set | set(backup)),
        "main": ["-".join(x[1:]) for x in main],
        "backup": backup,
        "tie_groups": tie_groups,
        "tied_boats": tied_boats,
        "metrics_used": metric_count,
    }


def summarize(rows, key):
    n = len(rows)
    hits = sum(r[key]["hit"] for r in rows)
    returned = sum(r["payout"] for r in rows if r[key]["hit"])
    stake = n * STAKE
    return {
        "races": n, "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2) if n else None,
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if stake else None,
    }


def paired_diagnostics(rows):
    old_return = sum(r["payout"] for r in rows if r["old"]["hit"])
    average_return = sum(r["payout"] for r in rows if r["average"]["hit"])
    average_only = [r for r in rows if r["average"]["hit"] and not r["old"]["hit"]]
    ordinal_only = [r for r in rows if r["old"]["hit"] and not r["average"]["hit"]]
    both = sum(r["old"]["hit"] and r["average"]["hit"] for r in rows)
    neither = sum(not r["old"]["hit"] and not r["average"]["hit"] for r in rows)
    largest = max(average_only, key=lambda r: r["payout"], default=None)
    adjusted_return = average_return - (largest["payout"] if largest else 0)
    stake = len(rows) * STAKE
    return {
        "races": len(rows),
        "average_only_hits": len(average_only),
        "ordinal_only_hits": len(ordinal_only),
        "both_hit": both,
        "neither_hit": neither,
        "average_only_return_yen": sum(r["payout"] for r in average_only),
        "ordinal_only_return_yen": sum(r["payout"] for r in ordinal_only),
        "return_delta_average_minus_ordinal_yen": average_return - old_return,
        "largest_average_only_hit": ({
            "date": largest["date"], "stadium_number": largest["stadium"],
            "race_number": largest["race"], "payout_yen": largest["payout"],
        } if largest else None),
        "average_roi_excluding_largest_average_only_hit_percent": (
            round(100 * adjusted_return / stake, 2) if stake else None
        ),
        "average_return_excluding_largest_average_only_hit_yen": adjusted_return,
        "ordinal_return_yen": old_return,
    }


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Missing source: {SOURCE}")
    rows = []
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if not row.get("evaluation_details") or not row.get("winning_combination"):
                continue
            try:
                details = json.loads(row["evaluation_details"])
                payout = int(float(row["payout_yen"]))
            except (ValueError, TypeError, json.JSONDecodeError):
                continue
            if payout <= 0:
                continue
            old = build_tickets(details, False)
            avg = build_tickets(details, True)
            if old is None or avg is None:
                continue
            rows.append({
                "date": row["date"], "stadium": row["stadium_number"],
                "race": row["race_number"], "winning": row["winning_combination"],
                "payout": payout, "old": {**old, "hit": row["winning_combination"] in old["tickets"]},
                "average": {**avg, "hit": row["winning_combination"] in avg["tickets"]},
            })
    if len(rows) < 20:
        raise SystemExit(f"Insufficient complete paired rows: {len(rows)}")
    rows.sort(key=lambda r: (r["date"], int(r["stadium"]), int(r["race"])))
    dates = sorted({r["date"] for r in rows})
    split_index = max(1, min(len(dates)-1, int(len(dates)*0.7)))
    train_dates, test_dates = set(dates[:split_index]), set(dates[split_index:])
    train = [r for r in rows if r["date"] in train_dates]
    test = [r for r in rows if r["date"] in test_dates]
    changed = sum(r["old"]["tickets"] != r["average"]["tickets"] for r in rows)
    ties = sum(r["average"]["tie_groups"] > 0 for r in rows)
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "pre_race_evaluation_details_only_for_ticket_generation": True,
        "outcomes_used_only_as_evaluation_labels": True,
        "same_races_for_both_methods": True,
        "method": "production ordinal points vs average points for exact metric ties",
        "matched_races": len(rows),
        "date_range": [dates[0], dates[-1]],
        "train_date_range": [min(train_dates), max(train_dates)],
        "test_date_range": [min(test_dates), max(test_dates)],
        "train": {
            "production_ordinal": summarize(train, "old"),
            "average_ties": summarize(train, "average"),
        },
        "test": {
            "production_ordinal": summarize(test, "old"),
            "average_ties": summarize(test, "average"),
        },
        "all_period": {
            "production_ordinal": summarize(rows, "old"),
            "average_ties": summarize(rows, "average"),
        },
        "paired_diagnostics": {
            "train": paired_diagnostics(train),
            "test": paired_diagnostics(test),
            "all_period": paired_diagnostics(rows),
        },
        "ticket_sets_changed": changed,
        "ticket_change_rate_percent": round(100*changed/len(rows), 2),
        "races_with_metric_ties": ties,
        "caveats": [
            "Historical evaluation_details are used as saved pre-race inputs; this is a paired retrospective reconstruction, not a fresh live feed replay.",
            "Average-rank ties are a candidate policy, not automatically superior.",
            "Short sample and high-payout concentration can dominate ROI; retain only if later forward validation confirms.",
            "All returns are hypothetical at six tickets x 100 yen per race.",
            "Paired return differences can be dominated by one high-payout race; test diagnostics include ROI after excluding the largest average-only hit."
        ],
    }
    for label, subset in (("train", train), ("test", test), ("all_period", rows)):
        diagnostic = result["paired_diagnostics"][label]
        if diagnostic["average_only_hits"] + diagnostic["ordinal_only_hits"] + diagnostic["both_hit"] + diagnostic["neither_hit"] != len(subset):
            raise SystemExit(f"Paired hit decomposition does not reconcile: {label}")
        expected_delta = (
            summarize(subset, "average_ties")["return_yen"]
            - summarize(subset, "old")["return_yen"]
        )
        if diagnostic["return_delta_average_minus_ordinal_yen"] != expected_delta:
            raise SystemExit(f"Paired return delta does not reconcile: {label}")
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=[
            "date", "stadium_number", "race_number", "method",
            "hit", "payout_yen", "tickets_changed", "metric_tie_groups",
        ])
        w.writeheader()
        for r in rows:
            for label, key in (("production_ordinal", "old"), ("average_ties", "average")):
                w.writerow({
                    "date": r["date"], "stadium_number": r["stadium"],
                    "race_number": r["race"], "method": label,
                    "hit": int(r[key]["hit"]), "payout_yen": r["payout"],
                    "tickets_changed": int(r["old"]["tickets"] != r["average"]["tickets"]),
                    "metric_tie_groups": r[key]["tie_groups"],
                })
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
