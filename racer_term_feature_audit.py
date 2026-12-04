#!/usr/bin/env python3
"""Leakage-safe audit of official term-development signals against settled races.

This is a research-only, race-level ranking audit. Term rows are selected only
when their effective date is on or before the target race date. No live picks
or production scoring are changed.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

from racer_term_features import latest_available_development, development_features

TERM_FILE = Path("data/racer_term_development/official_racer_term_changes.csv")
RACE_FILE = Path("data/second_gen_prior_racer_features.csv")
OUT_JSON = Path("data/racer_term_feature_audit.json")
OUT_CSV = Path("data/racer_term_feature_audit.csv")


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def number(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def average_ranks(values, higher=True):
    ordered = sorted(values.items(), key=lambda item: item[1], reverse=higher)
    ranks = {}
    i = 0
    while i < len(ordered):
        j = i + 1
        while j < len(ordered) and ordered[j][1] == ordered[i][1]:
            j += 1
        rank = (i + 1 + j) / 2.0
        for lane, _ in ordered[i:j]:
            ranks[lane] = rank
        i = j
    return ranks


def correlation(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    dx = [x - mx for x in xs]
    dy = [y - my for y in ys]
    denom = math.sqrt(sum(x*x for x in dx) * sum(y*y for y in dy))
    return round(sum(x*y for x, y in zip(dx, dy)) / denom, 4) if denom else None


def summarize(rows):
    n = len(rows)
    if not n:
        return {"races": 0, "boats": 0}
    return {
        "races": n,
        "boats": sum(r["valid_boats"] for r in rows),
        "winner_in_predicted_top1_percent": round(
            100 * sum(r["winner_top1"] for r in rows) / n, 2
        ),
        "winner_in_predicted_top2_percent": round(
            100 * sum(r["winner_top2"] for r in rows) / n, 2
        ),
        "winner_in_predicted_top3_percent": round(
            100 * sum(r["winner_top3"] for r in rows) / n, 2
        ),
        "mean_finish_of_top_ranked_boat": round(
            sum(r["top_ranked_finish"] for r in rows) / n, 3
        ),
        "mean_spearman_feature_vs_finish_rank": round(
            sum(r["spearman"] for r in rows if r["spearman"] is not None)
            / max(1, sum(r["spearman"] is not None for r in rows)), 4
        ),
    }


def main():
    term_rows = read_csv(TERM_FILE)
    term_rows_by_racer = defaultdict(list)
    for term_row in term_rows:
        term_rows_by_racer[str(term_row.get("racer_number", "")).strip()].append(term_row)
    race_rows = read_csv(RACE_FILE)
    by_race = defaultdict(list)
    for row in race_rows:
        key = (row.get("date", ""), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        if all(key):
            by_race[key].append(row)

    feature_names = [
        "term_win_rate_change", "term_top2_rate_change", "term_top3_rate_change",
        "term_st_improvement", "term_ability_change", "term_grade_change",
        "course_top2_change", "course_top3_change", "course_st_improvement",
    ]
    evaluated = {name: [] for name in feature_names}
    term_coverage = defaultdict(int)
    output_rows = []

    for key in sorted(by_race):
        field = by_race[key]
        if len(field) != 6:
            continue
        date = key[0]
        values = {}
        finishes = {}
        for row in field:
            racer = str(row.get("racer_number", "")).strip()
            finish = number(row.get("actual_finish"))
            if not racer or finish is None:
                continue
            selected = latest_available_development(term_rows_by_racer.get(racer, []), racer, date)
            features = development_features(selected)
            if selected:
                term_coverage[str(selected.get("to_term", ""))] += 1
            course = str(row.get("feature_course", "")).strip()
            # If the pre-race course estimate is unavailable, leave lane-specific
            # features missing rather than guessing from a post-race value or
            # accidentally using an unrelated variable.
            if course in {"1", "2", "3", "4", "5", "6"}:
                features["course_top2_change"] = features.get(f"course{course}_top2_change")
                features["course_top3_change"] = features.get(f"course{course}_top3_change")
                features["course_st_improvement"] = features.get(f"course{course}_st_improvement")
            else:
                features["course_top2_change"] = None
                features["course_top3_change"] = None
                features["course_st_improvement"] = None
            values[racer] = features
            finishes[racer] = finish
        if len(values) != 6 or len(finishes) != 6:
            continue

        for feature in feature_names:
            observed = {lane: values[lane].get(feature) for lane in values
                        if values[lane].get(feature) is not None}
            if len(observed) < 4:
                continue
            ranks = average_ranks(observed, higher=True)
            finish_ranks = average_ranks(finishes, higher=False)
            common = sorted(observed)
            rho = correlation([ranks[x] for x in common],
                              [finish_ranks[x] for x in common])
            ordered = sorted(observed, key=lambda racer: (-observed[racer], int(racer)))
            winner_racer = next((racer for racer in finishes if finishes[racer] == 1), "")
            winner_rank = ranks.get(winner_racer)
            record = {
                "feature": feature,
                "date": date,
                "stadium_number": key[1],
                "race_number": key[2],
                "valid_boats": len(observed),
                "winner_top1": int(winner_racer in ordered[:1]),
                "winner_top2": int(winner_racer in ordered[:2]),
                "winner_top3": int(winner_racer in ordered[:3]),
                "top_ranked_finish": finishes[ordered[0]],
                "spearman": rho,
                "winner_feature_rank": winner_rank,
            }
            evaluated[feature].append(record)
            output_rows.append(record)

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "race_source": str(RACE_FILE),
        "term_source": str(TERM_FILE),
        "strict_effective_date_cutoff": True,
        "minimum_valid_boats_per_feature": 4,
        "term_rows": len(term_rows),
        "race_feature_rows": len(race_rows),
        "complete_six_boat_races": sum(len(v) == 6 for v in by_race.values()),
        "term_selection_counts_by_to_term": dict(sorted(term_coverage.items())),
        "features": {name: summarize(evaluated[name]) for name in feature_names},
        "limitations": [
            "This is a retrospective association audit, not proof of causal improvement.",
            "The race sample covers only races represented in the current prior-racer feature dataset.",
            "Course-specific signals are evaluated only when that racer has sufficient course samples in both terms.",
            "No production prediction or ticket logic is modified.",
        ],
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        fields = ["feature", "date", "stadium_number", "race_number", "valid_boats",
                  "winner_top1", "winner_top2", "winner_top3", "top_ranked_finish",
                  "spearman", "winner_feature_rank"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
