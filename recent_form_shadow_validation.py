#!/usr/bin/env python3
"""Research-only, strictly prior-date recent-form ranking audit.

This is a candidate-ranking diagnostic, not a ticket ROI test.  It never
modifies live prediction code or prediction data.
"""
import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

SOURCE = Path("data/racer_history.csv")
OUT = Path("data/recent_form_shadow")
OUT.mkdir(parents=True, exist_ok=True)
MIN_PRIOR_STARTS = 3
WEIGHTS = (0.0, 0.25, 0.5, 1.0)


def number(value):
    try:
        x = float(value)
        return x if x == x and abs(x) != float("inf") else None
    except (TypeError, ValueError):
        return None


def rank_points(values, higher=True):
    """Average ranks converted to points; exact ties receive equal points."""
    observed = [(i, v) for i, v in enumerate(values) if v is not None]
    observed.sort(key=lambda x: x[1], reverse=higher)
    points = [None] * len(values)
    i = 0
    while i < len(observed):
        j = i + 1
        while j < len(observed) and observed[j][1] == observed[i][1]:
            j += 1
        average_rank = ((i + 1) + j) / 2
        score = 7 - average_rank
        for k in range(i, j):
            points[observed[k][0]] = score
        i = j
    return points


def metrics(rows, weight, feature_name):
    n = top1 = top3 = 0
    rank_sum = 0.0
    for row in rows:
        scores = [
            row["base_points"][i] + weight * row[feature_name][i]
            for i in range(6)
        ]
        winner_score = scores[row["winner_index"]]
        better = sum(x > winner_score for x in scores)
        equal = sum(x == winner_score for x in scores)
        winner_rank = better + 1 + (equal - 1) / 2
        n += 1
        top1 += int(better == 0)
        top3 += int(winner_rank <= 3)
        rank_sum += winner_rank
    if not n:
        return {"races": 0, "winner_top1_pct": None,
                "winner_top3_pct": None, "mean_winner_rank": None}
    return {
        "races": n,
        "winner_top1_pct": round(100 * top1 / n, 2),
        "winner_top3_pct": round(100 * top3 / n, 2),
        "mean_winner_rank": round(rank_sum / n, 3),
    }


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Missing input: {SOURCE}")
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        source_rows = list(csv.DictReader(handle))

    by_racer = defaultdict(list)
    by_race = defaultdict(list)
    for row in source_rows:
        if not row.get("date") or not row.get("racer_number"):
            continue
        by_racer[row["racer_number"]].append(row)
        by_race[(row["date"], row["stadium_number"], row["race_number"])].append(row)
    for records in by_racer.values():
        records.sort(key=lambda x: (x["date"], int(x.get("stadium_number") or 0),
                                    int(x.get("race_number") or 0)))

    def recent_metric(racer, target_date, window, metric):
        prior = [x for x in by_racer[racer] if x["date"] < target_date][-window:]
        finishes = [number(x.get("place_number")) for x in prior]
        finishes = [x for x in finishes if x is not None and 1 <= x <= 6]
        if len(finishes) < MIN_PRIOR_STARTS:
            return None
        if metric == "win":
            return sum(x == 1 for x in finishes) / len(finishes)
        if metric == "top2":
            return sum(x <= 2 for x in finishes) / len(finishes)
        # Higher score means better recent finishing position.
        return -sum(finishes) / len(finishes)

    rows = []
    skipped = defaultdict(int)
    for key, race in sorted(by_race.items()):
        if len(race) != 6:
            skipped["not_six_rows"] += 1
            continue
        winners = [i for i, x in enumerate(race)
                   if number(x.get("place_number")) == 1]
        if len(winners) != 1:
            skipped["no_unique_winner"] += 1
            continue
        base_values = [number(x.get("national_win_rate")) for x in race]
        if any(x is None for x in base_values):
            skipped["missing_national_win_rate"] += 1
            continue
        recent = {}
        complete = True
        for name, window, metric in (
            ("recent5_win", 5, "win"),
            ("recent10_win", 10, "win"),
            ("recent5_top2", 5, "top2"),
            ("recent10_top2", 10, "top2"),
            ("recent5_finish", 5, "finish"),
            ("recent10_finish", 10, "finish"),
        ):
            values = [recent_metric(x["racer_number"], key[0], window, metric)
                      for x in race]
            if any(x is None for x in values):
                complete = False
            recent[name] = values
        if not complete:
            skipped["insufficient_prior_starts_for_all_boats"] += 1
            continue
        item = {
            "date": key[0],
            "stadium_number": key[1],
            "race_number": key[2],
            "winner_index": winners[0],
            "base_points": rank_points(base_values),
        }
        for name, values in recent.items():
            item[name] = rank_points(values)
        rows.append(item)

    if len(rows) < 100:
        raise SystemExit(f"Insufficient complete races: {len(rows)}")
    dates = sorted({x["date"] for x in rows})
    split_index = max(1, min(len(dates) - 1, int(len(dates) * 0.70)))
    cutoff = dates[split_index - 1]
    train = [x for x in rows if x["date"] <= cutoff]
    test = [x for x in rows if x["date"] > cutoff]
    feature = "recent5_finish"

    train_scores = {
        str(w): metrics(train, w, feature) for w in WEIGHTS
    }
    selected = sorted(
        WEIGHTS,
        key=lambda w: (
            -(train_scores[str(w)]["winner_top3_pct"] or -1),
            train_scores[str(w)]["mean_winner_rank"] or 99,
            w,
        ),
    )[0]
    test_scores = {
        str(w): metrics(test, w, feature) for w in WEIGHTS
    }
    all_scores = {
        str(w): metrics(rows, w, feature) for w in WEIGHTS
    }

    other_features = {}
    for name in ("recent5_top2", "recent10_top2", "recent10_finish"):
        other_features[name] = {
            str(w): metrics(test, w, name) for w in WEIGHTS
        }

    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_calendar_dates_only": True,
        "ranking_diagnostic_not_ticket_roi": True,
        "source": str(SOURCE),
        "source_rows": len(source_rows),
        "unique_racers": len(by_racer),
        "candidate_races": len(by_race),
        "complete_six_boat_races": len(rows),
        "date_range": [dates[0], dates[-1]],
        "minimum_prior_starts_per_boat": MIN_PRIOR_STARTS,
        "chronological_split": {
            "train_through": cutoff,
            "test_from": dates[split_index],
            "train_races": len(train),
            "test_races": len(test),
            "selection_rule": "maximize train winner top-3 coverage, tie-break by mean winner rank",
            "selected_weight": selected,
        },
        "recent5_finish": {
            "train": train_scores,
            "test": test_scores,
            "all": all_scores,
            "selected_test": test_scores[str(selected)],
        },
        "other_test_features": other_features,
        "skipped": dict(skipped),
        "caveats": [
            "Recent-form values use only starts on calendar dates strictly before the target race date.",
            "All six entrants must have at least three prior starts within the available history file.",
            "The current history file spans a short period; results are exploratory and may be unstable.",
            "This measures winner ranking only, not six-ticket hit rate, payout, or ROI.",
            "No production prediction or ticket logic is modified.",
        ],
    }
    target = OUT / "recent_form_shadow_validation.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
