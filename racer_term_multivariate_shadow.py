#!/usr/bin/env python3
"""Chronological, leakage-safe multivariate shadow test of term-development features.

Fits pairwise ranking models on prior dates only. No live prediction logic changes.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

from racer_term_features import latest_available_development, development_features

TERM_FILE = Path("data/racer_term_development/official_racer_term_changes.csv")
RACE_FILE = Path("data/second_gen_prior_racer_features.csv")
OUT_JSON = Path("data/racer_term_multivariate_shadow.json")
OUT_CSV = Path("data/racer_term_multivariate_shadow_holdout.csv")

BASE_FEATURES = (
    "prior_overall_win_rate_shrunk", "prior_course_win_rate_shrunk",
    "prior_overall_starts", "prior_course_starts", "prior_technique_wins",
    "prior_most_common_technique_share", "prior_result_st_mean_inv",
    "prior_result_st_stddev_inv",
)
TERM_FEATURES = (
    "term_ability_change", "term_top2_rate_change", "term_st_improvement",
    "course_top2_change", "course_st_improvement",
)
LAMBDAS = (0.1, 1.0, 10.0)


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def number(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def median(values):
    values = sorted(values)
    if not values:
        return 0.0
    mid = len(values) // 2
    return values[mid] if len(values) % 2 else (values[mid - 1] + values[mid]) / 2


def sigmoid(value):
    value = max(-30.0, min(30.0, value))
    return 1.0 / (1.0 + math.exp(-value))


def build_races():
    terms = defaultdict(list)
    for row in read_csv(TERM_FILE):
        terms[str(row.get("racer_number", "")).strip()].append(row)
    grouped = defaultdict(list)
    for row in read_csv(RACE_FILE):
        key = (row.get("date", ""), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        if all(key):
            grouped[key].append(row)

    races = []
    term_covered = 0
    for key, rows in sorted(grouped.items()):
        if len(rows) != 6:
            continue
        boats = []
        valid = True
        for row in rows:
            racer = str(row.get("racer_number", "")).strip()
            finish = number(row.get("actual_finish"))
            if not racer or finish is None:
                valid = False
                break
            base = {}
            for name in BASE_FEATURES:
                source = name.removesuffix("_inv")
                value = number(row.get(source))
                if name.endswith("_inv") and value is not None:
                    value = -value
                base[name] = value

            selected = latest_available_development(terms.get(racer, []), racer, key[0])
            dev = development_features(selected)
            if selected:
                term_covered += 1
            course = str(row.get("feature_course", "")).strip()
            if course in {"1", "2", "3", "4", "5", "6"}:
                course_top2 = dev.get(f"course{course}_top2_change")
                course_st = dev.get(f"course{course}_st_improvement")
            else:
                course_top2 = course_st = None
            term = {
                "term_ability_change": dev.get("term_ability_change"),
                "term_top2_rate_change": dev.get("term_top2_rate_change"),
                "term_st_improvement": dev.get("term_st_improvement"),
                "course_top2_change": course_top2,
                "course_st_improvement": course_st,
            }
            try:
                lane = int(float(row.get("feature_course", "")))
            except (TypeError, ValueError):
                lane = 99
            boats.append({"racer": racer, "lane": lane, "finish": finish,
                          "base": base, "term": term})
        if valid and sorted(b["finish"] for b in boats) == [1, 2, 3, 4, 5, 6]:
            races.append({"date": key[0], "stadium": key[1], "race": key[2],
                          "boats": boats})
    return races, term_covered, len(grouped)


def split_dates(races):
    dates = sorted({r["date"] for r in races})
    if len(dates) < 10:
        raise SystemExit(f"Too few dates for chronological split: {len(dates)}")
    train_end = max(1, int(len(dates) * 0.70))
    valid_end = max(train_end + 1, int(len(dates) * 0.85))
    valid_end = min(valid_end, len(dates) - 1)
    return dates[:train_end], dates[train_end:valid_end], dates[valid_end:]


def fit_scaler(races, features):
    values = {f: [] for f in features}
    for race in races:
        for boat in race["boats"]:
            for f in features:
                value = boat["base"].get(f) if f in BASE_FEATURES else boat["term"].get(f)
                if value is not None:
                    values[f].append(value)
    scaler = {}
    for f in features:
        med = median(values[f])
        filled = [med if x is None else x for x in values[f]]
        mean = sum(filled) / len(filled) if filled else 0.0
        variance = sum((x - mean) ** 2 for x in filled) / len(filled) if filled else 0.0
        sd = math.sqrt(variance) or 1.0
        scaler[f] = (med, mean, sd, len(values[f]))
    return scaler


def vector(boat, features, scaler):
    out = []
    for f in features:
        raw = boat["base"].get(f) if f in BASE_FEATURES else boat["term"].get(f)
        med, mean, sd, _ = scaler[f]
        out.append(((med if raw is None else raw) - mean) / sd)
    return out


def pair_examples(races, features, scaler):
    # Winner-vs-five pairwise examples target first-place ordering directly.
    examples = []
    for race in races:
        boats = race["boats"]
        xs = [vector(b, features, scaler) for b in boats]
        winner = next(i for i, boat in enumerate(boats) if boat["finish"] == 1)
        for j in range(6):
            if j == winner:
                continue
            examples.append(([a - b for a, b in zip(xs[winner], xs[j])], 1))
    return examples


def train(examples, dimensions, penalty, steps=160, learning_rate=0.06):
    weights = [0.0] * dimensions
    if not examples:
        raise SystemExit("No pairwise training examples.")
    for _ in range(steps):
        grad = [penalty * w for w in weights]
        for diff, _label in examples:
            probability = sigmoid(sum(w * x for w, x in zip(weights, diff)))
            scale = (probability - 1.0) / len(examples)
            for k, value in enumerate(diff):
                grad[k] += scale * value
        weights = [w - learning_rate * g for w, g in zip(weights, grad)]
    return weights


def pair_metrics(races, features, scaler, weights):
    losses, correct, total = [], 0, 0
    top1 = top3 = 0
    for race in races:
        scored = []
        for boat in race["boats"]:
            x = vector(boat, features, scaler)
            scored.append((sum(w * v for w, v in zip(weights, x)), boat["lane"], boat["finish"]))
        scored.sort(key=lambda item: (-item[0], item[1]))
        winner_pos = next(i for i, (_, _lane, finish) in enumerate(scored) if finish == 1)
        top1 += winner_pos == 0
        top3 += winner_pos < 3
        for i in range(6):
            for j in range(i + 1, 6):
                # Correctly ranked earlier finisher should have higher score.
                a_score, _a_lane, a_finish = scored[i]
                b_score, _b_lane, b_finish = scored[j]
                if a_finish < b_finish:
                    z = a_score - b_score
                else:
                    z = b_score - a_score
                p = sigmoid(z)
                losses.append(-math.log(max(1e-12, p)))
                correct += z > 0
                total += 1
    n = len(races)
    return {
        "races": n,
        "winner_top1_percent": round(100 * top1 / n, 2) if n else None,
        "winner_top3_percent": round(100 * top3 / n, 2) if n else None,
        "pairwise_accuracy_percent": round(100 * correct / total, 2) if total else None,
        "pairwise_logloss": round(sum(losses) / len(losses), 5) if losses else None,
    }


def evaluate_model(train_races, valid_races, test_races, features):
    scaler = fit_scaler(train_races, features)
    train_data = pair_examples(train_races, features, scaler)
    valid_data = pair_examples(valid_races, features, scaler)
    choices = []
    for penalty in LAMBDAS:
        weights = train(train_data, len(features), penalty)
        val = pair_metrics(valid_races, features, scaler, weights)
        choices.append((val["pairwise_logloss"], penalty))
    chosen = min(choices)[1]
    weights = train(train_data, len(features), chosen)
    return {
        "features": list(features),
        "lambda": chosen,
        "validation": pair_metrics(valid_races, features, scaler, weights),
        "holdout": pair_metrics(test_races, features, scaler, weights),
        "weights": {f: round(w, 6) for f, w in zip(features, weights)},
        "scaler_nonmissing_train_boats": {f: scaler[f][3] for f in features},
    }


def main():
    races, term_covered, grouped_count = build_races()
    train_dates, valid_dates, test_dates = split_dates(races)
    train_set = set(train_dates)
    valid_set = set(valid_dates)
    test_set = set(test_dates)
    train_races = [r for r in races if r["date"] in train_set]
    valid_races = [r for r in races if r["date"] in valid_set]
    test_races = [r for r in races if r["date"] in test_set]

    models = {
        "baseline_only": evaluate_model(train_races, valid_races, test_races, BASE_FEATURES),
        "term_only": evaluate_model(train_races, valid_races, test_races, TERM_FEATURES),
        **{
            "baseline_plus_" + feature: evaluate_model(
                train_races, valid_races, test_races, BASE_FEATURES + (feature,)
            )
            for feature in TERM_FEATURES
        },
        "baseline_plus_term": evaluate_model(train_races, valid_races, test_races, BASE_FEATURES + TERM_FEATURES),
    }
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "target": "boat finish-order pairwise ranking; not trifecta ROI",
        "split": {
            "train_dates": [train_dates[0], train_dates[-1]],
            "train_date_count": len(train_dates),
            "validation_dates": [valid_dates[0], valid_dates[-1]],
            "validation_date_count": len(valid_dates),
            "holdout_dates": [test_dates[0], test_dates[-1]],
            "holdout_date_count": len(test_dates),
            "strict_chronological": True,
        },
        "data": {
            "source_race_groups": grouped_count,
            "complete_six_boat_races": len(races),
            "term_development_rows": len(read_csv(TERM_FILE)),
            "term_selected_boat_rows": term_covered,
        },
        "models": models,
        "limitations": [
            "Term features are selected only when their official half-term effective date is on or before the race date.",
            "Feature scaling, missing-value medians, and model weights are fitted on training dates only.",
            "Regularization is selected on validation dates only; the final holdout is not used for tuning.",
            "Outcome is finish-order ranking, not exact trifecta prediction or profitability.",
            "This is a small, recent date window and requires prospective validation.",
        ],
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = []
    for model, result in models.items():
        rows.append({
            "model": model, "lambda": result["lambda"],
            "validation": json.dumps(result["validation"], ensure_ascii=False),
            "holdout": json.dumps(result["holdout"], ensure_ascii=False),
            "weights": json.dumps(result["weights"], ensure_ascii=False),
        })
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=["model", "lambda", "validation", "holdout", "weights"])
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
