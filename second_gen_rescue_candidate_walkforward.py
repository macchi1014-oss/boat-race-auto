#!/usr/bin/env python3
"""Research-only expanding-window validation of one rescue candidate outside the baseline top four.

The rescue feature/rule is selected only from earlier calendar dates, using the
rate at which it recovers winners missed by the baseline top four. This measures
winner-candidate coverage only, NOT six-ticket trifecta hit rate or profitability.
"""
import csv, itertools, json, math, statistics
from collections import defaultdict
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PREDICTIONS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT = Path("data/second_gen_rescue_candidate_walkforward.json")
CSV_OUT = Path("data/second_gen_rescue_candidate_walkforward.csv")
VARIANT = "base_only"
HIGH_PAYOUT = 10000
MIN_TRAIN_DATES = 3
MIN_TRAIN_MISSES = 30

FEATURES = {
    "boat_top_2_percent": ("boat_top_2_percent", "higher"),
    "motor_top_2_percent": ("motor_top_2_percent", "higher"),
    "national_win_rate": ("national_win_rate", "higher"),
    "local_win_rate": ("local_win_rate", "higher"),
    "average_start_timing": ("average_start_timing", "lower"),
}
RULES = [(x,) for x in FEATURES]
RULES += [("boat_top_2_percent", "motor_top_2_percent"),
          ("national_win_rate", "local_win_rate"),
          ("boat_top_2_percent", "national_win_rate"),
          ("motor_top_2_percent", "average_start_timing")]

