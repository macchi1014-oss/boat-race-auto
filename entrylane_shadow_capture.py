#!/usr/bin/env python3
"""Frozen entry-lane high-payout shadow capture and delayed settlement.

Research-only. A forecast is written only from a live API response while the
race is 8-35 minutes before its published closing time. Results are recorded
in a separate append-only file only after the closing time.
"""
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

JST = ZoneInfo("Asia/Tokyo")
API_URL = "https://boatraceopenapi.github.io/api/v1/today.json"
MODEL_PATH = Path("research_models/hp_entrylane_ridge_v1_frozen_20261222.json")
PREDICTIONS = Path("data/hp_entrylane_shadow_predictions.jsonl")
SETTLEMENTS = Path("data/hp_entrylane_shadow_settlements.jsonl")
MINUTES_MIN = 8.0
MINUTES_MAX = 35.0
FEATURES = [
    "field_mean_national_win_rate", "field_range_national_win_rate", "entry_1_national_win_rate",
    "field_mean_local_win_rate", "field_range_local_win_rate", "entry_1_local_win_rate",
    "field_mean_motor_top_2_percent", "field_range_motor_top_2_percent", "entry_1_motor_top_2_percent",
    "field_mean_average_start_timing", "field_range_average_start_timing", "entry_1_average_start_timing",
]


def parse_dt(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JST)
        return dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def num(value):
    try:
        if value is None or value == "":
            return None
        v = float(value)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def read_jsonl(path):
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise RuntimeError(
                    f"Malformed JSONL in {path} at line {line_number}; refusing to continue."
                ) from exc
            if not isinstance(item, dict):
                raise RuntimeError(
                    f"Non-object JSONL record in {path} at line {line_number}; refusing to continue."
                )
            rows.append(item)
    return rows


def append_jsonl(path, rows):
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")



def record_key(record):
    required = ("date", "stadium_number", "race_number")
    if any(not str(record.get(field) or "").strip() for field in required):
        raise RuntimeError("Shadow record is missing a race identity field.")
    return tuple(str(record[field]) for field in required)


def validate_history(predictions, settlements):
    prediction_keys = set()
    for record in predictions:
        if record.get("record_type") != "frozen_forecast":
            raise RuntimeError("Unexpected record type in forecast history.")
        if record.get("model_id") != "hp_entrylane_ridge_v1_frozen_20261222":
            raise RuntimeError("Unexpected model ID in forecast history.")
        key = record_key(record)
        if key in prediction_keys:
            raise RuntimeError(f"Duplicate forecast history record: {key}")
        prediction_keys.add(key)
        deadline = parse_dt(record.get("closed_at"))
        captured = parse_dt(record.get("captured_at"))
        if deadline is None or captured is None or captured >= deadline:
            raise RuntimeError(f"Invalid forecast timestamp ordering: {key}")
        if record.get("prediction_created_before_deadline") is not True:
            raise RuntimeError(f"Forecast lacks pre-deadline confirmation: {key}")
        if record.get("result_fields_excluded_from_forecast") is not True:
            raise RuntimeError(f"Forecast result-isolation flag is invalid: {key}")
        features = record.get("features")
        if not isinstance(features, dict) or set(features) != set(FEATURES):
            raise RuntimeError(f"Forecast feature schema is invalid: {key}")
        if any(
            value is not None and num(value) is None
            for value in (features.get(name) for name in FEATURES)
        ):
            raise RuntimeError(f"Forecast contains non-finite feature values: {key}")
        score_value = num(record.get("score"))
        if score_value is None or not 0.0 <= score_value <= 1.0:
            raise RuntimeError(f"Forecast score is outside the valid range: {key}")
        if record.get("score_is_calibrated_probability") is not False:
            raise RuntimeError(f"Forecast calibration label is invalid: {key}")

    settled_keys = set()
    for record in settlements:
        if record.get("record_type") != "settlement":
            raise RuntimeError("Unexpected record type in settlement history.")
        if record.get("model_id") != "hp_entrylane_ridge_v1_frozen_20261222":
            raise RuntimeError("Unexpected model ID in settlement history.")
        key = record_key(record)
        if key not in prediction_keys:
            raise RuntimeError(f"Settlement has no matching prior forecast: {key}")
        if key in settled_keys:
            raise RuntimeError(f"Duplicate settlement history record: {key}")
        settled_keys.add(key)
        deadline = parse_dt(record.get("closed_at"))
        settled = parse_dt(record.get("settled_at"))
        if deadline is None or settled is None or settled < deadline:
            raise RuntimeError(f"Invalid settlement timestamp ordering: {key}")
        if record.get("result_observed_after_deadline") is not True:
            raise RuntimeError(f"Settlement lacks post-deadline confirmation: {key}")
    return prediction_keys, settled_keys


