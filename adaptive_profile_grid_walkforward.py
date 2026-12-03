#!/usr/bin/env python3
"""Chronological parameter-grid walk-forward for the adaptive profile shadow model."""
import csv
import json
from collections import defaultdict
from pathlib import Path

import adaptive_profile_shadow as shadow

DATA = Path("data")
OUT_CSV = DATA / "adaptive_profile_grid_walkforward.csv"
OUT_JSON = DATA / "adaptive_profile_grid_walkforward.json"
WEIGHTS = (0.25, 0.5, 1.0)
SHRINKS = (2, 5, 10, 20)
MIN_PRIOR_RACES = 100


def metric(rows, hit_field):
    n = len(rows)
    if not n:
        return {"races": 0, "hits": 0, "hit_rate_percent": None,
                "stake_yen": 0, "return_yen": 0, "profit_yen": 0, "roi_percent": None}
    hits = sum(int(r[hit_field]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[hit_field]))
    stake = n * 600
    return {
        "races": n, "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2),
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2),
    }


def main():
    history = shadow.read_csv(shadow.HISTORY)
    predictions = shadow.read_csv(shadow.PREDICTIONS)
    results = shadow.read_csv(shadow.RESULTS)
    if not history or not predictions or not results:
        raise SystemExit("Required source CSV is missing or empty.")

    history_by_racer = defaultdict(list)
    for row in history:
        racer = str(row.get("racer_number", "")).strip()
        if racer and row.get("date"):
            history_by_racer[racer].append(row)

    pred_map = {shadow.key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
                for r in predictions}
    result_map = {shadow.key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r
                  for r in results}
    race_map = {}
    for path in sorted(DATA.glob("????????.json")):
        for date, venue, race_no, race in shadow.parse_races(path):
            race_map[shadow.key(date, venue, race_no)] = race

    rows = []
    for race_key, prediction in sorted(pred_map.items()):
        date, venue, race_no = race_key
        result = result_map.get(race_key)
        race = race_map.get(race_key)
        if not result or not race:
            continue
        winning = result.get("winning_combination", "")
        payout = shadow.num(result.get("payout_yen"))
        if not winning or payout is None:
            continue

        baseline_main = shadow.split(prediction.get("main_candidates"))
        baseline_backup = shadow.split(prediction.get("backup_candidates"))
        baseline_tickets = baseline_main + baseline_backup
        if len(baseline_main) != 3 or len(baseline_backup) != 3 or len(set(baseline_tickets)) != 6:
            continue

        base_scores = shadow.current_base_scores(prediction)
        if not any(base_scores.values()):
            continue
        reconstructed = shadow.make_six_tickets(base_scores)
        if reconstructed != (baseline_main, baseline_backup):
            continue

        racers = race.get("racers") or {}
        preview_racers = (race.get("preview") or {}).get("racers") or {}
        records, seen = {}, set()
        for lane in map(str, range(1, 7)):
            boat = racers.get(lane) or {}
            preview = preview_racers.get(lane) or {}
            racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
            if not racer_id or racer_id in seen:
                records = {}
                break
            seen.add(racer_id)
            course = str(preview.get("course_number", "")).strip()
            if course not in {"1", "2", "3", "4", "5", "6"}:
                course = lane
            prior = [r for r in history_by_racer.get(racer_id, []) if r.get("date", "") < date]
            records[lane] = shadow.profile_for(prior, racer_id, course)
        if set(records) != set(map(str, range(1, 7))):
            continue

        points = shadow.profile_points(records)
        for weight in WEIGHTS:
            for shrink in SHRINKS:
                adjusted = {}
                for lane, record in records.items():
                    reliability = record["starts"] / (record["starts"] + shrink) if record else 0.0
                    adjusted[lane] = base_scores[lane] + weight * points[lane] * reliability
                main, backup = shadow.make_six_tickets(adjusted)
                tickets = main + backup
                if len(tickets) != 6 or len(set(tickets)) != 6:
                    raise SystemExit(f"Invalid ticket set at {race_key}, weight={weight}, k={shrink}")
                rows.append({
                    "date": date, "stadium_number": venue, "race_number": race_no,
                    "weight": weight, "shrink_k": shrink,
                    "winning_combination": winning, "payout_yen": int(payout),
                    "baseline_hit": int(winning in set(baseline_tickets)),
                    "adaptive_hit": int(winning in set(tickets)),
                    "adaptive_main": ";".join(main), "adaptive_backup": ";".join(backup),
                    "prior_history_boats": sum(x is not None for x in records.values()),
                    "six_unique": 1,
                })

    if not rows:
        raise SystemExit("No paired chronological races found.")
    policies = [(w, k) for w in WEIGHTS for k in SHRINKS]
    keys_by_policy = {}
    for policy in policies:
        subset = [r for r in rows if (r["weight"], r["shrink_k"]) == policy]
        keys = [(r["date"], r["stadium_number"], r["race_number"]) for r in subset]
        if len(keys) != len(set(keys)):
            raise SystemExit(f"Duplicate race keys for policy {policy}")
        keys_by_policy[policy] = set(keys)
    reference = keys_by_policy[policies[0]]
    if any(v != reference for v in keys_by_policy.values()):
        raise SystemExit("Policy race samples do not match exactly")

    dates = sorted({r["date"] for r in rows})
    fixed = []
    for policy in policies:
        subset = [r for r in rows if (r["weight"], r["shrink_k"]) == policy]
        fixed.append({
            "weight": policy[0], "shrink_k": policy[1],
            "adaptive": metric(subset, "adaptive_hit"),
            "baseline": metric(subset, "baseline_hit"),
        })

    # Each target date selects a policy using only earlier settled race outcomes.
    daily, selected_rows, baseline_rows = [], [], []
    for date in dates:
        train = [r for r in rows if r["date"] < date]
        prior_race_count = len({(r["date"], r["stadium_number"], r["race_number"]) for r in train})
        if prior_race_count < MIN_PRIOR_RACES:
            continue
        leaderboard = []
        for policy in policies:
            subset = [r for r in train if (r["weight"], r["shrink_k"]) == policy]
            m = metric(subset, "adaptive_hit")
            leaderboard.append((m["roi_percent"], m["hit_rate_percent"], -policy[0], -policy[1], policy, m))
        selected = max(leaderboard, key=lambda x: x[:4])
        policy = selected[4]
        target = [r for r in rows if r["date"] == date and (r["weight"], r["shrink_k"]) == policy]
        base_target = [r for r in rows if r["date"] == date and
                       (r["weight"], r["shrink_k"]) == policies[0]]
        if len(target) != len(base_target):
            raise SystemExit(f"Target sample mismatch on {date}")
        selected_rows.extend(target)
        baseline_rows.extend(base_target)
        daily.append({
            "date": date, "prior_settled_races": prior_race_count,
            "target_races": len(target), "selected_weight": policy[0],
            "selected_shrink_k": policy[1],
            "selected_train": selected[5],
            "adaptive_test": metric(target, "adaptive_hit"),
            "baseline_test": metric(base_target, "baseline_hit"),
        })

    walkforward = {
        "minimum_prior_races": MIN_PRIOR_RACES,
        "evaluated_dates": len(daily),
        "daily_decisions": daily,
        "adaptive": metric(selected_rows, "adaptive_hit"),
        "baseline": metric(baseline_rows, "baseline_hit"),
        "roi_delta_percentage_points": round(
            metric(selected_rows, "adaptive_hit")["roi_percent"] -
            metric(baseline_rows, "baseline_hit")["roi_percent"], 2) if daily else None,
    }
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_calendar_dates_only": True,
        "parameters_selected_from_prior_dates_only": True,
        "same_race_sample_for_all_policies": True,
        "payout_used_only_as_evaluation_outcome": True,
        "parameter_grid": {"weights": list(WEIGHTS), "shrink_k": list(SHRINKS)},
        "races_per_policy": len(reference),
        "date_range": [dates[0], dates[-1]],
        "fixed_policy_results": fixed,
        "walk_forward": walkforward,
        "caveats": [
            "Six tickets x 100 yen are assumed; not actual purchase records.",
            "Parameter selection uses prior dates only and is frozen for each target date.",
            "Short historical period; the result is exploratory and does not establish profitability.",
            "No live prediction or ticket logic is modified.",
        ],
    }
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
