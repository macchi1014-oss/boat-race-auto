#!/usr/bin/env python3
"""Research-only challenger: original model plus pre-race exhibition start timing.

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
import time
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import requests
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

OUT = Path("data/trifecta_probability_start_shadow")
OUT.mkdir(parents=True, exist_ok=True)
API = "https://boatraceopenapi.github.io"
HEADERS = {"User-Agent": "boat-race-auto-trifecta-probability-research/1.0"}
TRAIN_START, TRAIN_END = date(2025, 1, 1), date(2025, 6, 30)
CAL_START, CAL_END = date(2025, 7, 1), date(2025, 12, 31)
TEST_START, TEST_END = date(2026, 1, 1), date(2026, 12, 4)
STAKE = 600
PERMUTATIONS = list(itertools.permutations("123456", 3))
LANES = tuple("123456")
CONTINUOUS = ("national_win", "local_win", "motor_top2", "avg_st", "exhibition", "preview_st", "age")
DEFAULTS = {"national_win": 5.5, "local_win": 5.5, "motor_top2": 35.0,
            "avg_st": 0.17, "exhibition": 6.8, "preview_st": 0.17, "age": 40.0}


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
            "preview_st": num(v.get("racer_start_timing")),
            "age": num(p.get("racer_age")),
        }
        if raw["exhibition"] == 0:
            raw["exhibition"] = None
        if raw["avg_st"] is not None and not 0 < raw["avg_st"] <= 1:
            raw["avg_st"] = None
        if raw["preview_st"] is not None and not 0 < raw["preview_st"] <= 1:
            raw["preview_st"] = None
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


def select_second_longshot(probabilities, utilities):
    """
    Research challenger: keep the four strongest current tickets, then reserve
    two tickets for second-place lanes 4-6. Choose the best probability ticket
    for each of lanes 4, 5, 6, then take the two strongest distinct extras.
    """
    base = select_six(probabilities, utilities)
    selected = list(base[:4])
    ranked = sorted(probabilities, key=lambda combo: (-probabilities[combo], combo))
    extras = []
    for second_lane in "456":
        candidate = next((combo for combo in ranked
                          if combo[1] == second_lane and combo not in selected), None)
        if candidate is not None:
            extras.append(candidate)
    extras.sort(key=lambda combo: (-probabilities[combo], combo))
    for combo in extras:
        if combo not in selected and len(selected) < 6:
            selected.append(combo)
    # If a lane had no eligible extra, fill remaining slots with best unused tickets.
    for combo in ranked:
        if len(selected) == 6:
            break
        if combo not in selected:
            selected.append(combo)
    return selected[:6]


def select_second_longshot_calibrated(raw_probabilities, calibrated_probabilities, utilities):
    """Keep the raw model's four strongest tickets; rank only the two 4-6 second-place slots with calibrated probabilities."""
    base = select_six(raw_probabilities, utilities)
    selected = list(base[:4])
    ranked = sorted(calibrated_probabilities,
                    key=lambda combo: (-calibrated_probabilities[combo], combo))
    extras = []
    for second_lane in "456":
        candidate = next((combo for combo in ranked
                          if combo[1] == second_lane and combo not in selected), None)
        if candidate is not None:
            extras.append(candidate)
    extras.sort(key=lambda combo: (-calibrated_probabilities[combo], combo))
    for combo in extras:
        if combo not in selected and len(selected) < 6:
            selected.append(combo)
    for combo in ranked:
        if len(selected) == 6:
            break
        if combo not in selected:
            selected.append(combo)
    return selected[:6]


def select_adaptive(probabilities, utilities, second_marginal, low_threshold=0.75, high_threshold=1.50):
    """
    Experimental rule: use 0, 1, or 2 longshot second-place slots according
    to P(second=4/5/6) relative to P(second=1). Thresholds are fixed ex ante.
    """
    longshot_mass = sum(second_marginal[lane] for lane in "456")
    inside_mass = second_marginal["1"]
    ratio = longshot_mass / max(inside_mass, 1e-12)
    k = 0 if ratio < low_threshold else (1 if ratio < high_threshold else 2)
    base = select_six(probabilities, utilities)
    selected = list(base[:6-k])
    ranked = sorted(probabilities, key=lambda combo: (-probabilities[combo], combo))
    extras = []
    for second_lane in "456":
        candidate = next((combo for combo in ranked
                          if combo[1] == second_lane and combo not in selected), None)
        if candidate is not None:
            extras.append(candidate)
    extras.sort(key=lambda combo: (-probabilities[combo], combo))
    for combo in extras:
        if len(selected) >= 6:
            break
        if combo not in selected:
            selected.append(combo)
    for combo in ranked:
        if len(selected) >= 6:
            break
        if combo not in selected:
            selected.append(combo)
    return selected[:6], k, ratio


