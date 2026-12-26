"""Research-only readiness audit for paired 24-candidate / 120-probability captures."""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo

from research.legacy_backup_score_audit import validate_legacy_backup_score_audit


def _key(row):
    return tuple(str(row.get(k, "")).replace("\ufeff", "").strip()
                 for k in ("date", "stadium_number", "race_number"))


def _unique_index(rows, label, rejected):
    indexed = {}
    duplicates = set()
    for row in rows:
        key = _key(row)
        if not all(key):
            rejected[f"invalid_{label}_key"] += 1
            continue
        if key in indexed or key in duplicates:
            indexed.pop(key, None)
            duplicates.add(key)
            rejected[f"duplicate_{label}_key"] += 1
            continue
        indexed[key] = row
    return indexed


def _json(value):
    try:
        return json.loads(value) if isinstance(value, str) else value
    except (TypeError, ValueError):
        return None


def _valid_combo(value):
    return (
        isinstance(value, str) and len(value) == 5
        and value[1] == "-" and value[3] == "-"
        and value[0] in "123456" and value[2] in "123456"
        and value[4] in "123456"
        and len({value[0], value[2], value[4]}) == 3
    )


def _timestamp(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=ZoneInfo('Asia/Tokyo'))
        return parsed
    except (TypeError, ValueError):
        return None


def audit_capture(prediction_rows, probability_rows, result_rows=(),
                  deadline_min=20.0, min_minutes_left=12.0):
    """Return eligible settled rows and explicit rejection counts.

    Requires aligned prediction/shadow timestamps, valid 24/120 candidate
    spaces, six complete course/exhibition inputs, and a timestamped official
    snapshot in the fixed 12-to-20-minute pre-deadline window.
    """
    rejected = Counter()
    predictions = _unique_index(prediction_rows, "prediction", rejected)
    shadows = _unique_index(probability_rows, "shadow", rejected)
    results = _unique_index(result_rows, "result", rejected)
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
        if (len(combos) != 24 or not all(_valid_combo(x) for x in combos)
                or len(set(combos)) != 24
                or sorted(ranks) != list(range(1, 25))):
            rejected["invalid_24_candidate_ranking"] += 1
            continue
        if not validate_legacy_backup_score_audit(pred):
            rejected["invalid_prediction_time_legacy_backup_scores"] += 1
            continue

        probabilities = _json(shadow.get("pl_candidate_probabilities_json"))
        if not isinstance(probabilities, dict) or len(probabilities) != 120:
            rejected["invalid_120_probability_distribution"] += 1
            continue
        try:
            values = [float(v) for v in probabilities.values()]
            valid_probabilities = (
                all(v >= 0 for v in values)
                and abs(sum(values) - 1.0) <= 1e-6
                and all(_valid_combo(x) for x in probabilities)
            )
        except (TypeError, ValueError):
            valid_probabilities = False
        if not valid_probabilities:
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
            try:
                if (float(vec[9]) != 0.0
                        or sum(float(x) for x in vec[12:18]) != 1.0
                        or not all(float(x) in (0.0, 1.0) for x in vec[12:18])):
                    complete = False
                    break
            except (TypeError, ValueError):
                complete = False
                break
        if not complete or str(shadow.get("course_known_count", "")) != "6":
            rejected["incomplete_course_or_exhibition_inputs"] += 1
            continue

        captured = _timestamp(shadow.get("official_snapshot_captured_at", ""))
        generated = _timestamp(shadow.get("generated_at", ""))
        deadline = _timestamp(pred.get("closed_at", ""))
        if captured is None or generated is None or deadline is None:
            rejected["invalid_official_snapshot_timing"] += 1
            continue
        if not captured <= generated < deadline:
            rejected["invalid_prediction_snapshot_order"] += 1
            continue
        try:
            minutes_left = float(shadow.get("official_snapshot_minutes_left", ""))
        except (TypeError, ValueError):
            rejected["invalid_official_snapshot_timing"] += 1
            continue
        actual_minutes_left = (deadline - captured).total_seconds() / 60.0
        if (abs(actual_minutes_left - minutes_left) > 1.0
                or not min_minutes_left < minutes_left <= deadline_min):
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
