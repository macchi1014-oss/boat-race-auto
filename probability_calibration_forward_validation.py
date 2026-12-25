#!/usr/bin/env python3
"""Research-only chronological calibration audit for the probability shadow model.

Fits separate calibrators for the zero-course and full-course cohorts on earlier
whole calendar dates, then evaluates each on later untouched dates. Partial-course
rows are excluded because their probability outputs are not valid for evaluation.
Never changes live predictions, ticket selection, or main.py.
"""
import csv
import json
import math
from datetime import datetime
from pathlib import Path

from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
import numpy as np

PRED = Path("data/predictions_probability_shadow.csv")
RESULT = Path("data/results_probability_shadow.csv")
OUT = Path("data/probability_calibration_forward_validation.json")
VALID_COURSE_COUNTS = (0, 6)


def key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def metrics(y, p):
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    y = np.asarray(y, dtype=int)
    return {
        "n": int(len(y)),
        "hits": int(y.sum()),
        "hit_rate_percent": round(100 * float(y.mean()), 3) if len(y) else None,
        "mean_predicted_percent": round(100 * float(p.mean()), 3) if len(p) else None,
        "brier": round(float(np.mean((p - y) ** 2)), 6) if len(y) else None,
        "log_loss": round(float(-np.mean(y * np.log(p) + (1-y) * np.log(1-p))), 6) if len(y) else None,
    }


def deciles(y, p):
    order = np.argsort(p, kind="stable")
    chunks = np.array_split(order, 10)
    out = []
    for chunk in chunks:
        if len(chunk) == 0:
            continue
        out.append({
            "n": int(len(chunk)),
            "predicted_percent": round(100 * float(np.mean(p[chunk])), 2),
            "actual_percent": round(100 * float(np.mean(y[chunk])), 2),
            "min_predicted_percent": round(100 * float(np.min(p[chunk])), 2),
            "max_predicted_percent": round(100 * float(np.max(p[chunk])), 2),
        })
    return out


def evaluate_cohort(rows):
    dates = sorted({r["date"] for r in rows})
    if len(dates) < 10 or len(rows) < 100:
        return {
            "status": "insufficient_sample",
            "rows": len(rows),
            "unique_dates": len(dates),
        }

    # Split whole dates; no race from a test date can enter calibration fitting.
    split = max(1, min(len(dates)-1, int(len(dates) * 0.60)))
    train_dates, test_dates = dates[:split], dates[split:]
    train_date_set, test_date_set = set(train_dates), set(test_dates)
    train = [r for r in rows if r["date"] in train_date_set]
    test = [r for r in rows if r["date"] in test_date_set]
    if len({r["hit"] for r in train}) < 2:
        return {
            "status": "insufficient_training_classes",
            "rows": len(rows),
            "unique_dates": len(dates),
            "train_rows": len(train),
            "test_rows": len(test),
        }

    x_train = np.asarray([r["p"] for r in train]).reshape(-1, 1)
    y_train = np.asarray([r["hit"] for r in train])
    x_test = np.asarray([r["p"] for r in test]).reshape(-1, 1)
    y_test = np.asarray([r["hit"] for r in test])
    raw = x_test.ravel()

    # Sigmoid is lower variance; isotonic can model non-linear overconfidence.
    sigmoid = LogisticRegression(C=1.0, solver="lbfgs", random_state=0)
    sigmoid.fit(x_train, y_train)
    sigmoid_p = sigmoid.predict_proba(x_test)[:, 1]
    isotonic = IsotonicRegression(y_min=0.001, y_max=0.999, out_of_bounds="clip")
    isotonic.fit(x_train.ravel(), y_train)
    isotonic_p = isotonic.predict(x_test.ravel())

    return {
        "status": "completed",
        "split": "strict chronological whole calendar dates; earliest 60% train, latest 40% untouched test",
        "unique_dates": len(dates),
        "train_dates": [d.isoformat() for d in train_dates],
        "test_dates": [d.isoformat() for d in test_dates],
        "train_rows": len(train),
        "test_rows": len(test),
        "train_base_rate": round(float(y_train.mean()), 6),
        "test_raw": metrics(y_test, raw),
        "test_sigmoid_calibrated": metrics(y_test, sigmoid_p),
        "test_isotonic_calibrated": metrics(y_test, isotonic_p),
        "test_raw_deciles": deciles(y_test, raw),
        "test_sigmoid_deciles": deciles(y_test, sigmoid_p),
        "test_isotonic_deciles": deciles(y_test, isotonic_p),
        "sigmoid_parameters": {
            "coefficient": float(sigmoid.coef_[0][0]),
            "intercept": float(sigmoid.intercept_[0]),
        },
        "isotonic_thresholds": {
            "x": [float(v) for v in isotonic.X_thresholds_],
            "y": [float(v) for v in isotonic.y_thresholds_],
        },
    }


def main():
    if not PRED.exists() or not RESULT.exists():
        raise SystemExit("Probability shadow CSV files are missing")
    predictions = {key(r): r for r in read_csv(PRED)}
    results = read_csv(RESULT)
    rows_by_course = {count: [] for count in VALID_COURSE_COUNTS}
    seen = set()
    excluded_partial_course_rows = 0
    excluded_invalid_probability_rows = 0
    excluded_unsupported_course_rows = 0

    for result in results:
        k = key(result)
        pred = predictions.get(k)
        if not pred or k in seen:
            continue
        seen.add(k)
        try:
            probability = float(pred["six_ticket_probability"])
            course_count = int(float(pred.get("course_known_count") or 0))
            hit = int(result.get("main_hit") == "1" or result.get("backup_hit") == "1")
            date = datetime.strptime(k[0], "%Y-%m-%d").date()
            if not math.isfinite(probability) or not 0 < probability < 1:
                excluded_invalid_probability_rows += 1
                continue
        except (ValueError, TypeError, KeyError):
            excluded_invalid_probability_rows += 1
            continue

        if 0 < course_count < 6:
            excluded_partial_course_rows += 1
            continue
        if course_count not in VALID_COURSE_COUNTS:
            excluded_unsupported_course_rows += 1
            continue
        rows_by_course[course_count].append({
            "date": date, "p": probability, "hit": hit,
        })

    cohort_results = {
        str(count): evaluate_cohort(sorted(rows, key=lambda r: r["date"]))
        for count, rows in rows_by_course.items()
    }
    usable_rows = sum(len(rows) for rows in rows_by_course.values())
    if usable_rows < 300:
        raise SystemExit(f"Insufficient valid rows after cohort filtering: {usable_rows}")

    output = {
        "status": "completed",
        "research_only": True,
        "does_not_change_live_predictions": True,
        "target": "six-ticket hit probability",
        "cohort_policy": "fit and evaluate separate calibrators for course_known_count=0 and =6; exclude counts 1-5",
        "matched_usable_rows": usable_rows,
        "usable_rows_by_course_count": {
            str(count): len(rows) for count, rows in rows_by_course.items()
        },
        "excluded_partial_course_rows": excluded_partial_course_rows,
        "excluded_invalid_probability_rows": excluded_invalid_probability_rows,
        "excluded_unsupported_course_rows": excluded_unsupported_course_rows,
        "cohorts": cohort_results,
        "caveats": [
            "Calibration improves probability interpretation, not necessarily ticket hit rate or ROI.",
            "Each cohort uses a strict whole-date chronological split; test labels are never used for fitting.",
            "Do not deploy a calibrator unless it beats raw probabilities on untouched later dates and remains stable across additional forward windows.",
            "Small subgroup and high-probability bins must be reported with counts.",
            "No production prediction, ticket selection, or stake logic is modified.",
        ],
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
