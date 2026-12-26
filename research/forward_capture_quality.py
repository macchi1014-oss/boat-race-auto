"""Research-only readiness audit for paired 24-candidate / 120-probability captures."""
from __future__ import annotations

import json
from collections import Counter


def _key(row):
    return tuple(str(row.get(k, "")).replace("\\ufeff", "").strip()
                 for k in ("date", "stadium_number", "race_number"))


def _json(value):
    try:
        return json.loads(value) if isinstance(value, str) else value
    except (TypeError, ValueError):
        return None


def audit_capture(prediction_rows, probability_rows, result_rows=(),
                  deadline_min=40.0, min_minutes_left=0.0):
    """Return eligible settled rows and explicit rejection counts.

    A row is eligible only when prediction and shadow are timestamp-aligned,
    contain full 24/120 candidate distributions, and have all six course and
    exhibition inputs from an official snapshot inside the configured window.
    Result data is joined only after capture eligibility is decided.
    """
    predictions = {_key(r): r for r in prediction_rows if all(_key(r))}
    shadows = {_key(r): r for r in probability_rows if all(_key(r))}
    results = {_key(r): r for r in result_rows if all(_key(r))}
    rejected = Counter()
    eligible = []
    for key, pred in predictions.items():
        shadow = shadows.get(key)
        if shadow is None:
            rejected["missing_probability_shadow"] += 1
            continue
        if pred.get("generated_at", "").strip() != shadow.get("generated_at", "").strip():
            rejected["timestamp_mismatch"] += 1
            continue
        ranking = _json(pred.get("candidate_ranking_json"))
        if not isinstance(ranking, list) or len(ranking) != 24:
            rejected["invalid_24_candidate_ranking"] += 1
            continue
        combos = [x.get("combination") for x in ranking if isinstance(x, dict)]
        ranks = [x.get("rank") for x in ranking if isinstance(x, dict)]
        if (len(combos) != 24 or len(set(combos)) != 24
                or sorted(ranks) != list(range(1, 25))):
            rejected["invalid_24_candidate_ranking"] += 1
            continue
        probabilities = _json(shadow.get("pl_candidate_probabilities_json"))
        if not isinstance(probabilities, dict) or len(probabilities) != 120:
            rejected["invalid_120_probability_distribution"] += 1
            continue
        try:
            values = [float(v) for v in probabilities.values()]
        except (TypeError, ValueError):
            rejected["invalid_120_probability_distribution"] += 1
            continue
        if any(v < 0 for v in values) or abs(sum(values) - 1.0) > 1e-6:
            rejected["invalid_120_probability_distribution"] += 1
            continue
        vectors = _json(shadow.get("feature_vectors_json"))
        if not isinstance(vectors, dict) or set(str(k) for k in vectors) != set("123456"):
            rejected["missing_six_lane_feature_vectors"] += 1
            continue
        complete = True
        for lane in "123456":
            vec = vectors.get(lane, vectors.get(int(lane)))
            if not isinstance(vec, list) or len(vec) != 26:
                complete = False
                break
            # Feature positions 8/9 are exhibition value/missingness;
            # 12:18 are the six one-hot course flags.
            if float(vec[9]) != 0.0 or sum(float(x) for x in vec[12:18]) != 1.0:
                complete = False
                break
        if not complete or str(shadow.get("course_known_count", "")) != "6":
            rejected["incomplete_course_or_exhibition_inputs"] += 1
            continue
        if not shadow.get("official_snapshot_captured_at", "").strip():
            rejected["missing_official_snapshot_timestamp"] += 1
            continue
        try:
            minutes_left = float(shadow.get("official_snapshot_minutes_left", ""))
        except (TypeError, ValueError):
            rejected["missing_official_snapshot_timestamp"] += 1
            continue
        if not min_minutes_left < minutes_left <= deadline_min:
            rejected["outside_near_deadline_window"] += 1
            continue
        item = {"key": key, "prediction": pred, "shadow": shadow,
                "result": results.get(key)}
        if item["result"] is None:
            rejected["eligible_but_unsettled"] += 1
        else:
            eligible.append(item)
    return {
        "prediction_keys": len(predictions),
        "probability_shadow_keys": len(shadows),
        "settled_result_keys": len(results),
        "eligible_settled_rows": eligible,
        "eligible_settled_count": len(eligible),
        "rejected": dict(sorted(rejected.items())),
        "research_only": True,
        "production_predictions_changed": False,
    }