def extract_features(racers):
    values_by_field = {
        "national_win_rate": [], "local_win_rate": [],
        "motor_top_2_percent": [], "average_start_timing": [],
    }
    entry1 = {}
    for boat in racers.values():
        if not isinstance(boat, dict):
            continue
        entry = num(boat.get("entry_number"))
        if entry == 1:
            entry1 = boat
        for field in values_by_field:
            value = num(boat.get(field))
            if value is not None:
                values_by_field[field].append(value)

    features = {}
    for field, values in values_by_field.items():
        features[f"field_mean_{field}"] = sum(values) / len(values) if values else None
        features[f"field_range_{field}"] = max(values) - min(values) if values else None
        features[f"entry_1_{field}"] = num(entry1.get(field))
    return features


def validate_model(model):
    if model.get("model_id") != "hp_entrylane_ridge_v1_frozen_20261222":
        raise RuntimeError("Unexpected model ID; refusing to score.")
    if model.get("research_only") is not True or model.get("live_logic_changed") is not False:
        raise RuntimeError("Model safety flags are invalid.")
    if model.get("features") != FEATURES:
        raise RuntimeError("Frozen feature schema mismatch.")
    expected = len(FEATURES)
    for field in ("medians", "means", "sds"):
        values = model.get(field)
        if not isinstance(values, list) or len(values) != expected:
            raise RuntimeError(f"Invalid frozen model vector: {field}")
        if any(num(v) is None for v in values):
            raise RuntimeError(f"Non-finite frozen model vector: {field}")
    coefficients = model.get("coefficients")
    if not isinstance(coefficients, list) or len(coefficients) != expected + 1:
        raise RuntimeError("Invalid frozen model coefficient count")
    if any(num(v) is None for v in coefficients):
        raise RuntimeError("Non-finite frozen model coefficients")
    if any(float(v) == 0 for v in model["sds"]):
        raise RuntimeError("Zero standard deviation in frozen model")

def score(features, model):
    x = []
    for i, name in enumerate(model["features"]):
        value = features.get(name)
        if value is None:
            value = model["medians"][i]
        x.append((value - model["means"][i]) / model["sds"][i])
    z = model["coefficients"][0] + sum(c * v for c, v in zip(model["coefficients"][1:], x))
    # Numerically stable sigmoid.
    if z >= 0:
        p = 1.0 / (1.0 + math.exp(-z))
    else:
        ez = math.exp(z)
        p = ez / (1.0 + ez)
    return p


def winning_result(race):
    result = race.get("result")
    if not isinstance(result, dict):
        return None
    racers = result.get("racers")
    if not isinstance(racers, dict):
        return None
    places = []
    for lane, boat in racers.items():
        if not isinstance(boat, dict):
            continue
        place = num(boat.get("place_number"))
        if place in (1, 2, 3):
            places.append((int(place), str(lane)))
    if len(places) != 3:
        return None
    places.sort()
    # Reject duplicate/missing ranks and malformed lane identifiers rather
    # than silently recording a potentially incorrect trifecta.
    if [place for place, _ in places] != [1, 2, 3]:
        return None
    lanes = [lane for _, lane in places]
    if len(set(lanes)) != 3 or any(lane not in {"1", "2", "3", "4", "5", "6"} for lane in lanes):
        return None
    combination = "-".join(lanes)
    payout_data = result.get("payouts")
    if not isinstance(payout_data, dict):
        return None
    payouts = payout_data.get("trifecta")
    if not isinstance(payouts, list):
        return None
    payout = None
    for item in payouts:
        if not isinstance(item, dict) or str(item.get("combination", "")) != combination:
            continue
        amount = num(item.get("amount"))
        if amount is None or amount <= 0 or not amount.is_integer():
            return None
        payout = int(amount)
        break
    if payout is None:
        return None
    return combination, payout