def num(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None

def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def key(r):
    return (r.get("date", ""), str(r.get("stadium_number", "")), str(r.get("race_number", "")))

def average_ranks(entrants, names):
    per_feature = []
    for name in names:
        field, direction = FEATURES[name]
        vals = [num(r.get(field)) for r in entrants]
        if any(v is None for v in vals):
            return None
        order = sorted(range(6), key=lambda i: ((-vals[i]) if direction == "higher" else vals[i],
                                                int(entrants[i]["entry_number"])))
        ranks = [0] * 6
        for rank, idx in enumerate(order, 1):
            ranks[idx] = rank
        per_feature.append(ranks)
    return [statistics.mean(ranks[i] for ranks in per_feature) for i in range(6)]

def build():
    history = defaultdict(list)
    for r in read(HISTORY):
        if all(key(r)):
            history[key(r)].append(r)
    preds = {}
    for p in read(PREDICTIONS):
        if p.get("variant") == VARIANT:
            k = key(p)
            if k in preds:
                raise SystemExit(f"Duplicate prediction: {k}")
            preds[k] = p
    races = []
    for k, entrants in history.items():
        p = preds.get(k)
        if len(entrants) != 6 or p is None:
            continue
        winner_rows = [r for r in entrants if num(r.get("place_number")) == 1]
        payout = num(p.get("payout_yen"))
        top4 = [x.strip() for x in (p.get("top4_candidates") or "").split(";") if x.strip()]
        if len(winner_rows) != 1 or payout is None or len(top4) != 4 or len(set(top4)) != 4:
            continue
        lanes = [str(int(num(r["entry_number"]))) for r in entrants if num(r.get("entry_number")) is not None]
        if len(lanes) != 6 or len(set(lanes)) != 6:
            continue
        winner = str(int(num(winner_rows[0]["entry_number"])))
        if winner not in lanes:
            continue
        race = {"key": k, "date": k[0], "payout": int(payout),
                "high": int(payout >= HIGH_PAYOUT), "winner": winner,
                "top4": top4, "base_hit": int(winner in top4), "rules": {}}
        for rule in RULES:
            scores = average_ranks(entrants, rule)
            if scores is None:
                race["rules"][rule] = None
                continue
            ranked = sorted(zip(lanes, scores), key=lambda x: (x[1], int(x[0])))
            race["rules"][rule] = next((lane for lane, _ in ranked if lane not in top4), None)
        races.append(race)
    return sorted(races, key=lambda r: (r["date"], int(r["key"][1]), int(r["key"][2])))

def summarize(rows, rule=None):
    n = len(rows)
    misses = [r for r in rows if not r["base_hit"]]
    eligible = [r for r in misses if rule is not None and r["rules"].get(rule) is not None]
    rescued = [r for r in eligible if r["rules"][rule] == r["winner"]]
    return {"races": n, "baseline_top4_winner_coverage": round(100 * sum(r["base_hit"] for r in rows) / n, 2) if n else None,
            "baseline_misses": len(misses), "rescue_eligible_baseline_misses": len(eligible),
            "rescue_coverage_percent_of_eligible_misses": round(100 * len(rescued) / len(eligible), 2) if eligible else None,
            "expanded_top5_winner_coverage": round(100 * (sum(r["base_hit"] for r in rows) + len(rescued)) / n, 2) if n else None,
            "high_payout_races": sum(r["high"] for r in rows),
            "high_payout_baseline_misses": sum(r["high"] and not r["base_hit"] for r in rows),
            "high_payout_rescued": sum(r["high"] and not r["base_hit"] and rule is not None and r["rules"].get(rule) == r["winner"] for r in rows)}

def main():
    races = build()
    dates = sorted({r["date"] for r in races})
    folds, oos, freq = [], [], defaultdict(int)
    for i in range(MIN_TRAIN_DATES, len(dates)):
        prior = [r for r in races if r["date"] in set(dates[:i])]
        test = [r for r in races if r["date"] == dates[i]]
        train_misses = [r for r in prior if not r["base_hit"]]
        if len(train_misses) < MIN_TRAIN_MISSES or not test:
            continue
        scored = []
        for rule in RULES:
            eligible = [r for r in train_misses if r["rules"].get(rule) is not None]
            rescued = sum(r["rules"][rule] == r["winner"] for r in eligible)
            rate = rescued / len(eligible) if eligible else -1
            scored.append((rate, rescued, len(eligible), -len(rule), rule))
        chosen = max(scored)[-1]
        train_summary = summarize(prior, chosen)
        test_summary = summarize(test, chosen)
        folds.append({"test_date": dates[i], "train_start": dates[0], "train_end": dates[i-1],
                      "train_races": len(prior), "train_baseline_misses": len(train_misses),
                      "selected_rule": list(chosen), "selected_train": train_summary,
                      "test": test_summary,
                      "test_high_payout": summarize([r for r in test if r["high"]], chosen)})
        freq["+".join(chosen)] += 1
        oos.extend((r, chosen) for r in test)
    if not folds:
        raise SystemExit("No eligible expanding-window folds")
    selected_rows = [r for r, _ in oos]
    # Aggregate using each fold's own prior-date-selected rule.
    n = len(oos)
    base_hits = sum(r["base_hit"] for r, _ in oos)
    rescued = sum((not r["base_hit"]) and r["rules"].get(rule) == r["winner"] for r, rule in oos)
    hp = [(r, rule) for r, rule in oos if r["high"]]
    hp_misses = [(r, rule) for r, rule in hp if not r["base_hit"]]
    hp_rescued = sum(r["rules"].get(rule) == r["winner"] for r, rule in hp_misses)
    report = {"research_only": True, "does_not_change_live_predictions": True,
      "strict_expanding_window_prior_dates_only": True, "same_day_results_excluded_from_rule_selection": True,
      "whole_calendar_dates_only": True, "selected_rule_by_prior_missed_winner_recovery_rate": True,
      "metric_scope": "Winner-in-candidate coverage only; not trifecta ticket hit rate or ROI.",
      "paired_races": len(races), "date_count": len(dates), "out_of_sample_dates": [f["test_date"] for f in folds],
      "fold_count": len(folds), "out_of_sample_races": n, "baseline_top4_winner_coverage_percent": round(100*base_hits/n,2),
      "expanded_top5_winner_coverage_percent": round(100*(base_hits+rescued)/n,2),
      "rescue_additional_winners": rescued, "high_payout_races": len(hp),
      "high_payout_baseline_misses": len(hp_misses), "high_payout_rescued": hp_rescued,
      "selected_rule_frequency": dict(sorted(freq.items())), "folds": folds,
      "caveats": ["Candidate coverage is not six-ticket trifecta hit rate or profitability.",
        "The selector optimizes recovery on prior-date baseline misses; repeated rule comparison may overfit.",
        "All candidate rules use only pre-race entrant statistics. Results/payout are labels only.",
        "Production predictions, ticket construction, and main.py remain unchanged."]}
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as f:
        fields = ["test_date","train_end","selected_rule","train_baseline_misses","train_rescue_coverage",
                  "test_races","test_baseline_coverage","test_expanded_coverage","test_high_payout_races",
                  "test_high_payout_misses","test_high_payout_rescued"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for x in folds:
            w.writerow({"test_date":x["test_date"],"train_end":x["train_end"],
              "selected_rule":"+".join(x["selected_rule"]),
              "train_baseline_misses":x["train_baseline_misses"],
              "train_rescue_coverage":x["selected_train"]["rescue_coverage_percent_of_eligible_misses"],
              "test_races":x["test"]["races"],
              "test_baseline_coverage":x["test"]["baseline_top4_winner_coverage"],
              "test_expanded_coverage":x["test"]["expanded_top5_winner_coverage"],
              "test_high_payout_races":x["test_high_payout"]["races"],
              "test_high_payout_misses":x["test_high_payout"]["baseline_misses"],
              "test_high_payout_rescued":x["test_high_payout"]["high_payout_rescued"]})
    print(json.dumps({k:report[k] for k in ("fold_count","out_of_sample_races","baseline_top4_winner_coverage_percent","expanded_top5_winner_coverage_percent","rescue_additional_winners","high_payout_races","high_payout_baseline_misses","high_payout_rescued","selected_rule_frequency")}, ensure_ascii=False))

if __name__ == "__main__":
    main()
