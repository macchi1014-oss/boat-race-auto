#!/usr/bin/env python3
"""Leakage-safe prior-date start-timing mean/consistency validation.

Research only. Every target date is scored before any result from that date
is added to racer history. This does not alter main.py or live predictions.
"""
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/racer_history.csv")
OUTPUT = Path("data/second_gen_prior_st_validation.json")
FEATURES = Path("data/second_gen_prior_st_features.csv")
PRIOR_STRENGTH = 5.0
MIN_ST = 0.001
MAX_ST = 1.0


def num(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def sample_band(n):
    if n == 0:
        return "0"
    if n < 5:
        return "1-4"
    if n < 10:
        return "5-9"
    if n < 30:
        return "10-29"
    return "30+"


def summarize(items):
    n = len(items)
    return {
        "races": n,
        "winner_top1_percent": round(100 * sum(x["top1"] for x in items) / n, 2) if n else None,
        "winner_top3_percent": round(100 * sum(x["top3"] for x in items) / n, 2) if n else None,
        "mean_winner_rank": round(statistics.mean(x["rank"] for x in items), 3) if n else None,
    }


def rank_metric(candidates, winner, key, reverse=False):
    ranked = sorted(candidates, key=lambda x: ((-x[key]) if reverse else x[key], x["racer_number"]))
    rank = next((i + 1 for i, item in enumerate(ranked) if item["racer_number"] == winner), None)
    if rank is None:
        return None
    return {"rank": rank, "top1": int(rank == 1), "top3": int(rank <= 3)}


def main():
    if not INPUT.exists():
        raise SystemExit("racer_history.csv is missing")
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    by_date = defaultdict(list)
    for row in rows:
        by_date[row.get("date", "")].append(row)

    history = defaultdict(list)
    global_st_history = []
    evaluated = defaultdict(list)
    by_samples = defaultdict(lambda: defaultdict(list))
    feature_rows = []
    target_races = 0
    dates = sorted(d for d in by_date if d)

    for date in dates:
        today = by_date[date]
        global_mean = statistics.mean(global_st_history) if global_st_history else 0.17
        global_std = statistics.pstdev(global_st_history) if len(global_st_history) >= 2 else 0.04
        races = defaultdict(list)
        for row in today:
            races[(row.get("stadium_number", ""), row.get("race_number", ""))].append(row)

        # Build all features for the date before revealing any result from it.
        for (stadium, race_no), participants in sorted(races.items()):
            target_races += 1
            candidates = []
            for row in participants:
                racer = str(row.get("racer_number", "")).strip()
                prior = history[racer]
                sts = [x for x in prior if MIN_ST <= x <= MAX_ST]
                n = len(sts)
                mean = statistics.mean(sts) if sts else None
                std = statistics.pstdev(sts) if n >= 2 else None
                shrunk_mean = ((sum(sts) + PRIOR_STRENGTH * global_mean) /
                               (n + PRIOR_STRENGTH))
                # Variability is stabilized toward the current historical population.
                shrunk_std = (((std or global_std) * n + PRIOR_STRENGTH * global_std) /
                              (n + PRIOR_STRENGTH))
                item = {
                    "date": date, "stadium_number": stadium, "race_number": race_no,
                    "racer_number": racer, "name": row.get("name", ""),
                    "prior_st_samples": n,
                    "prior_result_st_mean": round(mean, 5) if mean is not None else "",
                    "prior_result_st_stddev": round(std, 5) if std is not None else "",
                    "shrunk_st_mean": round(shrunk_mean, 6),
                    "shrunk_st_consistency": round(shrunk_std, 6),
                    "sample_band": sample_band(n),
                    "feature_cutoff_rule": "strictly_before_target_date",
                }
                candidates.append(item)
                feature_rows.append(item)

            winners = [r for r in participants if num(r.get("place_number")) == 1]
            if len(winners) == 1 and len(candidates) >= 3:
                winner = str(winners[0].get("racer_number", ""))
                metrics = {
                    "prior_st_mean_only": rank_metric(candidates, winner, "shrunk_st_mean"),
                    "prior_st_consistency_only": rank_metric(candidates, winner, "shrunk_st_consistency"),
                }
                combined = []
                for item in candidates:
                    combined.append({**item, "combined_score":
                        0.7 * item["shrunk_st_mean"] + 0.3 * item["shrunk_st_consistency"]})
                metrics["prior_st_mean_plus_consistency"] = rank_metric(
                    combined, winner, "combined_score")
                if all(metrics.values()):
                    for method, value in metrics.items():
                        evaluated[method].append(value)
                    winner_item = next(x for x in candidates if x["racer_number"] == winner)
                    band = winner_item["sample_band"]
                    for method, value in metrics.items():
                        by_samples[band][method].append(value)

        # Only after the full date is featured do its results enter future history.
        for row in today:
            racer = str(row.get("racer_number", "")).strip()
            st = num(row.get("result_start_timing"))
            place = num(row.get("place_number"))
            if racer and st is not None and MIN_ST <= st <= MAX_ST and place is not None and 1 <= place <= 6:
                history[racer].append(st)
                global_st_history.append(st)

    FEATURES.parent.mkdir(exist_ok=True)
    fields = list(feature_rows[0]) if feature_rows else [
        "date", "stadium_number", "race_number", "racer_number", "feature_cutoff_rule"]
    with FEATURES.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(feature_rows)

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_date_only": True,
        "same_day_results_excluded": True,
        "source_rows": len(rows),
        "target_dates": len(dates),
        "target_races": target_races,
        "evaluated_races_same_candidate_set": len(next(iter(evaluated.values()))) if evaluated else 0,
        "prior_strength": PRIOR_STRENGTH,
        "comparisons": {name: summarize(values) for name, values in evaluated.items()},
        "winner_prior_st_sample_bands": {
            band: {name: summarize(values) for name, values in methods.items()}
            for band, methods in sorted(by_samples.items())
        },
        "feature_definitions": {
            "mean": "historical result ST mean, shrunk toward the prior population mean",
            "consistency": "historical result ST population standard deviation, shrunk toward prior population variability; lower is more consistent",
            "combined": "0.7 * shrunk mean + 0.3 * shrunk standard deviation; exploratory fixed weights",
        },
        "caveats": [
            "Ranking diagnostic only; not a trifecta ROI test.",
            "ST is recorded outcome history strictly before target date, never the target race's ST.",
            "Short history windows and small sample bands are unstable.",
            "Combined weights are exploratory and not optimized on a holdout set.",
            "Historical association does not establish future predictive value.",
        ],
    }
    OUTPUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not summary["evaluated_races_same_candidate_set"]:
        raise SystemExit("No paired races available for prior-ST validation")


if __name__ == "__main__":
    main()
