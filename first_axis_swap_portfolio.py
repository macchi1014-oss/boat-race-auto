#!/usr/bin/env python3
"""Research-only paired ticket test for switching non-lane-1 first axes to runner-up."""
import csv
import json
import math
import os
from collections import defaultdict
from datetime import datetime
from itertools import permutations

from first_axis_reliability_research import read_csv, key, parse_winner, score_lanes

PREDICTIONS = "data/predictions.csv"
RESULTS = "data/race_results.csv"
OUT_JSON = "data/first_axis_swap_portfolio.json"
OUT_DAILY = "data/first_axis_swap_portfolio_daily.csv"
STAKE = 600


def parse_time(value):
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            return datetime.strptime(value, fmt)
        except (TypeError, ValueError):
            pass
    return None


def parse_tickets(main, backup):
    values = []
    for part in (main, backup):
        values.extend(x.strip() for x in str(part or "").split(";") if x.strip())
    if len(values) != 6 or len(set(values)) != 6:
        return None
    for value in values:
        parts = value.split("-")
        if len(parts) != 3 or any(x not in {"1","2","3","4","5","6"} for x in parts) or len(set(parts)) != 3:
            return None
    return values


def selected_axis_for_rule(current_axis, ranked):
    return current_axis if current_axis == "1" else ranked[1]


def candidate_tickets(scores, ranked, selected_axis):
    top = ranked[:4]
    combinations = []
    for first, second, third in permutations(top, 3):
        score = scores[first] * 3 + scores[second] * 2 + scores[third]
        combinations.append((score, first, second, third))
    combinations.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    main = [f"{a}-{b}-{c}" for _, a, b, c in combinations if a == selected_axis][:3]
    backup = [f"{a}-{b}-{c}" for _, a, b, c in combinations if a != selected_axis][:3]
    tickets = main + backup
    if len(tickets) != 6 or len(set(tickets)) != 6:
        return None
    return tickets


def ticket_hits(tickets, winner):
    return "-".join(winner) in tickets


def summarize(records, field):
    n = len(records)
    if not n:
        return {"races": 0}
    hits = sum(r[field + "_hit"] for r in records)
    returned = sum(r[field + "_return"] for r in records)
    stake = n * STAKE
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2),
        "stake_yen": stake,
        "return_yen": returned,
        "roi_percent": round(100 * returned / stake, 2),
        "net_yen": returned - stake,
    }


