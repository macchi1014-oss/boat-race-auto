#!/usr/bin/env python3
"""Leakage-safe shadow test: predict whether a racer changes from entry lane to actual course.

Only prior dates are used to estimate each racer's entry-specific course-change tendency.
This is a descriptive prediction test, not a live model change.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/racer_history.csv")
OUT_JSON = Path("data/entry_course_change_shadow.json")
OUT_CSV = Path("data/entry_course_change_shadow_predictions.csv")
HOLDOUT_DATES = 5
PRIOR_STRENGTH = 10.0
PRIOR_ALPHA = 1.0
PRIOR_BETA = 9.0


def lane(value):
    try:
        n = int(float(value))
        return n if 1 <= n <= 6 else None
    except (TypeError, ValueError):
        return None


def build_observations(rows):
    observations = []
    for row in rows:
        date = str(row.get("date", "")).strip()
        racer = str(row.get("racer_number", "")).strip()
        entry = lane(row.get("entry_number"))
        course = lane(row.get("course_number"))
        if date and racer and entry and course:
            observations.append({
                "date": date, "racer_number": racer,
                "entry": entry, "changed": int(entry != course),
                "actual_course": course,
            })
    return sorted(observations, key=lambda x: (x["date"], x["racer_number"], x["entry"]))


def probability(successes, total, alpha=PRIOR_ALPHA, beta=PRIOR_BETA):
    return (successes + alpha) / (total + alpha + beta)


def predict_date(history, day_rows):
    entry_counts = defaultdict(lambda: [0, 0])
    racer_entry_counts = defaultdict(lambda: [0, 0])
    for item in history:
        entry_counts[item["entry"]][0] += item["changed"]
        entry_counts[item["entry"]][1] += 1
        racer_entry_counts[(item["racer_number"], item["entry"])][0] += item["changed"]
        racer_entry_counts[(item["racer_number"], item["entry"])][1] += 1

    predictions = []
    for item in day_rows:
        base_success, base_total = entry_counts[item["entry"]]
        base_p = probability(base_success, base_total)
        racer_success, racer_total = racer_entry_counts[(item["racer_number"], item["entry"])]
        # Empirical Bayes shrinkage toward the entry-lane population rate.
        racer_p = (racer_success + PRIOR_STRENGTH * base_p) / (racer_total + PRIOR_STRENGTH)
        predictions.append({
            **item,
            "entry_baseline_probability": base_p,
            "racer_shrunk_probability": racer_p,
            "prior_entry_samples": base_total,
            "prior_racer_entry_samples": racer_total,
        })
    return predictions


def metrics(rows, field):
    if not rows:
        return {"n": 0}
    eps = 1e-9
    ys = [r["changed"] for r in rows]
    ps = [min(1 - eps, max(eps, r[field])) for r in rows]
    brier = sum((p-y)**2 for p, y in zip(ps, ys)) / len(rows)
    logloss = -sum(y*math.log(p) + (1-y)*math.log(1-p) for p, y in zip(ps, ys)) / len(rows)
    threshold_hits = sum((p >= 0.5) == bool(y) for p, y in zip(ps, ys))
    positives = sum(ys)
    return {
        "n": len(rows), "changed": positives,
        "change_rate_percent": round(positives / len(rows) * 100, 3),
        "brier": round(brier, 6), "logloss": round(logloss, 6),
        "accuracy_at_0_5_percent": round(threshold_hits / len(rows) * 100, 3),
    }


def main():
    if not SOURCE.exists():
        raise SystemExit("Missing data/racer_history.csv")
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        raw = list(csv.DictReader(handle))
    obs = build_observations(raw)
    dates = sorted({r["date"] for r in obs})
    if len(dates) <= HOLDOUT_DATES:
        raise SystemExit("Not enough distinct dates for a prior-date holdout")

    holdout_start = dates[-HOLDOUT_DATES]
    history = []
    scored = []
    for date in dates:
        today = [r for r in obs if r["date"] == date]
        # Every prediction for a date uses strictly earlier dates only.
        if date >= holdout_start:
            scored.extend(predict_date(history, today))
        history.extend(today)

    baseline = metrics(scored, "entry_baseline_probability")
    racer_model = metrics(scored, "racer_shrunk_probability")
    improvement = {
        "brier_delta_racer_minus_baseline": round(racer_model["brier"] - baseline["brier"], 6),
        "logloss_delta_racer_minus_baseline": round(racer_model["logloss"] - baseline["logloss"], 6),
    }

    # Calibration table for the racer-shrunk model.
    bins = []
    for lower in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
        group = [r for r in scored if lower <= r["racer_shrunk_probability"] < lower + 0.1]
        if group:
            bins.append({
                "probability_band": f"{lower:.1f}-{lower+0.1:.1f}",
                "n": len(group),
                "mean_predicted_percent": round(sum(r["racer_shrunk_probability"] for r in group) / len(group) * 100, 2),
                "observed_change_percent": round(sum(r["changed"] for r in group) / len(group) * 100, 2),
            })

    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "source_rows": len(raw),
        "valid_racer_race_observations": len(obs),
        "date_count": len(dates),
        "holdout_dates": dates[-HOLDOUT_DATES:],
        "strict_prior_date_only": True,
        "baseline_entry_lane_model": baseline,
        "racer_entry_shrunk_model": racer_model,
        "deltas_lower_is_better": improvement,
        "calibration": bins,
        "decision_rule": "Only consider racer-specific tendency useful if it improves both Brier and logloss on later dates and remains stable across venues and entry lanes. This test does not evaluate exact trifecta tickets.",
    }
    OUT_JSON.parent.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = ["date", "racer_number", "entry", "actual_course", "changed",
              "entry_baseline_probability", "racer_shrunk_probability",
              "prior_entry_samples", "prior_racer_entry_samples"]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows([{k: r[k] for k in fields} for r in scored])
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
