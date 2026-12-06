#!/usr/bin/env python3
"""Research-only 120-way trifecta probability model (pairwise logistic + Plackett-Luce).

Train on 2025 program/preview data and outcomes; evaluate once on 2026.
Predictions are constructed before result/payout fields are read for each race.
No live model or prediction files are modified.
"""
import concurrent.futures
import csv
import itertools
import json
import math
import random

import numpy as np
import time
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

OUT = Path("data/trifecta_probability_shadow")
OUT.mkdir(parents=True, exist_ok=True)
API = "https://boatraceopenapi.github.io"
HEADERS = {"User-Agent": "boat-race-auto-trifecta-probability-research/1.0"}
TRAIN_START, TRAIN_END = date(2025, 1, 1), date(2025, 12, 31)
TEST_START, TEST_END = date(2026, 1, 1), date(2026, 12, 4)
STAKE = 600
PERMUTATIONS = list(itertools.permutations("123456", 3))
LANES = tuple("123456")
CONTINUOUS = ("national_win", "local_win", "motor_top2", "avg_st", "exhibition", "age")
DEFAULTS = {"national_win": 5.5, "local_win": 5.5, "motor_top2": 35.0,
            "avg_st": 0.17, "exhibition": 6.8, "age": 40.0}


def num(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def fetch_day(day):
    session = requests.Session()
    result, errors = {}, {}
    compact = day.replace("-", "")
    for source in ("programs", "previews", "results"):
        url = f"{API}/{source}/v3/{day[:4]}/{compact}.json"
        for attempt in range(4):
            try:
                response = session.get(url, headers=HEADERS, timeout=35)
                if response.status_code == 404:
                    errors[source] = "not_found"
                    break
                response.raise_for_status()
                payload = response.json()
                if not isinstance(payload, dict) or not isinstance(payload.get(source), list):
                    raise ValueError(f"Unexpected {source} response")
                result[source] = payload[source]
                break
            except Exception as exc:
                if attempt == 3:
                    errors[source] = f"{type(exc).__name__}: {exc}"
                else:
                    time.sleep(1 + attempt * 1.5)
    session.close()
    return day, result, errors


def row_key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")),
            str(row.get("number", "")))


def indexed(rows):
    return {row_key(r): r for r in rows if isinstance(r, dict)}


def build_race(program, preview):
    pboats = {str(b.get("racer_boat_number")): b for b in (program.get("boats") or [])
              if b.get("racer_boat_number") is not None}
    vboats = {str(b.get("racer_boat_number")): b for b in (preview.get("boats") or [])
              if b.get("racer_boat_number") is not None}
    if set(pboats) != set(LANES):
        return None
    boats = {}
    for lane in LANES:
        p, v = pboats[lane], vboats.get(lane) or {}
        course = num(v.get("racer_course_number"))
        course = int(course) if course is not None and 1 <= course <= 6 else None
        raw = {
            "national_win": num(p.get("racer_national_top_1_percent")),
            "local_win": num(p.get("racer_local_top_1_percent")),
            "motor_top2": num(p.get("racer_assigned_motor_top_2_percent")),
            "avg_st": num(p.get("racer_average_start_timing")),
            "exhibition": num(v.get("racer_exhibition_time")),
            "age": num(p.get("racer_age")),
        }
        if raw["exhibition"] == 0:
            raw["exhibition"] = None
        if raw["avg_st"] is not None and not 0 < raw["avg_st"] <= 1:
            raw["avg_st"] = None
        # Unknown actual course remains unknown; never substitute the boat lane.
        vector = []
        for field in CONTINUOUS:
            value = raw[field]
            vector.append(DEFAULTS[field] if value is None else value)
            vector.append(float(value is None))
        for n in range(1, 7):
            vector.append(float(course == n))
        for n in range(1, 7):
            vector.append(float(int(lane) == n))
        vector.append(float(course - int(lane)) if course is not None else 0.0)
        vector.append(float(course is None))
        boats[lane] = {"vector": vector, "raw": raw, "course": course}
    return boats


def feature_diff(a, b):
    return [x - y for x, y in zip(a, b)]


def position_choice_features(boats, candidate, first=None, second=None):
    features = list(boats[candidate]["vector"])
    for previous in (first, second):
        if previous is None:
            continue
        features.extend(float(previous == lane) for lane in LANES)
        features.extend(float(boats[previous]["course"] == course) for course in range(1, 7))
    return features


def load_eligible_official_odds():
    predictions_path = Path("data/predictions.csv")
    snapshots_path = Path("data/official_trifecta_odds_snapshots.jsonl")
    if not predictions_path.exists() or not snapshots_path.exists():
        return {}

    def parse_time(value):
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone(timedelta(hours=9)))
        return dt

    predictions = {}
    with predictions_path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            key = (str(row.get("date", "")), str(row.get("stadium_number", "")),
                   str(row.get("race_number", "")))
            predictions[key] = row

    latest = {}
    with snapshots_path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                snap = json.loads(line)
                if snap.get("mapping_verified") is not True or len(snap.get("odds") or {}) != 120:
                    continue
                key = (str(snap.get("date", "")), str(snap.get("stadium_number", "")),
                       str(snap.get("race_number", "")))
                if key not in latest or snap.get("captured_at", "") > latest[key].get("captured_at", ""):
                    latest[key] = snap
            except (ValueError, TypeError):
                continue

    eligible = {}
    for key, snap in latest.items():
        pred = predictions.get(key)
        if not pred or not pred.get("generated_at"):
            continue
        try:
            captured = parse_time(snap["captured_at"])
            generated = parse_time(pred["generated_at"])
            closed = parse_time(snap["closed_at"])
            minutes = float(snap["minutes_to_deadline"])
            odds = {str(k): float(v) for k, v in snap["odds"].items()}
            if (captured < generated or captured >= closed or
                    not 0 <= minutes <= 15 or len(odds) != 120 or
                    any(not math.isfinite(v) or v <= 0 for v in odds.values())):
                continue
        except (KeyError, TypeError, ValueError, OverflowError):
            continue
        eligible[key] = {"odds": odds, "minutes": minutes}
    return eligible


