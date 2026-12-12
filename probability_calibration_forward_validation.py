#!/usr/bin/env python3
"""Research-only chronological calibration audit for the probability shadow model.

Fits calibrators on earlier whole calendar dates and evaluates on later dates.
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


def main():
    if not PRED.exists() or not RESULT.exists():
        raise SystemExit("Probability shadow CSV files are missing")
    predictions = {key(r): r for r in read_csv(PRED)}
    results = read_csv(RESULT)
    rows = []
    seen = set()
    for result in results:
        k = key(result)
        pred = predictions.get(k)
        if not pred or k in seen:
            continue
        try:
            probability = float(pred["six_ticket_probability"])
            course_count = int(float(pred.get("course_known_count") or 0))
            hit = int(result.get("main_hit") == "1" or result.get("backup_hit") == "1")
            date = datetime.strptime(k[0], "%Y-%m-%d").date()
            if not math.isfinite(probability) or not 0 < probability < 1:
                continue
        except (ValueError, TypeError, KeyError):
            continue
        rows.append({"date": date, "p": probability, "hit": hit,
                     "course_known_count": course_count})
        seen.add(k)

    rows.sort(key=lambda r: (r["date"],))
    dates = sorted({r["date"] for r in rows})
    if len(dates) < 10 or len(rows) < 300:
        raise SystemExit(f"Insufficient sample: rows={len(rows)}, dates={len(dates)}")

    # Whole-date chronological split: earliest 60% for calibration, latest 40% untouched.
    split = max(1, min(len(dates)-1, int(len(dates) * 0.60)))
    train_dates, test_dates = dates[:split], dates[split:]
    train = [r for r in rows if r["date"] in set(train_dates)]
    test = [r for r in rows if r["date"] in set(test_dates)]
    x_train = np.asarray([r["p"] for r in train]).reshape(-1, 1)
    y_train = np.asarray([r["hit"] for r in train])
    x_test = np.asarray([r["p"] for r in test]).reshape(-1, 1)
    y_test = np.asarray([r["hit"] for r in test])
    raw = x_test.ravel()

    # Sigmoid calibration is lower variance; isotonic can model non-linear overconfidence.
    sigmoid = LogisticRegression(C=1.0, solver="lbfgs", random_state=0)
    sigmoid.fit(x_train, y_train)
    sigmoid_p = sigmoid.predict_proba(x_test)[:, 1]
    isotonic = IsotonicRegression(y_min=0.001, y_max=0.999, out_of_bounds="clip")
    isotonic.fit(x_train.ravel(), y_train)
    isotonic_p = isotonic.predict(x_test.ravel())

    groups = {}
    for count in (0, 1, 2, 3, 4, 5, 6):
        subset = [r for r in test if r["course_known_count"] == count]
        if not subset:
            continue
        groups[str(count)] = metrics(
            [r["hit"] for r in subset], [r["p"] for r in subset]
        )

    output = {
        "status": "completed",
        "research_only": True,
        "does_not_change_live_predictions": True,
        "target": "six-ticket hit probability",
        "split": "strict chronological whole calendar dates; earliest 60% train, latest 40% test",
        "matched_rows": len(rows),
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
        "test_raw_by_course_known_count": groups,
        "sigmoid_parameters": {
            "coefficient": float(sigmoid.coef_[0][0]),
            "intercept": float(sigmoid.intercept_[0]),
        },
        "isotonic_thresholds": {
            "x": [float(v) for v in isotonic.X_thresholds_],
            "y": [float(v) for v in isotonic.y_thresholds_],
        },
        "caveats": [
            "Calibration improves probability interpretation, not necessarily ticket hit rate or ROI.",
            "The calibration split is chronological and whole-date; no test labels are used for fitting.",
            "Do not deploy a calibrator unless it beats raw probabilities on untouched later dates and remains stable across additional forward windows.",
            "No production prediction or stake logic is modified.",
        ],
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