def main():
    days = [(TRAIN_START + timedelta(days=i)).isoformat()
            for i in range((TRAIN_END - TRAIN_START).days + 1)]
    days += [(CAL_START + timedelta(days=i)).isoformat()
             for i in range((CAL_END - CAL_START).days + 1)]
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
    calibration_races, test_races = [], []
    diagnostics = {"train_days_complete": 0, "test_days_complete": 0,
                   "train_races": 0, "test_races": 0, "skipped": defaultdict(int)}
    for day in days:
        payload = downloaded.get(day) or {}
        if not all(k in payload for k in ("programs", "previews", "results")):
            diagnostics["skipped"]["incomplete_day"] += 1
            continue
        is_train = day <= TRAIN_END.isoformat()
        is_calibration = CAL_START.isoformat() <= day <= CAL_END.isoformat()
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
            if len(finish) != 6 or len(set(finish.values())) != 6:
                diagnostics["skipped"]["invalid_finish"] += 1
                continue
            if is_calibration:
                calibration_races.append({"date": day, "stadium": key[1], "race": key[2],
                                           "boats": boats, "finish": finish})
                continue
            if not payouts:
                diagnostics["skipped"]["missing_payout"] += 1
                continue
            if is_train:
                # Each unordered pair contributes one comparison; tied places are excluded above.
                for i, a in enumerate(LANES):
                    for b in LANES[i + 1:]:
                        train_x.append(feature_diff(boats[a]["vector"], boats[b]["vector"]))
                        train_y.append(int(finish[a] < finish[b]))
                diagnostics["train_races"] += 1
            else:
                # Store only pre-race features and outcome labels for later evaluation.
                test_races.append({"date": day, "stadium": key[1], "race": key[2],
                                   "boats": boats, "finish": finish, "payouts": payouts})
                diagnostics["test_races"] += 1

    if diagnostics["train_races"] < 2500 or len(calibration_races) < 1000 or diagnostics["test_races"] < 1000:
        raise SystemExit("Insufficient train/calibration/test sample")
    model = make_pipeline(StandardScaler(), LogisticRegression(C=0.25, max_iter=1000, solver="lbfgs"))
    model.fit(train_x, train_y)

    # Export the frozen 2025-trained inference parameters for a separately
    # validated live integration. No outcome data is required at inference.
    scaler = model.named_steps["standardscaler"]
    classifier = model.named_steps["logisticregression"]
    model_payload = {
        "model_version": "pairwise_plackett_luce_2025_preview_st_v1",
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

    def infer_second_marginal(race):
        boats = race["boats"]
        pair_items = [(a, b) for i, a in enumerate(LANES) for b in LANES[i + 1:]]
        pair_features = [feature_diff(boats[a]["vector"], boats[b]["vector"]) for a, b in pair_items]
        pair_values = model.decision_function(pair_features)
        pair_logits = {pair: float(value) for pair, value in zip(pair_items, pair_values)}
        utilities = {}
        for a in LANES:
            values = [pair_logits[(a, b)] if (a, b) in pair_logits else -pair_logits[(b, a)]
                      for b in LANES if b != a]
            utilities[a] = sum(values) / len(values)
        probabilities = pl_probabilities(utilities)
        marginal = {lane: sum(prob for combo, prob in probabilities.items()
                              if combo.split("-")[1] == lane) for lane in LANES}
        return utilities, probabilities, marginal

    calibration_x, calibration_y = [], []
    for race in calibration_races:
        _, _, marginal = infer_second_marginal(race)
        calibration_x.append([math.log(max(marginal[lane], 1e-8)) for lane in LANES])
        calibration_y.append(sorted(LANES, key=lambda lane: race["finish"][lane])[1])
    calibrator = LogisticRegression(C=1.0, max_iter=1000, solver="lbfgs")
    calibrator.fit(calibration_x, calibration_y)
    calibration_classes = [str(x) for x in calibrator.classes_]
    if set(calibration_classes) != set(LANES):
        raise SystemExit("Calibration did not observe all six second-place lanes")

    output = []
    daily_deltas = defaultdict(list)
    actual_logloss, actual_top1, probability_mass_errors = [], [], []
    position_logloss = {str(pos): [] for pos in (1, 2, 3)}
    position_accuracy = {str(pos): [] for pos in (1, 2, 3)}
    position_brier = {str(pos): [] for pos in (1, 2, 3)}
    position_calibration = {str(pos): [] for pos in (1, 2, 3)}
    trifecta_brier = []
    for race in test_races:
        boats = race["boats"]
        utilities, probabilities, second_marginal = infer_second_marginal(race)
        probability_mass_errors.append(abs(sum(probabilities.values()) - 1.0))
        cal_probs = calibrator.predict_proba([[
            math.log(max(second_marginal[lane], 1e-8)) for lane in LANES
        ]])[0]
        calibrated_second = {lane: 0.0 for lane in LANES}
        for class_name, probability in zip(calibration_classes, cal_probs):
            calibrated_second[class_name] = float(probability)
        calibrated_probabilities = {
            combo: probability * calibrated_second[combo.split("-")[1]] /
                   max(second_marginal[combo.split("-")[1]], 1e-12)
            for combo, probability in probabilities.items()
        }
        calibrated_tickets = select_six(calibrated_probabilities, utilities)
        calibrated_position_tickets = select_second_longshot(calibrated_probabilities, utilities)
        calibrated_extra_tickets = select_second_longshot_calibrated(
            probabilities, calibrated_probabilities, utilities
        )
        adaptive_tickets, adaptive_k, adaptive_ratio = select_adaptive(
            probabilities, utilities, second_marginal
        )
        adaptive_calibrated_tickets, adaptive_calibrated_k, adaptive_calibrated_ratio = select_adaptive(
            calibrated_probabilities, utilities, calibrated_second
        )
        threshold_grid = [(low, high) for low in (0.75, 1.00, 1.25)
                          for high in (1.50, 1.75, 2.00, 2.25) if high > low]
        grid_outputs = {}
        for low, high in threshold_grid:
            tickets, slots, ratio = select_adaptive(
                calibrated_probabilities, utilities, calibrated_second,
                low_threshold=low, high_threshold=high
            )
            label = f"l{low:.2f}_h{high:.2f}".replace(".", "_")
            returned = sum(race["payouts"].get(t, 0) for t in tickets)
            grid_outputs[label] = {"tickets": tickets, "slots": slots, "ratio": ratio,
                                   "return": returned, "hit": int(returned > 0)}
        ml_tickets = select_six(probabilities, utilities)
        position_tickets = select_second_longshot(probabilities, utilities)
        base_tickets = baseline_tickets(boats)
        if base_tickets is None:
            diagnostics["skipped"]["baseline_unavailable_test"] += 1
            continue
        # Actual finishing order, not sorted lane numbers.
        ordered_finish = sorted(LANES, key=lambda lane: race["finish"][lane])
        actual = "-".join(ordered_finish[:3])
        p_actual = max(probabilities.get(actual, 0.0), 1e-15)
        actual_logloss.append(-math.log(p_actual))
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
        ml_return = sum(race["payouts"].get(t, 0) for t in ml_tickets)
        position_return = sum(race["payouts"].get(t, 0) for t in position_tickets)
        base_return = sum(race["payouts"].get(t, 0) for t in base_tickets)
        adaptive_return = sum(race["payouts"].get(t, 0) for t in adaptive_tickets)
        adaptive_calibrated_return = sum(race["payouts"].get(t, 0) for t in adaptive_calibrated_tickets)
        calibrated_return = sum(race["payouts"].get(t, 0) for t in calibrated_tickets)
        calibrated_position_return = sum(race["payouts"].get(t, 0) for t in calibrated_position_tickets)
        calibrated_extra_return = sum(race["payouts"].get(t, 0) for t in calibrated_extra_tickets)
        ml_hit, position_hit, base_hit = int(ml_return > 0), int(position_return > 0), int(base_return > 0)
        preview_st_available_boats = sum(
            boats[lane]["raw"]["preview_st"] is not None for lane in LANES
        )
        output.append({"date": race["date"], "stadium_number": race["stadium"],
                       "race_number": race["race"],
                       "preview_st_available_boats": preview_st_available_boats,
                       "predicted_axis": ml_tickets[0][0],
                       "actual_winner": ordered_finish[0], "actual_trifecta": actual,
                       "actual_probability": round(p_actual, 10),
                       "ml_tickets": ";".join(ml_tickets),
                       "position_tickets": ";".join(position_tickets),
                       "baseline_tickets": ";".join(base_tickets),
                       "adaptive_tickets": ";".join(adaptive_tickets),
                       "adaptive_calibrated_tickets": ";".join(adaptive_calibrated_tickets),
                       "calibrated_tickets": ";".join(calibrated_tickets),
                       "calibrated_position_tickets": ";".join(calibrated_position_tickets),
                       "calibrated_extra_tickets": ";".join(calibrated_extra_tickets),
                       "adaptive_k": adaptive_k, "adaptive_longshot_to_inside_second_ratio": round(adaptive_ratio, 6),
                       "adaptive_calibrated_k": adaptive_calibrated_k,
                       "adaptive_calibrated_longshot_to_inside_second_ratio": round(adaptive_calibrated_ratio, 6),
                       **{f"grid_{label}_k": item["slots"] for label, item in grid_outputs.items()},
                       **{f"grid_{label}_hit": item["hit"] for label, item in grid_outputs.items()},
                       **{f"grid_{label}_return": item["return"] for label, item in grid_outputs.items()},
                       "p2_lane1": round(second_marginal["1"], 8),
                       "p2_lane2": round(second_marginal["2"], 8),
                       "p2_lane3": round(second_marginal["3"], 8),
                       "p2_lane4": round(second_marginal["4"], 8),
                       "p2_lane5": round(second_marginal["5"], 8),
                       "p2_lane6": round(second_marginal["6"], 8),
                       "p2_lane456": round(sum(second_marginal[x] for x in "456"), 8),
                       **{f"cal_p2_lane{lane}": round(calibrated_second[lane], 8) for lane in LANES},
                       "ml_hit": ml_hit, "position_hit": position_hit, "baseline_hit": base_hit,
                       "adaptive_hit": int(adaptive_return > 0),
                       "adaptive_calibrated_hit": int(adaptive_calibrated_return > 0),
                       "calibrated_hit": int(calibrated_return > 0),
                       "calibrated_position_hit": int(calibrated_position_return > 0),
                       "calibrated_extra_hit": int(calibrated_extra_return > 0),
                       "ml_return": ml_return, "position_return": position_return,
                       "baseline_return": base_return, "adaptive_return": adaptive_return,
                       "adaptive_calibrated_return": adaptive_calibrated_return,
                       "calibrated_return": calibrated_return,
                       "calibrated_position_return": calibrated_position_return,
                       "calibrated_extra_return": calibrated_extra_return})
        daily_deltas[race["date"]].append((ml_return - base_return, ml_hit - base_hit))

    if len(output) < 1000:
        raise SystemExit("Too few paired test races after baseline alignment")
    ml_summary, position_summary, base_summary = (
        summarize(output, "ml"), summarize(output, "position"), summarize(output, "baseline")
    )
    adaptive_summary = summarize(output, "adaptive")
    adaptive_calibrated_summary = summarize(output, "adaptive_calibrated")
    calibrated_summary = summarize(output, "calibrated")
    calibrated_position_summary = summarize(output, "calibrated_position")
    calibrated_extra_summary = summarize(output, "calibrated_extra")
    threshold_grid_summary = {}
    for low, high in threshold_grid:
        label = f"l{low:.2f}_h{high:.2f}".replace(".", "_")
        hit_field, return_field, slot_field = f"grid_{label}_hit", f"grid_{label}_return", f"grid_{label}_k"
        n = len(output)
        returned = sum(int(row[return_field]) for row in output)
        hits = sum(int(row[hit_field]) for row in output)
        threshold_grid_summary[label] = {
            "low_threshold": low, "high_threshold": high, "races": n,
            "hits": hits, "hit_rate_percent": round(100 * hits / n, 3),
            "stake_yen": n * STAKE, "return_yen": returned,
            "profit_yen": returned - n * STAKE,
            "roi_percent": round(100 * returned / (n * STAKE), 3),
            "slot_count_distribution": {
                str(k): sum(int(row[slot_field]) == k for row in output) for k in (0, 1, 2)
            },
        }

    # Position-specific capture diagnostics for the current and second-slot challenger.
    actual_orders = [row["actual_trifecta"].split("-") if "actual_trifecta" in row else None
                     for row in output]
    position_capture = {}
    for model_name, ticket_field in (("current", "ml_tickets"), ("second_slot_challenger", "position_tickets"),
                                     ("baseline", "baseline_tickets")):
        exact_second = []
        longshot_second = []
        any_position_second = []
        for row in output:
            actual_order = row["actual_trifecta"].split("-")
            tickets = [x.split("-") for x in row[ticket_field].split(";")]
            exact_second.append(any(t[1] == actual_order[1] for t in tickets))
            any_position_second.append(any(actual_order[1] in t for t in tickets))
            if int(actual_order[1]) >= 4:
                longshot_second.append(any(t[1] == actual_order[1] for t in tickets))
        position_capture[model_name] = {
            "actual_second_lane_covered_in_second_position_percent": round(100 * sum(exact_second) / len(exact_second), 3),
            "actual_second_lane_covered_any_position_percent": round(100 * sum(any_position_second) / len(any_position_second), 3),
            "actual_second_lane_4_to_6_covered_in_second_position_percent": round(
                100 * sum(longshot_second) / len(longshot_second), 3
            ) if longshot_second else None,
            "actual_second_lane_4_to_6_sample": len(longshot_second),
        }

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

    adaptive_segment_breakdown = {}
    for segment in ("R1-4", "R5-8", "R9-12"):
        rows = [row for row in output if (
            "R1-4" if int(row["race_number"]) <= 4 else
            ("R5-8" if int(row["race_number"]) <= 8 else "R9-12")
        ) == segment]
        if rows:
            n = len(rows)
            adaptive_segment_breakdown[segment] = {
                "races": n,
                "hit_rate_percent": round(100 * sum(int(row["adaptive_hit"]) for row in rows) / n, 3),
                "roi_percent": round(100 * sum(int(row["adaptive_return"]) for row in rows) / (n * STAKE), 3),
                "roi_delta_vs_current_pp": round(100 * sum(int(row["adaptive_return"]) - int(row["ml_return"]) for row in rows) / (n * STAKE), 3),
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

    second_lane_calibration = {}
    for lane in LANES:
        predicted = [float(row[f"p2_lane{lane}"]) for row in output]
        observed = [int(row["actual_trifecta"].split("-")[1] == lane) for row in output]
        bins = []
        for index in range(10):
            lower, upper = index / 10, (index + 1) / 10
            selected = [(p, y) for p, y in zip(predicted, observed)
                        if lower <= p < upper or (index == 9 and p == 1.0)]
            bins.append({
                "range": [round(lower, 2), round(upper, 2)],
                "races": len(selected),
                "mean_predicted": round(sum(p for p, _ in selected) / len(selected), 5) if selected else None,
                "observed_frequency": round(sum(y for _, y in selected) / len(selected), 5) if selected else None,
            })
        mean_predicted = sum(predicted) / len(predicted)
        observed_frequency = sum(observed) / len(observed)
        second_lane_calibration[lane] = {
            "races": len(output),
            "mean_predicted_probability": round(mean_predicted, 5),
            "observed_frequency": round(observed_frequency, 5),
            "calibration_gap_pp": round((mean_predicted - observed_frequency) * 100, 3),
            "binary_brier_score": round(sum((p-y)**2 for p, y in zip(predicted, observed)) / len(output), 5),
            "bins": bins,
        }

    calibrated_lane_metrics = {}
    for lane in LANES:
        raw_p = [float(row[f"p2_lane{lane}"]) for row in output]
        cal_p = [float(row[f"cal_p2_lane{lane}"]) for row in output]
        observed = [int(row["actual_trifecta"].split("-")[1] == lane) for row in output]
        raw_brier = sum((p-y)**2 for p, y in zip(raw_p, observed)) / len(output)
        cal_brier = sum((p-y)**2 for p, y in zip(cal_p, observed)) / len(output)
        calibrated_lane_metrics[lane] = {
            "observed_frequency_percent": round(100 * sum(observed) / len(observed), 3),
            "raw_mean_probability_percent": round(100 * sum(raw_p) / len(raw_p), 3),
            "calibrated_mean_probability_percent": round(100 * sum(cal_p) / len(cal_p), 3),
            "raw_brier": round(raw_brier, 6), "calibrated_brier": round(cal_brier, 6),
            "brier_improvement": round(raw_brier - cal_brier, 6),
        }

    report = {
        "research_only": True, "does_not_change_live_predictions": True,
        "design": "Pairwise logistic comparisons -> Bradley-Terry-style latent utilities -> Plackett-Luce top-three probabilities for all 120 trifectas.",
        "train_period": [TRAIN_START.isoformat(), TRAIN_END.isoformat()],
        "calibration_period": [CAL_START.isoformat(), CAL_END.isoformat()],
        "test_period": [TEST_START.isoformat(), TEST_END.isoformat()],
        "feature_source": "programs and previews only; includes exhibition start timing from preview; outcome/payout fields are read only after pre-race feature construction",
        "features": list(CONTINUOUS) + ["missingness indicators", "actual course one-hot", "entry lane one-hot", "course-entry difference"],
        "model": "StandardScaler + LogisticRegression(C=0.25); one sample per unordered boat pair",
        "baseline_reproduction": "Exact main.py rank_scores tie handling and main/backup duplicate exclusion; six distinct tickets per race.",
        "stake_assumption": "600 yen per race; six tickets x 100 yen; hypothetical only",
        "diagnostics": {**dict(diagnostics), "skipped": dict(diagnostics["skipped"]),
                       "pairwise_training_rows": len(train_y), "paired_test_rows": len(output),
                       "test_days_with_deltas": len(dates)},
        "ml_six_ticket_results": ml_summary,
        "second_slot_challenger_six_ticket_results": position_summary,
        "baseline_six_ticket_results": base_summary,
        "adaptive_second_slot_six_ticket_results": adaptive_summary,
        "calibrated_adaptive_second_slot_six_ticket_results": adaptive_calibrated_summary,
        "calibrated_adaptive_threshold_grid": threshold_grid_summary,
        "calibrated_second_slot_six_ticket_results": calibrated_summary,
        "calibrated_second_slot_challenger_results": calibrated_position_summary,
        "raw_core_calibrated_longshot_slots_results": calibrated_extra_summary,
        "second_place_lane_calibration": {
            "training_period": [CAL_START.isoformat(), CAL_END.isoformat()],
            "training_races": len(calibration_races),
            "method": "Multinomial logistic calibration on six log second-place marginals, trained on 2025 H2 only.",
            "test_metrics": calibrated_lane_metrics,
        },
        "adaptive_slot_count_distribution": {str(k): sum(int(row["adaptive_k"]) == k for row in output) for k in (0, 1, 2)},
        "calibrated_adaptive_slot_count_distribution": {str(k): sum(int(row["adaptive_calibrated_k"]) == k for row in output) for k in (0, 1, 2)},
        "adaptive_rule": "k=0 if raw P2(4-6)/P2(1)<0.75; k=1 if ratio<1.50; otherwise k=2. Keep first 6-k raw-ML tickets and replace remaining slots with highest-probability unused tickets whose second-place lane is 4,5,6.",
        "calibrated_adaptive_rule": "Same fixed thresholds and slot replacement rule, but both slot-count ratio and ticket ranking use second-place-calibrated joint probabilities. Research challenger only.",
        "second_position_capture_comparison": position_capture,
        "second_place_lane_probability_calibration": second_lane_calibration,
        "venue_breakdown": venue_breakdown,
        "venue_axis_breakdown": venue_axis_breakdown,
        "race_segment_breakdown": race_segment_breakdown,
        "adaptive_segment_breakdown": adaptive_segment_breakdown,
        "selected_axis_breakdown": selected_axis_breakdown,
        "preview_st_coverage": {
            "paired_test_races": len(output),
            "total_boat_slots": len(output) * 6,
            "available_boat_values": sum(row["preview_st_available_boats"] for row in output),
            "available_value_percent": round(
                100 * sum(row["preview_st_available_boats"] for row in output) / (len(output) * 6), 3
            ),
            "races_with_all_six_values": sum(row["preview_st_available_boats"] == 6 for row in output),
            "races_with_no_values": sum(row["preview_st_available_boats"] == 0 for row in output),
            "average_available_boats_per_race": round(
                sum(row["preview_st_available_boats"] for row in output) / len(output), 3
            ),
        },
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
            "Historical preview files are final archived snapshots, not guaranteed exact deadline snapshots; exhibition start timing is not the actual race start timing.",
            "Pairwise comparisons are correlated within races; date-cluster bootstrap is used for ticket outcome deltas.",
            "This is a research benchmark, not a live betting recommendation or proof of profitability.",
            "Only complete six-finisher races with trifecta payouts and baseline-aligned features enter the paired evaluation.",
        ],
    }
    with (OUT / "trifecta_probability_shadow.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    (OUT / "trifecta_probability_shadow.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