def payout_map(result):
    out = {}
    for item in ((result.get("payouts") or {}).get("trifecta") or []):
        combo = str(item.get("combination") or "").strip()
        amount = num(item.get("amount"))
        if combo and amount is not None and amount > 0:
            out[combo] = int(amount)
    return out


def baseline_tickets(boats):
    # Exact shadow reproduction of production main.py: rank ties receive
    # average occupied-place points; backup excludes the main axis AND main picks.
    metrics = [("national_win", True, 2), ("local_win", True, 1),
               ("motor_top2", True, 2), ("avg_st", False, 1), ("exhibition", False, 2)]
    scores = {lane: 0.0 for lane in LANES}
    used = 0
    for field, higher, weight in metrics:
        vals = [(lane, boats[lane]["raw"][field]) for lane in LANES]
        if any(v is None for _, v in vals):
            continue
        vals.sort(key=lambda x: x[1], reverse=higher)
        index = 0
        while index < len(vals):
            end = index + 1
            while end < len(vals) and vals[end][1] == vals[index][1]:
                end += 1
            tied_points = ((6 - index) + (6 - end + 1)) / 2 * weight
            for lane, _ in vals[index:end]:
                scores[lane] += tied_points
            index = end
        used += 1
    if used < 3:
        return None
    top4 = sorted(LANES, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = [(scores[a] * 3 + scores[b] * 2 + scores[c], a, b, c)
              for a, b, c in itertools.permutations(top4, 3)]
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    main_items = combos[:3]
    main = ["-".join(x[1:]) for x in main_items]
    axis = main_items[0][1]
    main_set = set(main)
    backup = []
    for item in combos:
        combo = "-".join(item[1:])
        if item[1] == axis or combo in main_set:
            continue
        backup.append(combo)
        if len(backup) == 3:
            break
    return main + backup if len(main) == 3 and len(backup) == 3 else None


def softmax_scores(scores):
    values = np.asarray(scores, dtype=float)
    values = np.exp(values - np.max(values))
    return values / values.sum()


def sequential_position_probs(boats, models):
    def score(model, feature_rows):
        scaler = model.named_steps["standardscaler"]
        clf = model.named_steps["logisticregression"]
        matrix = np.asarray(feature_rows, dtype=float)
        return ((matrix - scaler.mean_) / scaler.scale_) @ clf.coef_[0] + clf.intercept_[0]

    p1_scores = score(models[1], [position_choice_features(boats, lane) for lane in LANES])
    p1 = dict(zip(LANES, softmax_scores(p1_scores)))
    p2_features, p2_groups = [], {}
    for first in LANES:
        candidates = [lane for lane in LANES if lane != first]
        start = len(p2_features)
        p2_features.extend(position_choice_features(boats, lane, first=first) for lane in candidates)
        p2_groups[first] = (candidates, start, len(p2_features))
    p2_scores = score(models[2], p2_features)
    p2 = {}
    for first, (candidates, start, end) in p2_groups.items():
        p2[first] = dict(zip(candidates, softmax_scores(p2_scores[start:end])))
    p3_features, p3_groups = [], {}
    for first in LANES:
        for second in LANES:
            if second == first:
                continue
            candidates = [lane for lane in LANES if lane not in (first, second)]
            start = len(p3_features)
            p3_features.extend(position_choice_features(
                boats, lane, first=first, second=second) for lane in candidates)
            p3_groups[(first, second)] = (candidates, start, len(p3_features))
    p3_scores = score(models[3], p3_features)
    p3 = {}
    for pair, (candidates, start, end) in p3_groups.items():
        p3[pair] = dict(zip(candidates, softmax_scores(p3_scores[start:end])))
    probs = {}
    for first in LANES:
        for second in LANES:
            if second == first:
                continue
            for third in LANES:
                if third not in (first, second):
                    probs[f"{first}-{second}-{third}"] = (
                        p1[first] * p2[first][second] * p3[(first, second)][third])
    return probs


def pl_probabilities(utilities):
    weights = {lane: math.exp(max(-30.0, min(30.0, utilities[lane]))) for lane in LANES}
    probs = {}
    total = sum(weights.values())
    for a, b, c in PERMUTATIONS:
        p1 = weights[a] / total
        remaining = total - weights[a]
        p2 = weights[b] / remaining
        p3 = weights[c] / (remaining - weights[b])
        probs[f"{a}-{b}-{c}"] = p1 * p2 * p3
    return probs


def summarize(rows, ticket_field):
    n = len(rows)
    if not n:
        return {"races": 0, "hits": 0, "hit_rate_percent": None, "stake_yen": 0,
                "return_yen": 0, "profit_yen": 0, "roi_percent": None}
    hits = sum(int(r[ticket_field + "_hit"]) for r in rows)
    returned = sum(int(r[ticket_field + "_return"]) for r in rows)
    stake = n * STAKE
    return {"races": n, "hits": hits, "hit_rate_percent": round(100 * hits / n, 3),
            "stake_yen": stake, "return_yen": returned, "profit_yen": returned - stake,
            "roi_percent": round(100 * returned / stake, 3)}


def select_six(probabilities, utilities):
    # Main: three highest-probability orders from the most likely first-place boat.
    # Backup: three highest-probability orders whose winner differs from the main axis.
    axis = max(LANES, key=lambda lane: (utilities[lane], -int(lane)))
    ranked = sorted(probabilities, key=lambda combo: (-probabilities[combo], combo))
    main = [x for x in ranked if x[0] == axis][:3]
    backup = [x for x in ranked if x[0] != axis][:3]
    return main + backup

def select_ticket_strategies(probabilities, utilities):
    """Research-only six-ticket allocations; every strategy uses pre-race probabilities."""
    axes = sorted(LANES, key=lambda lane: (-utilities[lane], int(lane)))
    ranked = sorted(probabilities, key=lambda combo: (-probabilities[combo], combo))
    by_axis = {
        lane: sorted((combo for combo in probabilities if combo[0] == lane),
                     key=lambda combo: (-probabilities[combo], combo))
        for lane in LANES
    }
    primary, secondary, tertiary = axes[:3]
    return {
        "top6": ranked[:6],
        "axis4_backup2": by_axis[primary][:4] + [
            combo for combo in ranked if combo[0] != primary
        ][:2],
        "axis5_backup1": by_axis[primary][:5] + [
            combo for combo in ranked if combo[0] != primary
        ][:1],
        "axis2x3": by_axis[primary][:2] + by_axis[secondary][:2] + by_axis[tertiary][:2],
        "axis3_2_1": by_axis[primary][:3] + by_axis[secondary][:2] + by_axis[tertiary][:1],
        "axis4_1_1": by_axis[primary][:4] + by_axis[secondary][:1] + by_axis[tertiary][:1],
        "axis3_1_1_1": by_axis[primary][:3] + by_axis[secondary][:1] +
                      by_axis[tertiary][:1] + by_axis[axes[3]][:1],
        "axis6": by_axis[primary][:6],
    }



def main():
    days = [(TRAIN_START + timedelta(days=i)).isoformat()
            for i in range((TRAIN_END - TRAIN_START).days + 1)]
    days += [(TEST_START + timedelta(days=i)).isoformat()
             for i in range((TEST_END - TEST_START).days + 1)]
    downloaded, errors = {}, {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(fetch_day, day) for day in days]
        for future in concurrent.futures.as_completed(futures):
            day, payload, day_errors = future.result()
            downloaded[day] = payload
            if day_errors:
                errors[day] = day_errors

    train_x, train_y = [], []
    position_x = {1: [], 2: [], 3: []}
    position_y = {1: [], 2: [], 3: []}
    test_races = []
    diagnostics = {"train_days_complete": 0, "test_days_complete": 0,
                   "train_races": 0, "test_races": 0, "skipped": defaultdict(int)}
    for day in days:
        payload = downloaded.get(day) or {}
        if not all(k in payload for k in ("programs", "previews", "results")):
            diagnostics["skipped"]["incomplete_day"] += 1
            continue
        is_train = day <= TRAIN_END.isoformat()
        diagnostics["train_days_complete" if is_train else "test_days_complete"] += 1
        programs, previews, results = (indexed(payload[k]) for k in ("programs", "previews", "results"))
        for key in sorted(set(programs) & set(previews) & set(results)):
            boats = build_race(programs[key], previews[key])
            if boats is None:
                diagnostics["skipped"]["invalid_six_boats"] += 1
                continue
            result = results[key]
            finish = {}
            for boat in result.get("boats") or []:
                lane = str(boat.get("racer_boat_number") or "").strip()
                place = num(boat.get("racer_place_number"))
                if lane in LANES and place is not None:
                    finish[lane] = int(place)
            payouts = payout_map(result)
            if len(finish) != 6 or len(set(finish.values())) != 6 or not payouts:
                diagnostics["skipped"]["invalid_finish_or_payout"] += 1
                continue
            if is_train:
                # Each unordered pair contributes one comparison; tied places are excluded above.
                for i, a in enumerate(LANES):
                    for b in LANES[i + 1:]:
                        train_x.append(feature_diff(boats[a]["vector"], boats[b]["vector"]))
                        train_y.append(int(finish[a] < finish[b]))
                order = sorted(LANES, key=lambda lane: finish[lane])
                for pos in (1, 2, 3):
                    target = order[pos - 1]
                    for lane in LANES:
                        if pos == 1 or lane not in order[:pos - 1]:
                            position_x[pos].append(position_choice_features(
                                boats, lane,
                                first=order[0] if pos >= 2 else None,
                                second=order[1] if pos >= 3 else None
                            ))
                            position_y[pos].append(int(lane == target))
                diagnostics["train_races"] += 1
            else:
                # Store only pre-race features and outcome labels for later evaluation.
                test_races.append({"date": day, "stadium": key[1], "race": key[2],
                                   "boats": boats, "finish": finish, "payouts": payouts})
                diagnostics["test_races"] += 1

    if diagnostics["train_races"] < 5000 or diagnostics["test_races"] < 1000:
        raise SystemExit(f"Insufficient sample: {dict(diagnostics)}")
    model = make_pipeline(StandardScaler(), LogisticRegression(C=0.25, max_iter=1000, solver="lbfgs"))
    model.fit(train_x, train_y)
    position_models = {}
    for pos in (1, 2, 3):
        pm = make_pipeline(StandardScaler(), LogisticRegression(C=0.25, max_iter=1000, solver="lbfgs"))
        pm.fit(position_x[pos], position_y[pos])
        position_models[pos] = pm

    # Export the frozen 2025-trained inference parameters for a separately
    # validated live integration. No outcome data is required at inference.
    scaler = model.named_steps["standardscaler"]
    classifier = model.named_steps["logisticregression"]
    model_payload = {
        "model_version": "pairwise_plackett_luce_2025_v1",
        "train_period": [TRAIN_START.isoformat(), TRAIN_END.isoformat()],
        "feature_fields": list(CONTINUOUS),
        "defaults": DEFAULTS,
        "lanes": list(LANES),
        "scaler_mean": [float(x) for x in scaler.mean_],
        "scaler_scale": [float(x) for x in scaler.scale_],
        "coefficient": [float(x) for x in classifier.coef_[0]],
        "intercept": float(classifier.intercept_[0]),
        "feature_count": len(scaler.mean_),
        "training_races": int(diagnostics["train_races"]),
        "training_pair_rows": int(len(train_y)),
        "note": "Research-derived frozen parameters; promote to live only after inference parity and live-input validation."
    }
    model_path = OUT / "trifecta_probability_model.json"
    model_path.write_text(json.dumps(model_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    output = []
    daily_deltas = defaultdict(list)
    strategy_names = ("top6", "axis4_backup2", "axis5_backup1", "axis2x3",
                      "axis3_2_1", "axis4_1_1", "axis3_1_1_1", "axis6")
    strategy_daily_deltas = {name: defaultdict(list) for name in strategy_names}
    actual_logloss, actual_top1, probability_mass_errors = [], [], []
    position_actual_logloss, position_probability_mass_errors = [], []
    position_strategy_names = tuple("pos_" + name for name in ("top6", "axis4_backup2", "axis5_backup1", "axis2x3", "axis3_2_1", "axis4_1_1", "axis3_1_1_1", "axis6"))
    position_strategy_daily = {name: defaultdict(list) for name in position_strategy_names}
    position_strategy_totals = {name: {"hits": 0, "returned": 0} for name in position_strategy_names}
    position_logloss = {str(pos): [] for pos in (1, 2, 3)}
    position_accuracy = {str(pos): [] for pos in (1, 2, 3)}
    position_brier = {str(pos): [] for pos in (1, 2, 3)}
    position_calibration = {str(pos): [] for pos in (1, 2, 3)}
    trifecta_brier = []
    official_odds_by_key = load_eligible_official_odds()
    official_odds_rows = []
    official_odds_daily = defaultdict(lambda: defaultdict(list))
    for race in test_races:
        boats = race["boats"]
        pair_logits = {}
        pair_items = [(a, b) for i, a in enumerate(LANES) for b in LANES[i + 1:]]
        pair_features = [
            feature_diff(boats[a]["vector"], boats[b]["vector"])
            for a, b in pair_items
        ]
        # Batch all 15 pairwise inferences for this race to avoid sklearn call overhead.
        pair_values = model.decision_function(pair_features)
        pair_logits = {
            pair: float(value) for pair, value in zip(pair_items, pair_values)
        }
        utilities = {}
        for a in LANES:
            values = []
            for b in LANES:
                if a == b:
                    continue
                values.append(pair_logits[(a, b)] if (a, b) in pair_logits else -pair_logits[(b, a)])
            utilities[a] = sum(values) / len(values)
        probabilities = pl_probabilities(utilities)
        probability_mass_errors.append(abs(sum(probabilities.values()) - 1.0))
        position_probabilities = sequential_position_probs(boats, position_models)
        position_mass_error = abs(sum(position_probabilities.values()) - 1.0)
        ml_tickets = select_six(probabilities, utilities)
        strategy_tickets = select_ticket_strategies(probabilities, utilities)
        position_strategy_tickets = select_ticket_strategies(
            position_probabilities,
            {lane: math.log(max(sum(p for combo, p in position_probabilities.items() if combo.startswith(lane + "-")), 1e-15)) for lane in LANES}
        )
        base_tickets = baseline_tickets(boats)
        if base_tickets is None:
            diagnostics["skipped"]["baseline_unavailable_test"] += 1
            continue
        # Actual finishing order, not sorted lane numbers.
        ordered_finish = sorted(LANES, key=lambda lane: race["finish"][lane])
        actual = "-".join(ordered_finish[:3])
        p_actual = max(probabilities.get(actual, 0.0), 1e-15)
        actual_logloss.append(-math.log(p_actual))
        position_actual_logloss.append(-math.log(max(position_probabilities.get(actual, 0.0), 1e-15)))
        trifecta_brier.append(sum(
            (probabilities[combo] - float(combo == actual)) ** 2
            for combo in probabilities
        ))
        actual_top1.append(int(max(LANES, key=lambda lane: utilities[lane]) ==
                               min(LANES, key=lambda lane: race["finish"][lane])))
        # Marginal probability metrics for each finishing position.
        for position in (1, 2, 3):
            pos_key = str(position)
            marginal = {
                lane: sum(prob for combo, prob in probabilities.items()
                          if combo.split("-")[position - 1] == lane)
                for lane in LANES
            }
            actual_lane = ordered_finish[position - 1]
            actual_p = max(marginal[actual_lane], 1e-15)
            position_logloss[pos_key].append(-math.log(actual_p))
            position_accuracy[pos_key].append(int(
                max(LANES, key=lambda lane: (marginal[lane], -int(lane))) == actual_lane
            ))
            position_brier[pos_key].append(sum(
                (marginal[lane] - float(lane == actual_lane)) ** 2 for lane in LANES
            ))
            position_calibration[pos_key].extend(
                (marginal[lane], int(lane == actual_lane)) for lane in LANES
            )
        position_probability_mass_errors.append(position_mass_error)
        ml_return = sum(race["payouts"].get(t, 0) for t in ml_tickets)
        base_return = sum(race["payouts"].get(t, 0) for t in base_tickets)
        ml_hit, base_hit = int(ml_return > 0), int(base_return > 0)
        row = {"date": race["date"], "stadium_number": race["stadium"],
               "race_number": race["race"], "predicted_axis": ml_tickets[0][0],
               "actual_winner": ordered_finish[0], "actual_trifecta": actual,
               "actual_probability": round(p_actual, 10),
               "ml_tickets": ";".join(ml_tickets), "baseline_tickets": ";".join(base_tickets),
               "ml_hit": ml_hit, "baseline_hit": base_hit,
               "ml_return": ml_return, "baseline_return": base_return}
        for name in strategy_names:
            tickets = strategy_tickets[name]
            returned = sum(race["payouts"].get(t, 0) for t in tickets)
            hit = int(returned > 0)
            row[f"strategy_{name}_tickets"] = ";".join(tickets)
            row[f"strategy_{name}_hit"] = hit
            row[f"strategy_{name}_return"] = returned
            strategy_daily_deltas[name][race["date"]].append((returned - base_return, hit - base_hit))
        for name in position_strategy_names:
            key = name[4:]
            tickets = position_strategy_tickets[key]
            returned = sum(race["payouts"].get(t, 0) for t in tickets)
            hit = int(returned > 0)
            row[f"strategy_{name}_tickets"] = ";".join(tickets)
            row[f"strategy_{name}_hit"] = hit
            row[f"strategy_{name}_return"] = returned
            position_strategy_totals[name]["hits"] += hit
            position_strategy_totals[name]["returned"] += returned
            position_strategy_daily[name][race["date"]].append((returned - base_return, hit - base_hit))
        row["position_probability"] = round(position_probabilities.get(actual, 0.0), 10)
        odds_key = (str(race["date"]), str(race["stadium"]), str(race["race"]))
        odds_info = official_odds_by_key.get(odds_key)
        row["official_odds_eligible"] = 0
        row["official_odds_minutes_to_deadline"] = None
        for strategy in ("model_probability_top6", "market_favorite_top6",
                         "model_value_top6", "model_market_blend_top6"):
            row["official_" + strategy + "_hit"] = None
            row["official_" + strategy + "_return"] = None
        if odds_info:
            odds = odds_info["odds"]
            market_raw = {combo: 1.0 / value for combo, value in odds.items()}
            market_total = sum(market_raw.values())
            market_prob = {combo: value / market_total for combo, value in market_raw.items()}
            blended_prob = {combo: 0.5 * position_probabilities[combo] + 0.5 * market_prob[combo]
                            for combo in position_probabilities}
            odds_strategies = {
                "model_probability_top6": sorted(position_probabilities,
                    key=lambda combo: (-position_probabilities[combo], combo))[:6],
                "market_favorite_top6": sorted(odds, key=lambda combo: (odds[combo], combo))[:6],
                "model_value_top6": sorted(position_probabilities,
                    key=lambda combo: (-(position_probabilities[combo] * odds[combo]), combo))[:6],
                "model_market_blend_top6": sorted(blended_prob,
                    key=lambda combo: (-blended_prob[combo], combo))[:6],
            }
            odds_row = {"date": race["date"], "stadium_number": race["stadium"],
                        "race_number": race["race"], "minutes_to_deadline": odds_info["minutes"]}
            for strategy, tickets in odds_strategies.items():
                returned = sum(race["payouts"].get(ticket, 0) for ticket in tickets)
                hit = int(returned > 0)
                odds_row[strategy + "_tickets"] = ";".join(tickets)
                odds_row[strategy + "_hit"] = hit
                odds_row[strategy + "_return"] = returned
                official_odds_daily[strategy][race["date"]].append((returned, hit))
            odds_row["actual_trifecta"] = actual
            official_odds_rows.append(odds_row)
            row["official_odds_eligible"] = 1
            row["official_odds_minutes_to_deadline"] = odds_info["minutes"]
            for strategy in odds_strategies:
                row["official_" + strategy + "_hit"] = odds_row[strategy + "_hit"]
                row["official_" + strategy + "_return"] = odds_row[strategy + "_return"]
        else:
            row["official_odds_eligible"] = 0
        output.append(row)
        daily_deltas[race["date"]].append((ml_return - base_return, ml_hit - base_hit))

    if len(output) < 1000:
        raise SystemExit("Too few paired test races after baseline alignment")
    ml_summary, base_summary = summarize(output, "ml"), summarize(output, "baseline")

    official_odds_summaries = {}
    official_odds_intervals = {}
    for strategy_index, strategy in enumerate(("model_probability_top6", "market_favorite_top6",
                                                "model_value_top6", "model_market_blend_top6")):
        daily = official_odds_daily[strategy]
        races = sum(len(rows) for rows in daily.values())
        hits = sum(hit for rows in daily.values() for _, hit in rows)
        returned = sum(value for rows in daily.values() for value, _ in rows)
        stake = races * STAKE
        official_odds_summaries[strategy] = {
            "races": races, "hits": hits,
            "hit_rate_percent": round(100 * hits / races, 3) if races else None,
            "stake_yen": stake, "return_yen": returned,
            "profit_yen": returned - stake,
            "roi_percent": round(100 * returned / stake, 3) if stake else None
        }
        days = sorted(daily)
        rng_odds = random.Random(20261230 + strategy_index)
        samples = []
        for _ in range(5000):
            sampled = [rng_odds.choice(days) for _ in days] if days else []
            values = [value for day in sampled for value, _ in daily[day]]
            count = sum(len(daily[day]) for day in sampled)
            if count:
                samples.append(sum(values) / (count * STAKE) * 100)
        samples.sort()
        official_odds_intervals[strategy] = [
            round(samples[int((len(samples)-1)*0.025)], 3),
            round(samples[int((len(samples)-1)*0.975)], 3)
        ] if samples else [None, None]

    position_strategy_summaries = {}
    position_strategy_intervals = {}
    for idx, name in enumerate(position_strategy_names):
        totals = position_strategy_totals[name]
        n = len(output)
        stake = n * STAKE
        position_strategy_summaries[name] = {
            "races": n, "hits": totals["hits"],
            "hit_rate_percent": round(100 * totals["hits"] / n, 3),
            "stake_yen": stake, "return_yen": totals["returned"],
            "profit_yen": totals["returned"] - stake,
            "roi_percent": round(100 * totals["returned"] / stake, 3)
        }
        days_for_strategy = sorted(position_strategy_daily[name])
        rng_pos = random.Random(20261220 + idx)
        samples = []
        for _ in range(2000):
            sampled = [rng_pos.choice(days_for_strategy) for _ in days_for_strategy]
            values = [x[0] for day in sampled for x in position_strategy_daily[name][day]]
            count = sum(len(position_strategy_daily[name][day]) for day in sampled)
            if count:
                samples.append(sum(values) / (count * STAKE) * 100)
        samples.sort()
        position_strategy_intervals[name] = [
            round(samples[int((len(samples)-1)*0.025)], 3),
            round(samples[int((len(samples)-1)*0.975)], 3)
        ] if samples else [None, None]
    strategy_summaries = {}
    strategy_delta_intervals = {}
    for strategy_index, name in enumerate(strategy_names):
        hits = sum(int(row[f"strategy_{name}_hit"]) for row in output)
        returned = sum(int(row[f"strategy_{name}_return"]) for row in output)
        n = len(output)
        stake = n * STAKE
        strategy_summaries[name] = {
            "races": n, "hits": hits,
            "hit_rate_percent": round(100 * hits / n, 3),
            "stake_yen": stake, "return_yen": returned,
            "profit_yen": returned - stake,
            "roi_percent": round(100 * returned / stake, 3),
            "roi_delta_vs_baseline_percentage_points": round(
                100 * (returned - sum(int(row["baseline_return"]) for row in output)) / stake, 3),
            "roi_delta_vs_current_ml_percentage_points": round(
                100 * (returned - sum(int(row["ml_return"]) for row in output)) / stake, 3),
        }
        day_map = strategy_daily_deltas[name]
        strategy_dates = sorted(day_map)
        strategy_rng = random.Random(20261206 + strategy_index)
        samples = []
        for _ in range(2000):
            sampled_days = [strategy_rng.choice(strategy_dates) for _ in strategy_dates]
            deltas = [item[0] for day in sampled_days for item in day_map[day]]
            count = sum(len(day_map[day]) for day in sampled_days)
            if count:
                samples.append(sum(deltas) / (count * STAKE) * 100)
        samples.sort()
        strategy_delta_intervals[name] = [
            round(samples[int((len(samples) - 1) * 0.025)], 3),
            round(samples[int((len(samples) - 1) * 0.975)], 3),
        ] if samples else [None, None]

    def grouped_ticket_metrics(key_name):
        groups = defaultdict(list)
        for row in output:
            groups[str(row[key_name])].append(row)
        result = {}
        for key, rows in sorted(groups.items(), key=lambda item: item[0]):
            count = len(rows)
            ml_hits = sum(int(row["ml_hit"]) for row in rows)
            base_hits = sum(int(row["baseline_hit"]) for row in rows)
            ml_return = sum(int(row["ml_return"]) for row in rows)
            base_return = sum(int(row["baseline_return"]) for row in rows)
            stake = count * STAKE
            result[key] = {
                "races": count,
                "ml_hits": ml_hits,
                "baseline_hits": base_hits,
                "ml_hit_rate_percent": round(100 * ml_hits / count, 3),
                "baseline_hit_rate_percent": round(100 * base_hits / count, 3),
                "ml_roi_percent": round(100 * ml_return / stake, 3),
                "baseline_roi_percent": round(100 * base_return / stake, 3),
                "roi_delta_percentage_points": round(100 * (ml_return - base_return) / stake, 3),
            }
        return result

    axis_winner_counts = defaultdict(lambda: defaultdict(int))
    for row in output:
        axis_winner_counts[str(row["predicted_axis"])][str(row["actual_winner"])] += 1
    axis_winner_matrix = {
        axis: {winner: axis_winner_counts[axis].get(winner, 0) for winner in LANES}
        for axis in LANES
    }
    venue_breakdown = grouped_ticket_metrics("stadium_number")
    selected_axis_breakdown = grouped_ticket_metrics("predicted_axis")
    winner_lane_breakdown = grouped_ticket_metrics("actual_winner")

    # Venue x predicted-axis diagnostics: quantify both over-selection and
    # conditional winner accuracy without applying any correction to tickets.
    venue_axis_breakdown = {}
    venue_groups = defaultdict(list)
    for row in output:
        venue_groups[str(row["stadium_number"])].append(row)
    for venue, rows in sorted(venue_groups.items(), key=lambda item: int(item[0])):
        n = len(rows)
        venue_axis_breakdown[venue] = {}
        for lane in LANES:
            selected = [row for row in rows if str(row["predicted_axis"]) == lane]
            wins = sum(str(row["actual_winner"]) == lane for row in rows)
            correct = sum(str(row["actual_winner"]) == lane for row in selected)
            venue_axis_breakdown[venue][lane] = {
                "races": n,
                "selected_count": len(selected),
                "selected_share_percent": round(100 * len(selected) / n, 3),
                "actual_winner_count": wins,
                "actual_winner_share_percent": round(100 * wins / n, 3),
                "selection_gap_percentage_points": round(100 * (len(selected) - wins) / n, 3),
                "conditional_axis_accuracy_percent": round(100 * correct / len(selected), 3) if selected else None,
            }

    race_segment_breakdown = {}
    segment_groups = defaultdict(list)
    for row in output:
        race_number = int(row["race_number"])
        segment = "R1-4" if race_number <= 4 else ("R5-8" if race_number <= 8 else "R9-12")
        segment_groups[segment].append(row)
    for segment in ("R1-4", "R5-8", "R9-12"):
        rows = segment_groups.get(segment, [])
        if not rows:
            continue
        n = len(rows)
        ml_return = sum(int(row["ml_return"]) for row in rows)
        base_return = sum(int(row["baseline_return"]) for row in rows)
        axis1 = sum(str(row["predicted_axis"]) == "1" for row in rows)
        winner1 = sum(str(row["actual_winner"]) == "1" for row in rows)
        race_segment_breakdown[segment] = {
            "races": n,
            "predicted_axis_1_share_percent": round(100 * axis1 / n, 3),
            "actual_winner_1_share_percent": round(100 * winner1 / n, 3),
            "ml_hit_rate_percent": round(100 * sum(int(row["ml_hit"]) for row in rows) / n, 3),
            "baseline_hit_rate_percent": round(100 * sum(int(row["baseline_hit"]) for row in rows) / n, 3),
            "ml_roi_percent": round(100 * ml_return / (n * STAKE), 3),
            "baseline_roi_percent": round(100 * base_return / (n * STAKE), 3),
            "roi_delta_percentage_points": round(100 * (ml_return - base_return) / (n * STAKE), 3),
        }
    dates = sorted(daily_deltas)
    rng = random.Random(20261205)
    roi_boot, hit_boot = [], []
    for _ in range(2000):
        sampled = [rng.choice(dates) for _ in dates]
        deltas = [item for day in sampled for item in daily_deltas[day]]
        n = len(deltas)
        if n:
            roi_boot.append(sum(x[0] for x in deltas) / (n * STAKE) * 100)
            hit_boot.append(sum(x[1] for x in deltas) / n * 100)
    def ci(values):
        values = sorted(values)
        return [round(values[int((len(values)-1)*0.025)], 3),
                round(values[int((len(values)-1)*0.975)], 3)] if values else [None, None]

    def calibration_bins(samples, bins=10):
        result = []
        for index in range(bins):
            lower, upper = index / bins, (index + 1) / bins
            selected = [(p, y) for p, y in samples
                        if lower <= p < upper or (index == bins - 1 and p == 1.0)]
            result.append({
                "range": [round(lower, 2), round(upper, 2)],
                "count": len(selected),
                "mean_predicted_probability": round(
                    sum(p for p, _ in selected) / len(selected), 5
                ) if selected else None,
                "observed_frequency": round(
                    sum(y for _, y in selected) / len(selected), 5
                ) if selected else None,
            })
        return result

    position_metrics = {}
    for position in ("1", "2", "3"):
        position_metrics[position] = {
            "mean_log_loss": round(
                sum(position_logloss[position]) / len(position_logloss[position]), 5
            ),
            "top_probability_lane_accuracy_percent": round(
                100 * sum(position_accuracy[position]) / len(position_accuracy[position]), 3
            ),
            "mean_multiclass_brier_score": round(
                sum(position_brier[position]) / len(position_brier[position]), 5
            ),
            "calibration_bins": calibration_bins(position_calibration[position]),
        }

    report = {
        "research_only": True, "does_not_change_live_predictions": True,
        "design": "Pairwise logistic comparisons -> Bradley-Terry-style latent utilities -> Plackett-Luce top-three probabilities for all 120 trifectas.",
        "train_period": [TRAIN_START.isoformat(), TRAIN_END.isoformat()],
        "test_period": [TEST_START.isoformat(), TEST_END.isoformat()],
        "feature_source": "programs and previews only; outcome/payout fields are read only after pre-race feature construction",
        "features": list(CONTINUOUS) + ["missingness indicators", "actual course one-hot", "entry lane one-hot", "course-entry difference"],
        "model": "StandardScaler + LogisticRegression(C=0.25); one sample per unordered boat pair",
        "baseline_reproduction": "Exact main.py rank_scores tie handling and main/backup duplicate exclusion; six distinct tickets per race.",
        "stake_assumption": "600 yen per race; six tickets x 100 yen; hypothetical only",
        "diagnostics": {**dict(diagnostics), "skipped": dict(diagnostics["skipped"]),
                       "pairwise_training_rows": len(train_y), "paired_test_rows": len(output),
                       "test_days_with_deltas": len(dates)},
        "ml_six_ticket_results": ml_summary, "baseline_six_ticket_results": base_summary,
        "six_ticket_allocation_strategies": strategy_summaries,
        "official_odds_value_research": {
            "eligibility": "Verified 120-combination official odds; prediction timestamp <= capture < close; capture within 15 minutes of deadline.",
            "eligible_races": len(official_odds_rows),
            "strategies": official_odds_summaries,
            "date_cluster_bootstrap_95pct_ci_roi": official_odds_intervals,
            "note": "Small live-snapshot sample; exploratory only. Market probabilities are normalized inverse odds."
        },
        "position_specific_model": {
            "design": "Three separate choice models: 1st place from all boats, 2nd conditional on the actual/predicted 1st boat's lane and course, and 3rd conditional on the 1st and 2nd boats' lanes and courses. Each position is normalized among remaining boats.",
            "training_candidate_rows": {str(pos): len(position_y[pos]) for pos in (1, 2, 3)},
            "test_mean_exact_trifecta_log_loss": round(sum(position_actual_logloss) / len(position_actual_logloss), 5),
            "maximum_probability_mass_error": round(max(position_probability_mass_errors), 12),
            "six_ticket_allocation_strategies": position_strategy_summaries,
            "strategy_roi_delta_vs_baseline_date_cluster_bootstrap_95pct_ci": position_strategy_intervals
        },
        "strategy_roi_delta_vs_baseline_date_cluster_bootstrap_95pct_ci": strategy_delta_intervals,
        "venue_breakdown": venue_breakdown,
        "venue_axis_breakdown": venue_axis_breakdown,
        "race_segment_breakdown": race_segment_breakdown,
        "selected_axis_breakdown": selected_axis_breakdown,
        "actual_winner_lane_breakdown": winner_lane_breakdown,
        "predicted_axis_vs_actual_winner_counts": axis_winner_matrix,
        "paired_delta_ml_minus_baseline": {
            "roi_percentage_points": round((ml_summary["roi_percent"] or 0) - (base_summary["roi_percent"] or 0), 3),
            "hit_rate_percentage_points": round((ml_summary["hit_rate_percent"] or 0) - (base_summary["hit_rate_percent"] or 0), 3),
            "date_cluster_bootstrap_95pct_ci_roi": ci(roi_boot),
            "date_cluster_bootstrap_95pct_ci_hit_rate": ci(hit_boot),
            "bootstrap_replicates": 2000, "bootstrap_unit": "calendar_date",
        },
        "actual_trifecta_probability": {
            "mean_log_loss": round(sum(actual_logloss) / len(actual_logloss), 5),
            "mean_multiclass_brier_score": round(sum(trifecta_brier) / len(trifecta_brier), 5),
            "top1_winner_accuracy_percent": round(100 * sum(actual_top1) / len(actual_top1), 3),
            "maximum_probability_mass_error": round(max(probability_mass_errors), 12),
            "mean_probability_mass_error": round(sum(probability_mass_errors) / len(probability_mass_errors), 12),
            "interpretation": "Probability model quality is assessed separately from six-ticket ROI.",
        },
        "finishing_position_probability": {
            "description": "Marginal probability metrics by actual 1st, 2nd, and 3rd place; calibration uses all six lane probabilities per race.",
            "positions": position_metrics,
        },
        "caveats": [
            "Historical preview files are final archived snapshots, not guaranteed exact deadline snapshots.",
            "Pairwise comparisons are correlated within races; date-cluster bootstrap is used for ticket outcome deltas.",
            "This is a research benchmark, not a live betting recommendation or proof of profitability.",
            "Only complete six-finisher races with trifecta payouts and baseline-aligned features enter the paired evaluation.",
        ],
    }
    with (OUT / "trifecta_probability_shadow.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    (OUT / "official_odds_value_research.csv").write_text(
        "date,stadium_number,race_number,minutes_to_deadline," +
        ",".join(f"{name}_{suffix}" for name in
                 ("model_probability_top6", "market_favorite_top6", "model_value_top6", "model_market_blend_top6")
                 for suffix in ("tickets", "hit", "return")) + "\n" +
        "".join(",".join(str(row.get(key, "")) for key in
            ("date", "stadium_number", "race_number", "minutes_to_deadline") +
            tuple(f"{name}_{suffix}" for name in
                  ("model_probability_top6", "market_favorite_top6", "model_value_top6", "model_market_blend_top6")
                  for suffix in ("tickets", "hit", "return"))) + "\n"
            for row in official_odds_rows), encoding="utf-8")
    (OUT / "trifecta_probability_shadow.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
