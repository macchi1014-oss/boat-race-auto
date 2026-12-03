#!/usr/bin/env python3
"""Research-only chronological holdout for prior-date racer-style weighting."""
import csv, json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_prior_racer_style_validation.csv")
PICKS = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_prior_racer_style_forward_validation.json")
OUT_CSV = Path("data/second_gen_prior_racer_style_forward_validation.csv")
VARIANT = "base_only"


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def key(r):
    return (r["date"], r["stadium_number"], r["race_number"])


def metric(rows):
    n = len(rows)
    hits = sum(int(r["hit"]) for r in rows)
    returned = sum(int(float(r["payout_yen"])) for r in rows if int(r["hit"]))
    stake = n * 600
    return {"races": n, "hits": hits,
            "hit_rate_percent": round(100*hits/n, 2) if n else None,
            "stake_yen": stake, "return_yen": returned,
            "profit_yen": returned-stake,
            "roi_percent": round(100*returned/stake, 2) if stake else None}


def main():
    style = read(SOURCE)
    picks = read(PICKS)
    base = {}
    for r in picks:
        if r.get("variant") == VARIANT:
            k = key(r)
            if k in base:
                raise SystemExit(f"Duplicate baseline key: {k}")
            base[k] = r

    weights = sorted({float(r["weight"]) for r in style})
    by_weight = defaultdict(dict)
    for r in style:
        k = key(r)
        w = float(r["weight"])
        if k in by_weight[w]:
            raise SystemExit(f"Duplicate style key: {k}, weight={w}")
        by_weight[w][k] = r

    reference = set(by_weight[weights[0]])
    if not reference or any(set(by_weight[w]) != reference for w in weights):
        raise SystemExit("Profile weights do not use identical race keys")
    dates = sorted({k[0] for k in reference})
    split_at = max(1, min(len(dates)-1, int(len(dates)*0.7)))
    train_dates, test_dates = dates[:split_at], dates[split_at:]
    if not train_dates or not test_dates or max(train_dates) >= min(test_dates):
        raise SystemExit("Invalid chronological train/test split")

    train_metrics = {str(w): metric([
        {"hit": int(by_weight[w][k]["combo_hit"]),
         "payout_yen": by_weight[w][k]["payout_yen"]}
        for k in reference if k[0] in set(train_dates)
    ]) for w in weights}
    selected = sorted(weights, key=lambda w: (
        -train_metrics[str(w)]["roi_percent"],
        -train_metrics[str(w)]["hit_rate_percent"], w
    ))[0]

    test_keys = sorted(k for k in reference if k[0] in set(test_dates))
    adaptive_test = []
    baseline_test = []
    baseline_duplicate_winning_slot_races = 0
    baseline_winning_ticket_slots = 0
    for k in test_keys:
        r = by_weight[selected][k]
        b = base.get(k)
        if b is None:
            raise SystemExit(f"Missing matched baseline race: {k}")
        main = [x for x in (b.get("main_candidates") or "").split(";") if x]
        backup = [x for x in (b.get("backup_candidates") or "").split(";") if x]
        if len(main) != 3 or len(backup) != 3:
            raise SystemExit(f"Baseline does not contain six ticket slots: {k}")
        actual = b.get("winning_combination", "")
        payout = int(float(b["payout_yen"]))
        if actual != r["winning_combination"] or payout != int(float(r["payout_yen"])):
            raise SystemExit(f"Outcome labels differ: {k}")
        adaptive_test.append({"hit": int(r["combo_hit"]), "payout_yen": payout})
        winning_ticket_multiplicity = (main + backup).count(actual)
        baseline_duplicate_winning_slot_races += int(winning_ticket_multiplicity > 1)
        baseline_winning_ticket_slots += winning_ticket_multiplicity
        baseline_test.append({
            "hit": int(winning_ticket_multiplicity > 0),
            # Each matching 100-yen ticket receives the full per-ticket payout.
            "payout_yen": payout * winning_ticket_multiplicity,
        })

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_chronological_split": True,
        "whole_calendar_dates_only": True,
        "weight_selected_on_train_only": True,
        "selected_weight_frozen_before_test": True,
        "matched_baseline_same_race_keys": True,
        "outcome_labels_match": True,
        "baseline_has_six_ticket_slots": True,
        "baseline_duplicate_winning_slot_races_counted": True,
        "baseline_duplicate_winning_slot_races": baseline_duplicate_winning_slot_races,
        "baseline_winning_ticket_slots": baseline_winning_ticket_slots,
        "train_dates": train_dates, "test_dates": test_dates,
        "selected_weight": selected,
        "train_metrics_by_weight": train_metrics,
        "selected_train": train_metrics[str(selected)],
        "test": metric(adaptive_test),
        "baseline_test": metric(baseline_test),
        "test_roi_delta_vs_baseline_points": round(
            metric(adaptive_test)["roi_percent"]-metric(baseline_test)["roi_percent"], 2),
        "candidate_races": len(reference),
        "test_races": len(test_keys),
        "caveat": "Short historical window; hypothetical six tickets x 100 yen; no production changes."
    }
    fields = ["date","stadium_number","race_number","selected_weight","adaptive_hit","baseline_hit","baseline_winning_ticket_multiplicity","payout_yen"]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for k in test_keys:
            r=by_weight[selected][k]; b=base[k]
            actual=b["winning_combination"]
            w.writerow({"date":k[0],"stadium_number":k[1],"race_number":k[2],
                        "selected_weight":selected,"adaptive_hit":int(r["combo_hit"]),
                        "baseline_hit":int(actual in set(
                            [x for x in b["main_candidates"].split(";") if x] +
                            [x for x in b["backup_candidates"].split(";") if x])),
                        "baseline_winning_ticket_multiplicity":(
                            [x for x in b["main_candidates"].split(";") if x] +
                            [x for x in b["backup_candidates"].split(";") if x]
                        ).count(actual),
                        "payout_yen":int(float(b["payout_yen"]))})
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