def main():
    response = requests.get(API_URL, timeout=25)
    response.raise_for_status()
    data = response.json()
    source_sha = hashlib.sha256(response.content).hexdigest()
    # Timestamp after the live response is received: never let network latency
    # make a post-deadline capture look like a pre-deadline forecast.
    now = datetime.now(JST)
    model = json.loads(MODEL_PATH.read_text(encoding="utf-8"))
    validate_model(model)

    existing_predictions = read_jsonl(PREDICTIONS)
    existing_settlements = read_jsonl(SETTLEMENTS)
    prediction_keys, settled_keys = validate_history(existing_predictions, existing_settlements)

    programs = data.get("programs") or {}
    stadiums = programs.get("stadiums") or {}
    forecasts = []
    settlements = []
    scanned = 0
    in_window = 0
    after_deadline = 0
    result_ready = 0
    for stadium_no, stadium in stadiums.items():
        for race_no, race in (stadium.get("races") or {}).items():
            scanned += 1
            date = str(race.get("date") or now.strftime("%Y-%m-%d"))
            key = (date, str(stadium_no), str(race_no))
            deadline = parse_dt(race.get("closed_at"))
            if deadline is None:
                continue
            minutes_left = (deadline - now).total_seconds() / 60.0
            if key not in prediction_keys and MINUTES_MIN <= minutes_left <= MINUTES_MAX:
                racers = race.get("racers") or {}
                if len(racers) == 6:
                    features = extract_features(racers)
                    probability = score(features, model)
                    forecasts.append({
                        "record_type": "frozen_forecast",
                        "model_id": model["model_id"],
                        "date": date,
                        "stadium_number": str(stadium_no),
                        "race_number": str(race_no),
                        "closed_at": deadline.isoformat(timespec="seconds"),
                        "captured_at": now.isoformat(timespec="seconds"),
                        "minutes_before_deadline": round(minutes_left, 3),
                        "capture_window_minutes": [MINUTES_MIN, MINUTES_MAX],
                        "strict_12_20_minute_window": False,
                        "score": round(probability, 8),
                        "score_is_calibrated_probability": False,
                        "features": features,
                        "source_sha256": source_sha,
                        "prediction_created_before_deadline": now < deadline,
                        "result_fields_excluded_from_forecast": True,
                    })
                    prediction_keys.add(key)
                    in_window += 1
            elif minutes_left <= 0:
                after_deadline += 1

            if key in prediction_keys and key not in settled_keys and minutes_left <= 0:
                actual = winning_result(race)
                if actual is not None:
                    combination, payout = actual
                    settlements.append({
                        "record_type": "settlement",
                        "model_id": model["model_id"],
                        "date": date,
                        "stadium_number": str(stadium_no),
                        "race_number": str(race_no),
                        "closed_at": deadline.isoformat(timespec="seconds"),
                        "settled_at": now.isoformat(timespec="seconds"),
                        "winning_combination": combination,
                        "trifecta_payout_yen": payout,
                        "result_observed_after_deadline": True,
                    })
                    settled_keys.add(key)
                    result_ready += 1

    append_jsonl(PREDICTIONS, forecasts)
    append_jsonl(SETTLEMENTS, settlements)
    print(json.dumps({
        "research_only": True,
        "live_logic_changed": False,
        "model_id": model["model_id"],
        "api_source_sha256": source_sha,
        "scanned_races": scanned,
        "new_frozen_forecasts": len(forecasts),
        "new_settlements": len(settlements),
        "settlement_records_ready": result_ready,
        "forecast_window_minutes": [MINUTES_MIN, MINUTES_MAX],
        "window_basis": "Observed successful near-deadline workflow cadence: max gap 15.88 min; 27-minute capture window provides one-or-more opportunities under observed cadence, subject to source availability.",
        "forecast_scores_are_calibrated_probabilities": False,
        "prediction_records_append_only": True,
        "settlement_records_append_only": True,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
