#!/usr/bin/env python3
"""Prospective research-only shadow for role-specific top-five + frozen baseline backup #3.

Tickets are generated before race close using the frozen 0.5|0.5|1.0 role weights.
Only prior-calendar-date racer results are used. The baseline, pure role-specific,
and hybrid six-ticket portfolios are saved append-only and evaluated after settlement.
"""
import csv
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import adaptive_profile_shadow as base

JST = ZoneInfo("Asia/Tokyo")
DATA = Path("data")
SHADOW = DATA / "role_backup3_forward_shadow.csv"
EVALUATION = DATA / "role_backup3_forward_evaluation.csv"
SUMMARY = DATA / "role_backup3_forward_summary.json"
WEIGHTS = (0.5, 0.5, 1.0)
VERSION = "role_backup3_v1_frozen_2026-12-27"
POLICIES = ("baseline", "role_specific", "hybrid_backup3")
FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "version", "role_weights", "baseline_main", "baseline_backup",
    "role_tickets", "hybrid_tickets", "reserved_backup3",
    "prior_history_rows", "profiled_racers", "top4_candidates",
]
EVAL_FIELDS = [
    "date", "stadium_number", "race_number", "policy",
    "winning_combination", "payout_yen", "tickets", "hit", "return_yen",
]

def read_rows(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write_rows(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

def parse_dt(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace(" ", "T"))
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except ValueError:
        return None

def rank_points(records, metrics):
    lanes = list(records)
    result = {}
    for metric, higher in metrics.items():
        observed = {lane: records[lane][metric] for lane in lanes
                    if records[lane] is not None}
        ordered = sorted(observed, key=lambda lane: (
            -observed[lane] if higher else observed[lane], int(lane)))
        points = {lane: len(ordered) - i for i, lane in enumerate(ordered)}
        neutral = (len(lanes) + 1) / 2
        result[metric] = {lane: points.get(lane, neutral) for lane in lanes}
    return result

def role_profile(prior_rows, racer_id, target_course):
    own = [r for r in prior_rows
           if str(r.get("racer_number", "")).strip() == racer_id]
    valid = []
    for r in own:
        place = base.num(r.get("place_number"))
        if place is not None and 1 <= place <= 6:
            valid.append((r, int(place)))
    if not valid:
        return None
    n = len(valid)
    wins = sum(p == 1 for _, p in valid)
    top2 = sum(p <= 2 for _, p in valid)
    top3 = sum(p <= 3 for _, p in valid)
    finish_sum = sum(p for _, p in valid)
    sts = [base.num(r.get("result_start_timing")) for r, _ in valid]
    sts = [x for x in sts if x is not None and 0 < x <= 1]
    same_course = []
    for r, p in valid:
        course = str(r.get("snapshot_course_number", "")).strip()
        if course not in {"1", "2", "3", "4", "5", "6"}:
            course = str(r.get("entry_number", "")).strip()
        if course == target_course:
            same_course.append((r, p))
    cn = len(same_course)
    cw = sum(p == 1 for _, p in same_course)
    c2 = sum(p <= 2 for _, p in same_course)
    c3 = sum(p <= 3 for _, p in same_course)
    return {
        "win": (wins + 3.0) / (n + 18.0),
        "course_win": (cw + 2.0) / (cn + 12.0),
        "top2": (top2 + 6.0) / (n + 18.0),
        "course_top2": (c2 + 4.0) / (cn + 12.0),
        "top3": (top3 + 9.0) / (n + 18.0),
        "course_top3": (c3 + 6.0) / (cn + 12.0),
        "avg_finish": (finish_sum + 18.0 * 3.5) / (n + 18.0),
        "st": (sum(sts) + 20.0 * 0.17) / (len(sts) + 20.0),
        "starts": n,
        "course_starts": cn,
    }

def make_role_tickets(top4, points):
    candidates = []
    for a in top4:
        for b in top4:
            for c in top4:
                if len({a, b, c}) != 3:
                    continue
                score = (
                    3.0 * (points["base"].get(a, 0) + WEIGHTS[0] * points["first"].get(a, 0))
                    + 2.0 * (points["base"].get(b, 0) + WEIGHTS[1] * points["second"].get(b, 0))
                    + 1.0 * (points["base"].get(c, 0) + WEIGHTS[2] * points["third"].get(c, 0))
                )
                candidates.append((score, a, b, c))
    candidates.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    return ["-".join(x[1:]) for x in candidates[:6]]

def parse_current_courses(history):
    """Use only pre-close snapshot metadata for the current race; never use its result fields."""
    courses = {}
    for row in history:
        k = (str(row.get("date", "")), str(row.get("stadium_number", "")),
             str(row.get("race_number", "")))
        racer = str(row.get("racer_number", "")).strip()
        if not racer:
            continue
        captured = parse_dt(row.get("snapshot_captured_at"))
        minutes = base.num(row.get("snapshot_minutes_before_deadline"))
        course = str(row.get("snapshot_course_number", "")).strip()
        if not captured or minutes is None or minutes <= 0:
            continue
        if course not in {"1", "2", "3", "4", "5", "6"}:
            course = str(row.get("entry_number", "")).strip()
        if course not in {"1", "2", "3", "4", "5", "6"}:
            continue
        old = courses.get((k, racer))
        if old is None or captured > old[0]:
            courses[(k, racer)] = (captured, course)
    return courses

def make_candidate(prediction, race, prior_by_racer, current_courses, race_key):
    base_scores = base.current_base_scores(prediction)
    if not any(base_scores.values()):
        return None
    baseline_main = base.split(prediction.get("baseline_main_candidates") or prediction.get("main_candidates"))
    baseline_backup = base.split(prediction.get("baseline_backup_candidates") or prediction.get("backup_candidates"))
    if len(baseline_main) != 3 or len(baseline_backup) != 3 or len(set(baseline_main + baseline_backup)) != 6:
        return None
    # Reject races where the stored legacy baseline cannot be reproduced exactly.
    reproduced = base.make_six_tickets(base_scores)
    if reproduced != (baseline_main, baseline_backup):
        return None
    top4 = sorted(base_scores, key=lambda lane: (-base_scores[lane], int(lane)))[:4]
    if len(top4) != 4:
        return None
    racers = race.get("racers") or {}
    records = {}
    for lane in map(str, range(1, 7)):
        boat = racers.get(lane) or {}
        racer_id = str(boat.get("number", boat.get("racer_number", ""))).strip()
        if not racer_id:
            return None
        current = current_courses.get((race_key, racer_id))
        target_course = current[1] if current else lane
        prior = [r for r in prior_by_racer.get(racer_id, []) if str(r.get("date", "")) < race_key[0]]
        records[lane] = role_profile(prior, racer_id, target_course)
    role_points = rank_points(records, {
        "win": True, "course_win": True, "top2": True, "course_top2": True,
        "top3": True, "course_top3": True, "avg_finish": False, "st": False,
    })
    role_points["base"] = {lane: 4 - i for i, lane in enumerate(top4)}
    role_points["first"] = {
        lane: 0.55 * role_points["win"][lane] + 0.45 * role_points["course_win"][lane]
        for lane in records
    }
    role_points["second"] = {
        lane: 0.45 * role_points["top2"][lane] + 0.35 * role_points["course_top2"][lane]
        + 0.20 * role_points["avg_finish"][lane] for lane in records
    }
    role_points["third"] = {
        lane: 0.40 * role_points["top3"][lane] + 0.30 * role_points["course_top3"][lane]
        + 0.20 * role_points["avg_finish"][lane] + 0.10 * role_points["st"][lane]
        for lane in records
    }
    role_tickets = make_role_tickets(top4, role_points)
    if len(role_tickets) != 6 or len(set(role_tickets)) != 6:
        return None
    reserved = baseline_backup[2]
    chosen = role_tickets[:5]
    if reserved not in chosen:
        chosen.append(reserved)
    else:
        chosen.append(next(t for t in role_tickets[5:] if t not in chosen))
    if len(chosen) != 6 or len(set(chosen)) != 6:
        raise SystemExit(f"Invalid hybrid portfolio: {race_key}")
    return {
        "baseline_main": ";".join(baseline_main),
        "baseline_backup": ";".join(baseline_backup),
        "role_tickets": ";".join(role_tickets),
        "hybrid_tickets": ";".join(chosen),
        "reserved_backup3": reserved,
        "prior_history_rows": sum(len([r for r in prior_by_racer.get(str((racers.get(lane) or {}).get("number", "")).strip(), []) if str(r.get("date", "")) < race_key[0]]) for lane in map(str, range(1, 7))),
        "profiled_racers": sum(x is not None for x in records.values()),
        "top4_candidates": ";".join(top4),
    }

def main():
    now = datetime.now(JST)
    history = base.read_csv(base.HISTORY)
    predictions = base.read_csv(base.PREDICTIONS)
    results = base.read_csv(base.RESULTS)
    history_by_racer = defaultdict(list)
    for row in history:
        racer = str(row.get("racer_number", "")).strip()
        if racer and row.get("date"):
            history_by_racer[racer].append(row)
    current_courses = parse_current_courses(history)
    race_map = {}
    for path in sorted(DATA.glob("????????.json")):
        for date, venue, race_no, race in base.parse_races(path):
            race_map[base.key(date, venue, race_no)] = race
    existing = read_rows(SHADOW)
    existing_map = {(r["date"], r["stadium_number"], r["race_number"]): r for r in existing}
    if len(existing_map) != len(existing):
        raise SystemExit("Duplicate forward-shadow race keys.")
    new_rows = []
    for prediction in predictions:
        k = base.key(prediction.get("date"), prediction.get("stadium_number"), prediction.get("race_number"))
        if k in existing_map:
            continue
        close = parse_dt(prediction.get("closed_at"))
        generated = parse_dt(prediction.get("generated_at"))
        if close is None or generated is None or generated >= close or close <= now:
            continue
        race = race_map.get(k)
        if not race:
            continue
        candidate = make_candidate(prediction, race, history_by_racer, current_courses, k)
        if candidate is None:
            continue
        new_rows.append({
            "date": k[0], "stadium_number": k[1], "race_number": k[2],
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "version": VERSION, "role_weights": "0.5|0.5|1.0",
            **candidate,
        })
    if new_rows:
        existing.extend(new_rows)
        existing.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    if not SHADOW.exists() or new_rows:
        write_rows(SHADOW, FIELDS, existing)

    result_map = {base.key(r.get("date"), r.get("stadium_number"), r.get("race_number")): r for r in results}
    evaluated = read_rows(EVALUATION)
    eval_keys = {(r["date"], r["stadium_number"], r["race_number"], r["policy"]) for r in evaluated}
    for row in existing:
        k = (row["date"], row["stadium_number"], row["race_number"])
        result = result_map.get(k)
        if not result:
            continue
        winning = str(result.get("winning_combination", "")).strip()
        payout = base.num(result.get("payout_yen"))
        if not winning or payout is None:
            continue
        portfolios = {
            "baseline": base.split(row["baseline_main"]) + base.split(row["baseline_backup"]),
            "role_specific": base.split(row["role_tickets"]),
            "hybrid_backup3": base.split(row["hybrid_tickets"]),
        }
        for policy, tickets in portfolios.items():
            ek = (*k, policy)
            if ek in eval_keys:
                continue
            if len(tickets) != 6 or len(set(tickets)) != 6:
                raise SystemExit(f"Invalid frozen {policy} tickets at {k}")
            hit = int(winning in tickets)
            evaluated.append({
                "date": k[0], "stadium_number": k[1], "race_number": k[2],
                "policy": policy, "winning_combination": winning,
                "payout_yen": int(payout), "tickets": ";".join(tickets),
                "hit": hit, "return_yen": int(payout) if hit else 0,
            })
            eval_keys.add(ek)
    if evaluated:
        evaluated.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"]), r["policy"]))
    if not EVALUATION.exists() or evaluated:
        write_rows(EVALUATION, EVAL_FIELDS, evaluated)

    by_policy = {p: [r for r in evaluated if r["policy"] == p] for p in POLICIES}
    key_sets = {p: {(r["date"], r["stadium_number"], r["race_number"]) for r in rs} for p, rs in by_policy.items()}
    common = set.intersection(*(key_sets[p] for p in POLICIES)) if all(key_sets[p] for p in POLICIES) else set()
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "frozen_version": VERSION,
        "frozen_role_weights": "0.5|0.5|1.0",
        "frozen_portfolio_rule": "role-specific top five + baseline backup slot three; if duplicate, use role-specific sixth",
        "captured_races": len(existing),
        "new_rows_added_this_run": len(new_rows),
        "evaluated_races_by_policy": {p: len(by_policy[p]) for p in POLICIES},
        "common_paired_settled_races": len(common),
        "policies": {},
    }
    for p in POLICIES:
        rows = [r for r in by_policy[p] if (r["date"], r["stadium_number"], r["race_number"]) in common]
        n = len(rows)
        hits = sum(int(r["hit"]) for r in rows)
        returned = sum(int(r["return_yen"]) for r in rows)
        stake = n * 600
        summary["policies"][p] = {
            "races": n, "hits": hits,
            "hit_rate_percent": round(100 * hits / n, 2) if n else None,
            "return_yen": returned, "stake_yen": stake,
            "profit_yen": returned - stake,
            "roi_percent": round(100 * returned / stake, 2) if n else None,
        }
    if common:
        maps = {p: {(r["date"], r["stadium_number"], r["race_number"]): r for r in by_policy[p]} for p in POLICIES}
        base_map = maps["baseline"]
        summary["paired_vs_baseline"] = {}
        for p in ("role_specific", "hybrid_backup3"):
            cand = maps[p]
            summary["paired_vs_baseline"][p] = {
                "candidate_only_hits": sum(int(cand[k]["hit"]) == 1 and int(base_map[k]["hit"]) == 0 for k in common),
                "baseline_only_hits": sum(int(cand[k]["hit"]) == 0 and int(base_map[k]["hit"]) == 1 for k in common),
                "both_hit": sum(int(cand[k]["hit"]) == 1 and int(base_map[k]["hit"]) == 1 for k in common),
                "neither_hit": sum(int(cand[k]["hit"]) == 0 and int(base_map[k]["hit"]) == 0 for k in common),
                "return_delta_yen": sum(int(cand[k]["return_yen"]) - int(base_map[k]["return_yen"]) for k in common),
            }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
