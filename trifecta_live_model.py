"""Frozen pairwise/Plackett-Luce model inference for parallel live shadow use."""
import itertools
import json
import math
import hashlib
from pathlib import Path

LANES = tuple("123456")
CONTINUOUS = ("national_win", "local_win", "motor_top2", "avg_st", "exhibition", "age")
DEFAULTS = {"national_win": 5.5, "local_win": 5.5, "motor_top2": 35.0,
            "avg_st": 0.17, "exhibition": 6.8, "age": 40.0}
PERMUTATIONS = tuple(itertools.permutations(LANES, 3))
FEATURE_SCHEMA_VERSION = "pl_live_features_v1"


def _canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def feature_payload_fingerprint(vectors):
    payload = {lane: [float(x) for x in vectors[lane]] for lane in LANES}
    return hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()


def model_parameter_fingerprint(model):
    return hashlib.sha256(_canonical_json(model).encode("utf-8")).hexdigest()


def _num(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def load_model(path="data/trifecta_probability_model.json"):
    with Path(path).open(encoding="utf-8") as stream:
        model = json.load(stream)
    if model.get("feature_count") != 26:
        raise ValueError("Unexpected frozen model feature count")
    for key in ("scaler_mean", "scaler_scale", "coefficient"):
        if len(model.get(key, [])) != 26:
            raise ValueError(f"Invalid model parameter length: {key}")
    if any(not math.isfinite(float(x)) for x in model["scaler_scale"]):
        raise ValueError("Non-finite scaler scale")
    if any(float(x) == 0 for x in model["scaler_scale"]):
        raise ValueError("Zero scaler scale")
    return model


def build_live_vectors(race):
    racers = race.get("racers") or {}
    preview_racers = (race.get("preview") or {}).get("racers") or {}
    if set(str(k) for k in racers) != set(LANES):
        return None
    vectors = {}
    for lane in LANES:
        base = racers.get(lane) or racers.get(int(lane)) or {}
        preview = preview_racers.get(lane) or preview_racers.get(int(lane)) or {}
        raw = {
            "national_win": _num(base.get("national_win_rate")),
            "local_win": _num(base.get("local_win_rate")),
            "motor_top2": _num(base.get("motor_top_2_percent")),
            "avg_st": _num(base.get("average_start_timing")),
            "exhibition": _num(preview.get("exhibition_time")),
            "age": _num(base.get("age")),
        }
        if raw["exhibition"] == 0:
            raw["exhibition"] = None
        if raw["avg_st"] is not None and not 0 < raw["avg_st"] <= 1:
            raw["avg_st"] = None
        course = _num(preview.get("course_number"))
        course = int(course) if course is not None and 1 <= course <= 6 else None
        vector = []
        for field in CONTINUOUS:
            value = raw[field]
            vector.extend((DEFAULTS[field] if value is None else value,
                           float(value is None)))
        vector.extend(float(course == n) for n in range(1, 7))
        vector.extend(float(int(lane) == n) for n in range(1, 7))
        vector.append(float(course - int(lane)) if course is not None else 0.0)
        vector.append(float(course is None))
        if len(vector) != 26:
            raise AssertionError("Feature vector length mismatch")
        vectors[lane] = vector
    return vectors


def predict_probability_from_vectors(vectors, model):
    """Replay inference from the exact stored six-lane feature vectors."""
    if vectors is None:
        return None
    vectors = {str(lane): values for lane, values in vectors.items()}
    if set(vectors) != set(LANES):
        return None
    vectors = {lane: [float(x) for x in vectors[lane]] for lane in LANES}
    if any(len(vectors[lane]) != 26 or any(not math.isfinite(x) for x in vectors[lane]) for lane in LANES):
        raise ValueError("Invalid PL feature vector payload")
    mean, scale = model["scaler_mean"], model["scaler_scale"]
    coef, intercept = model["coefficient"], float(model["intercept"])
    pair_logits = {}
    for index, a in enumerate(LANES):
        for b in LANES[index + 1:]:
            diff = [x - y for x, y in zip(vectors[a], vectors[b])]
            logit = intercept + sum(
                float(w) * ((float(x) - float(mu)) / float(sd))
                for x, mu, sd, w in zip(diff, mean, scale, coef)
            )
            pair_logits[(a, b)] = logit
    utilities = {}
    for a in LANES:
        comparisons = [
            pair_logits[(a, b)] if (a, b) in pair_logits else -pair_logits[(b, a)]
            for b in LANES if b != a
        ]
        utilities[a] = sum(comparisons) / len(comparisons)
    weights = {lane: math.exp(max(-30.0, min(30.0, utilities[lane]))) for lane in LANES}
    probabilities = {}
    for a, b, c in PERMUTATIONS:
        total = sum(weights.values())
        p1 = weights[a] / total
        remaining = total - weights[a]
        p2 = weights[b] / remaining
        p3 = weights[c] / (remaining - weights[b])
        probabilities[f"{a}-{b}-{c}"] = p1 * p2 * p3
    axis = max(LANES, key=lambda lane: (utilities[lane], -int(lane)))
    ranked = sorted(probabilities, key=lambda combo: (-probabilities[combo], combo))
    main = [combo for combo in ranked if combo[0] == axis][:3]
    backup = [combo for combo in ranked if combo[0] != axis][:3]
    if len(main) != 3 or len(backup) != 3 or len(set(main + backup)) != 6:
        return None
    course_by_lane = {}
    for lane in LANES:
        course_flags = vectors[lane][12:18]
        course_by_lane[lane] = str(course_flags.index(1.0) + 1) if sum(course_flags) == 1.0 else ""
    course_known_mask = "".join("1" if course_by_lane[lane] else "0" for lane in LANES)

    return {
        "model_version": model.get("model_version", "unknown"),
        "main_candidates": ";".join(main),
        "backup_candidates": ";".join(backup),
        "top1_lane": axis,
        "top1_probability": round(weights[axis] / sum(weights.values()), 8),
        "six_ticket_probability": round(sum(probabilities[x] for x in main + backup), 8),
        "probability_mass": round(sum(probabilities.values()), 12),
        # Persist all 120 exact trifecta probabilities for research-only candidate audits.
        "pl_candidate_probabilities_json": _canonical_json({
            combo: round(probabilities[combo], 12)
            for combo in ranked
        }),
        "course_known_count": sum(bool(course_by_lane[lane]) for lane in LANES),
        "course_known_mask": course_known_mask,
        "course_by_lane": ";".join(f"{lane}:{course_by_lane[lane] or 'unknown'}" for lane in LANES),
        "pl_inference_model_version": model.get("model_version", "unknown"),
        "pl_inference_main_candidates": ";".join(main),
        "pl_inference_backup_candidates": ";".join(backup),
        "pl_inference_top1_lane": axis,
        "pl_inference_top1_probability": round(weights[axis] / sum(weights.values()), 8),
        "pl_inference_six_ticket_probability": round(sum(probabilities[x] for x in main + backup), 8),
        "pl_inference_probability_mass": round(sum(probabilities.values()), 12),
    }


def predict_probability_race(race, model=None, model_path="data/trifecta_probability_model.json"):
    """Return six shadow tickets plus a lossless, replayable feature audit payload."""
    model = model or load_model(model_path)
    vectors = build_live_vectors(race)
    if vectors is None:
        return None
    result = predict_probability_from_vectors(vectors, model)
    result.update({
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "feature_vectors_json": _canonical_json(vectors),
        "feature_payload_sha256": feature_payload_fingerprint(vectors),
        "model_parameters_sha256": model_parameter_fingerprint(model),
    })
    return result