def main():
    predictions = read_csv(PREDICTIONS)
    result_map = {key(r): r for r in read_csv(RESULTS) if r.get("winning_combination")}
    evaluated = []
    exclusions = defaultdict(int)
    for prediction in predictions:
        k = key(prediction)
        if not all(k) or k not in result_map:
            continue
        generated = parse_time(prediction.get("generated_at"))
        closed = parse_time(prediction.get("closed_at"))
        if not generated or not closed or generated >= closed:
            exclusions["invalid_or_post_close_time"] += 1
            continue
        try:
            details = json.loads(prediction.get("evaluation_details") or "{}")
        except (TypeError, json.JSONDecodeError):
            exclusions["invalid_details"] += 1
            continue
        scores, ranked, used = score_lanes(details)
        if used < 3 or not ranked:
            exclusions["insufficient_scoring_metrics"] += 1
            continue
        current_axis = str((prediction.get("main_candidates") or "").split(";")[0].split("-")[0])
        if current_axis != ranked[0]:
            exclusions["axis_does_not_match_scored_rank"] += 1
            continue
        baseline = parse_tickets(prediction.get("main_candidates"), prediction.get("backup_candidates"))
        if baseline is None:
            exclusions["invalid_six_ticket_baseline"] += 1
            continue
        result = result_map[k]
        winner = parse_winner(result.get("winning_combination"))
        if not winner:
            exclusions["invalid_result"] += 1
            continue
        try:
            payout = int(float(result.get("payout_yen") or 0))
        except (TypeError, ValueError):
            exclusions["invalid_payout"] += 1
            continue
        if payout < 0:
            exclusions["invalid_payout"] += 1
            continue

        selected_axis = selected_axis_for_rule(current_axis, ranked)
        candidate = (baseline if selected_axis == current_axis
                     else candidate_tickets(scores, ranked, selected_axis))
        if candidate is None:
            exclusions["candidate_generation_failed"] += 1
            continue
        base_hit = ticket_hits(baseline, winner)
        candidate_hit = ticket_hits(candidate, winner)
        evaluated.append({
            "date": k[0], "stadium_number": k[1], "race_number": k[2],
            "axis_lane": current_axis, "runner_up_lane": ranked[1],
            "selected_candidate_axis": selected_axis,
            "switched": int(selected_axis != current_axis),
            "winning_combination": "-".join(winner), "payout_yen": payout,
            "baseline_hit": int(base_hit), "baseline_return": payout if base_hit else 0,
            "candidate_hit": int(candidate_hit), "candidate_return": payout if candidate_hit else 0,
            "baseline_tickets": ";".join(baseline), "candidate_tickets": ";".join(candidate),
        })

    dates = sorted({r["date"] for r in evaluated})
    daily = []
    for date in dates:
        group = [r for r in evaluated if r["date"] == date]
        daily.append({"date": date, **summarize(group, "baseline"),
                      "candidate_hit_rate_percent": summarize(group, "candidate")["hit_rate_percent"],
                      "candidate_roi_percent": summarize(group, "candidate")["roi_percent"],
                      "candidate_net_yen": summarize(group, "candidate")["net_yen"]})
    switched = [r for r in evaluated if r["switched"]]
    non_switched = [r for r in evaluated if not r["switched"]]
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strategy": "Keep current axis when lane 1; otherwise force the score-ranked runner-up as first axis and rebuild the same six-ticket structure from the existing top-four score ranking.",
        "ticket_budget": "Exactly six distinct trifecta tickets per race, hypothetical 600 yen stake.",
        "selection_rule_predeclared_from_prior_diagnostic": True,
        "overall": {
            "baseline": summarize(evaluated, "baseline"),
            "candidate": summarize(evaluated, "candidate"),
            "races_with_changed_axis": len(switched),
            "races_without_changed_axis": len(non_switched),
            "changed_ticket_sets": sum(r["baseline_tickets"] != r["candidate_tickets"] for r in evaluated),
            "baseline_only_hits": sum(r["baseline_hit"] and not r["candidate_hit"] for r in evaluated),
            "candidate_only_hits": sum(r["candidate_hit"] and not r["baseline_hit"] for r in evaluated),
            "same_hit_result": sum(r["baseline_hit"] == r["candidate_hit"] for r in evaluated),
        },
        "by_axis_group": {
            "current_lane1_axis": {
                "baseline": summarize([r for r in non_switched if r["axis_lane"] == "1"], "baseline"),
                "candidate": summarize([r for r in non_switched if r["axis_lane"] == "1"], "candidate"),
            },
            "current_non_lane1_axis": {
                "baseline": summarize(switched, "baseline"),
                "candidate": summarize(switched, "candidate"),
            },
        },
        "dates": len(dates),
        "date_range": [dates[0], dates[-1]] if dates else [],
        "daily": daily,
        "exclusions": dict(exclusions),
        "limitations": [
            "This is a retrospective paired test of a rule selected after inspecting an earlier diagnostic; it is not a clean untouched holdout.",
            "The alternative rebuilds tickets from the stored score details and top-four score order; it does not model race flow or market odds.",
            "The sample may contain multiple model versions; rows are included only when stored first axis agrees with the score-derived top axis and at least three scoring metrics were available.",
            "A better first-axis hit rate does not imply better trifecta ROI.",
            "No production scoring, ticket selection, or staking logic is changed.",
        ],
    }
    Path = __import__("pathlib").Path
    Path(OUT_JSON).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(OUT_DAILY, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(daily[0]) if daily else ["date"])
        writer.writeheader()
        writer.writerows(daily)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
