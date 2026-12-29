#!/usr/bin/env python3
"""Research-only frozen-ticket backtest for inferred entry-course distributions.

Reconstructs the pairwise model from the latest complete six-boat snapshot within
five minutes of the saved shadow prediction. Candidate course probabilities use
strictly prior-date racer history only. No live prediction code is changed.
"""
import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from itertools import permutations
from pathlib import Path

from trifecta_live_model import CONTINUOUS, DEFAULTS, LANES, load_model

SNAPSHOTS = Path("data/racer_snapshot_history.csv")
HISTORY = Path("data/racer_history.csv")
PREDICTIONS = Path("data/predictions_probability_shadow.csv")
RESULTS = Path("data/results_probability_shadow.csv")
OUT_JSON = Path("data/entry_course_trifecta_shadow.json")
OUT_CSV = Path("data/entry_course_trifecta_shadow_predictions.csv")
SHRINK_STRENGTH = 8.0
ALPHA = 0.5
CHANGE_PRIOR_STRENGTH = 10.0
CHANGE_ALPHA = 1.0
CHANGE_BETA = 9.0
MAX_SNAPSHOT_DELTA_MINUTES = 5.0


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dt(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
            try:
                return datetime.strptime(str(value), fmt)
            except ValueError:
                pass
    return None

def snapshot_match_delta_minutes(captured_at, generated_at):
    """Return minutes before prediction; reject post-prediction snapshots."""
    stamp = dt(captured_at)
    generated = dt(generated_at)
    if not stamp or not generated:
        return None
    delta = (generated - stamp).total_seconds() / 60
    return delta if 0 <= delta <= MAX_SNAPSHOT_DELTA_MINUTES else None


def lane(value):
    try:
        n = int(float(value))
        return n if 1 <= n <= 6 else None
    except (TypeError, ValueError):
        return None


def valid_observations(rows, before_date):
    out = []
    for row in rows:
        date = str(row.get("date", "")).strip()
        racer = str(row.get("racer_number", "")).strip()
        venue = str(row.get("stadium_number", "")).strip()
        entry = lane(row.get("entry_number"))
        course = lane(row.get("course_number"))
        if date and date < before_date and racer and venue and entry and course:
            out.append({"date": date, "racer": racer, "venue": venue,
                        "entry": entry, "course": course,
                        "changed": int(entry != course)})
    return out


def norm_changed(counts, entry):
    vals = [(float(counts[i]) + ALPHA if i + 1 != entry else 0.0) for i in range(6)]
    total = sum(vals)
    if total <= 0:
        vals = [1.0 if i + 1 != entry else 0.0 for i in range(6)]
        total = sum(vals)
    return [x / total for x in vals]


def empty_history_index():
    return {"entry_change": defaultdict(lambda: [0, 0]),
            "racer_entry_change": defaultdict(lambda: [0, 0]),
            "venue_entry_dest": defaultdict(lambda: [0] * 6),
            "entry_dest": defaultdict(lambda: [0] * 6),
            "racer_dest": defaultdict(lambda: [0] * 6)}


def add_history_row(index, row):
    entry, course = row["entry"], row["course"]
    changed = row["changed"]
    index["entry_change"][entry][0] += changed
    index["entry_change"][entry][1] += 1
    index["racer_entry_change"][(row["racer"], entry)][0] += changed
    index["racer_entry_change"][(row["racer"], entry)][1] += 1
    if changed:
        index["venue_entry_dest"][(row["venue"], entry)][course - 1] += 1
        index["entry_dest"][entry][course - 1] += 1
        index["racer_dest"][row["racer"]][course - 1] += 1


def build_history_index(rows, before_date):
    index = empty_history_index()
    for row in rows:
        if str(row.get("date", "")).strip() >= before_date:
            continue
        racer = str(row.get("racer_number", "")).strip()
        venue = str(row.get("stadium_number", "")).strip()
        entry, course = lane(row.get("entry_number")), lane(row.get("course_number"))
        if not racer or not venue or not entry or not course:
            continue
        add_history_row(index, {"racer": racer, "venue": venue,
                                "entry": entry, "course": course,
                                "changed": int(entry != course)})
    return index


def infer_course_distributions_from_index(index, racer, venue, entry):
    lane_change, lane_total = index["entry_change"][entry]
    p_lane_change = (lane_change + CHANGE_ALPHA) / (lane_total + CHANGE_ALPHA + CHANGE_BETA)
    racer_change, racer_total = index["racer_entry_change"][(racer, entry)]
    p_racer_change = (racer_change + CHANGE_PRIOR_STRENGTH * p_lane_change) / (racer_total + CHANGE_PRIOR_STRENGTH)

    venue_counts = index["venue_entry_dest"][(venue, entry)]
    if sum(venue_counts) == 0:
        venue_counts = index["entry_dest"][entry]
    base = norm_changed(venue_counts, entry)
    racer_global = index["racer_dest"][racer]
    n_global = sum(racer_global)
    racer_dest = [(racer_global[i] + SHRINK_STRENGTH * base[i]) /
                  (n_global + SHRINK_STRENGTH) for i in range(6)]
    racer_dest = norm_changed([x * 100000 for x in racer_dest], entry)

    def mix(p_change, conditional):
        probs = [p_change * conditional[i] for i in range(6)]
        probs[entry - 1] += 1.0 - p_change
        total = sum(probs)
        return [x / total for x in probs]

    return {
        "venue_only": mix(p_lane_change, base),
        "racer_change_only": mix(p_racer_change, base),
        "racer_destination_only": mix(p_lane_change, racer_dest),
        "candidate": mix(p_racer_change, racer_dest),
    }, p_racer_change, n_global


def infer_course_distribution_from_index(index, racer, venue, entry):
    variants, p_change, n_global = infer_course_distributions_from_index(index, racer, venue, entry)
    return variants["candidate"], p_change, n_global

def infer_course_distribution(history, racer, venue, entry):
    """Small convenience wrapper used by unit tests."""
    index = empty_history_index()
    for row in history:
        add_history_row(index, row)
    return infer_course_distribution_from_index(index, racer, venue, entry)

def vector_from_snapshot(row, course_probs, course_known):
    entry = lane(row.get("entry_number"))
    if not entry:
        return None
    raw = {
        "national_win": to_num(row.get("national_win_rate")),
        "local_win": to_num(row.get("local_win_rate")),
        "motor_top2": to_num(row.get("motor_top_2_percent")),
        "avg_st": to_num(row.get("average_start_timing")),
        "exhibition": to_num(row.get("exhibition_time")),
        "age": to_num(row.get("age")),
    }
    if raw["exhibition"] == 0:
        raw["exhibition"] = None
    if raw["avg_st"] is not None and not 0 < raw["avg_st"] <= 1:
        raw["avg_st"] = None
    v = []
    for field in CONTINUOUS:
        value = raw[field]
        v.extend((DEFAULTS[field] if value is None else value, float(value is None)))
    v.extend(float(course_probs[i]) for i in range(6))
    v.extend(float(entry == i + 1) for i in range(6))
    expected_course = sum((i + 1) * course_probs[i] for i in range(6))
    v.append(expected_course - entry if course_known else 0.0)
    v.append(float(not course_known))
    return v


def to_num(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        n = float(value)
        return n if math.isfinite(n) else None
    except (TypeError, ValueError):
        return None


def rank_tickets(vectors, model):
    mean, scale = model["scaler_mean"], model["scaler_scale"]
    coef, intercept = model["coefficient"], float(model["intercept"])
    utilities = {}
    pair_logits = {}
    for i, a in enumerate(LANES):
        for b in LANES[i + 1:]:
            diff = [x - y for x, y in zip(vectors[a], vectors[b])]
            z = intercept + sum(float(w) * ((float(x) - float(mu)) / float(sd))
                                for x, mu, sd, w in zip(diff, mean, scale, coef))
            pair_logits[(a, b)] = z
    for a in LANES:
        comps = [pair_logits[(a, b)] if (a, b) in pair_logits else -pair_logits[(b, a)]
                 for b in LANES if b != a]
        utilities[a] = sum(comps) / len(comps)
    weights = {k: math.exp(max(-30.0, min(30.0, utilities[k]))) for k in LANES}
    probs = {}
    for a, b, c in permutations(LANES, 3):
        total = sum(weights.values())
        p1 = weights[a] / total
        rem = total - weights[a]
        p2 = weights[b] / rem
        p3 = weights[c] / (rem - weights[b])
        probs[f"{a}-{b}-{c}"] = p1 * p2 * p3
    axis = max(LANES, key=lambda x: (utilities[x], -int(x)))
    ranked = sorted(probs, key=lambda x: (-probs[x], x))
    main = [x for x in ranked if x[0] == axis][:3]
    backup = [x for x in ranked if x[0] != axis][:3]
    return main, backup


def score(rows, prefix):
    n = len(rows)
    stake = 600 * n
    hits = 0
    returned = 0
    daily = defaultdict(int)
    for r in rows:
        tickets = set(r[prefix + "_main"] + r[prefix + "_backup"])
        hit = r["winning"] in tickets
        hits += int(hit)
        returned += r["payout"] if hit else 0
        daily[r["date"]] += (r["payout"] if hit else 0) - 600
    cumulative = 0
    peak = 0
    max_dd = 0
    for r in sorted(rows, key=lambda x: (x["date"], x["closed_at"], x["venue"], x["race"])):
        hit = r["winning"] in set(r[prefix + "_main"] + r[prefix + "_backup"])
        cumulative += (r["payout"] if hit else 0) - 600
        peak = max(peak, cumulative)
        max_dd = max(max_dd, peak - cumulative)
    return {
        "races": n, "hits": hits, "hit_rate_percent": round(100 * hits / n, 3) if n else 0,
        "stake_yen": stake, "return_yen": returned,
        "roi_percent": round(100 * returned / stake, 3) if stake else 0,
        "net_yen": returned - stake, "max_drawdown_yen": max_dd,
        "positive_days": sum(v > 0 for v in daily.values()),
        "days": len(daily),
        "top3_return_share_percent": round(100 * sum(sorted(
            [(r["payout"] if r[prefix + "_hit"] else 0) for r in rows], reverse=True)[:3]) /
            returned, 3) if returned else 0,
    }


def main():
    snapshots = read_csv(SNAPSHOTS)
    history_rows = read_csv(HISTORY)
    predictions = read_csv(PREDICTIONS)
    results = read_csv(RESULTS)
    prediction_map = {(r["date"], str(r["stadium_number"]), str(r["race_number"])): r for r in predictions}
    result_map = {(r["date"], str(r["stadium_number"]), str(r["race_number"])): r for r in results}

    groups = defaultdict(list)
    for row in snapshots:
        key = (row.get("date", ""), str(row.get("stadium_number", "")), str(row.get("race_number", "")))
        stamp = dt(row.get("captured_at"))
        deadline = dt(row.get("closed_at"))
        if stamp and deadline and stamp < deadline:
            groups[(key, row.get("captured_at", ""))].append(row)

    by_race = defaultdict(list)
    for (key, captured), rows in groups.items():
        unique = {str(lane(r.get("entry_number"))): r for r in rows if lane(r.get("entry_number"))}
        if len(unique) == 6:
            by_race[key].append((captured, unique))

    model = load_model()
    scored = []
    age_minutes = []
    exact_reproductions = 0
    course_unknown_boats = 0
    imputed_boats = 0
    no_prior_racer_history = 0
    history_indices = {d: build_history_index(history_rows, d) for d in sorted({k[0] for k in prediction_map})}
    for key, pred in prediction_map.items():
        result = result_map.get(key)
        if not result:
            continue
        generated = dt(pred.get("generated_at"))
        if not generated:
            continue
        choices = []
        for captured, boats in by_race.get(key, []):
            delta = snapshot_match_delta_minutes(captured, pred.get("generated_at"))
            if delta is not None:
                choices.append((delta, captured, boats))
        if not choices:
            continue
        delta, captured, boats = min(choices, key=lambda x: x[0])
        age_minutes.append(delta)
        history_index = history_indices[key[0]]
        base_vectors = {}
        variant_vectors = {name: {} for name in ("venue_only", "racer_change_only", "racer_destination_only", "candidate")}
        race_unknown_count = 0
        race_prior_history_count = 0
        for lane_id in LANES:
            row = boats[lane_id]
            entry = lane(row.get("entry_number"))
            course = lane(row.get("course_number"))
            if course:
                dist = [float(i + 1 == course) for i in range(6)]
                known = True
            else:
                dist = [0.0] * 6
                known = False
                course_unknown_boats += 1
                race_unknown_count += 1
            base_vectors[lane_id] = vector_from_snapshot(row, dist, known)
            if known:
                distributions = {name: dist for name in variant_vectors}
            else:
                distributions, p_change, prior_n = infer_course_distributions_from_index(
                    history_index, str(row.get("racer_number", "")), key[1], entry)
                imputed_boats += 1
                if prior_n == 0:
                    no_prior_racer_history += 1
                else:
                    race_prior_history_count += 1
            for name in variant_vectors:
                # Keep the model's missing-course indicator active for imputed values.
                # The probability vector is an expectation, not an observed course.
                variant_vectors[name][lane_id] = vector_from_snapshot(
                    row, distributions[name], course is not None
                )
        if any(v is None for v in base_vectors.values()) or any(
            v is None for vectors in variant_vectors.values() for v in vectors.values()
        ):
            continue
        reconstructed_main, reconstructed_backup = rank_tickets(base_vectors, model)
        ranked_variants = {name: rank_tickets(vectors, model) for name, vectors in variant_vectors.items()}
        cand_main, cand_backup = ranked_variants["candidate"]
        original_main = (pred.get("main_candidates") or "").split(";")
        original_backup = (pred.get("backup_candidates") or "").split(";")
        baseline_reproduced = int(reconstructed_main == original_main and reconstructed_backup == original_backup)
        exact_reproductions += baseline_reproduced
        # Use the actual frozen shadow tickets as baseline, including its partial-course fallback.
        base_main, base_backup = original_main, original_backup
        winning = result.get("winning_combination", "")
        try:
            payout = int(float(result.get("payout_yen", 0)))
        except (TypeError, ValueError):
            continue
        record = {
            "baseline_reproduced": baseline_reproduced,
            "unknown_course_boats": race_unknown_count,
            "imputed_with_prior_history": race_prior_history_count,
            "date": key[0], "venue": key[1], "race": key[2],
            "closed_at": pred.get("closed_at", ""), "captured_at": captured,
            "snapshot_delta_minutes": round(delta, 3),
            "winning": winning, "payout": payout,
            "baseline_main": base_main, "baseline_backup": base_backup,
            "candidate_main": cand_main, "candidate_backup": cand_backup,
            "baseline_hit": int(winning in base_main + base_backup),
            "candidate_hit": int(winning in cand_main + cand_backup),
            "original_shadow_main": original_main,
            "original_shadow_backup": original_backup,
        }
        for name, (main, backup) in ranked_variants.items():
            record[name + "_main"] = main
            record[name + "_backup"] = backup
            record[name + "_hit"] = int(winning in main + backup)
        scored.append(record)

    baseline = score(scored, "baseline")
    candidate = score(scored, "candidate")
    reproduced = [r for r in scored if r["baseline_reproduced"]]
    def paired_transitions(rows):
        return {
            "both_hit": sum(r["baseline_hit"] and r["candidate_hit"] for r in rows),
            "baseline_only_hit": sum(r["baseline_hit"] and not r["candidate_hit"] for r in rows),
            "candidate_only_hit": sum(r["candidate_hit"] and not r["baseline_hit"] for r in rows),
            "neither_hit": sum(not r["baseline_hit"] and not r["candidate_hit"] for r in rows),
        }
    reproduced_baseline = score(reproduced, "baseline")
    reproduced_candidate = score(reproduced, "candidate")
    ablation_metrics = {}
    for name in ("venue_only", "racer_change_only", "racer_destination_only", "candidate"):
        ablation_metrics[name] = {
            "all": score(scored, name),
            "exact_reproduction_subset": score(reproduced, name),
            "paired_hit_transitions_all": {
                "candidate_only": sum(r[name + "_hit"] and not r["baseline_hit"] for r in scored),
                "baseline_only": sum(r["baseline_hit"] and not r[name + "_hit"] for r in scored),
            },
            "paired_hit_transitions_exact": {
                "candidate_only": sum(r[name + "_hit"] and not r["baseline_hit"] for r in reproduced),
                "baseline_only": sum(r["baseline_hit"] and not r[name + "_hit"] for r in reproduced),
            },
        }
    reproduced_no_missing = [r for r in reproduced if r["unknown_course_boats"] == 0]
    reproduced_missing = [r for r in reproduced if r["unknown_course_boats"] > 0]
    def transitions_against_baseline(rows, prefix):
        return {
            "candidate_only": sum(r[prefix + "_hit"] and not r["baseline_hit"] for r in rows),
            "baseline_only": sum(r["baseline_hit"] and not r[prefix + "_hit"] for r in rows),
        }
    for name, metrics in ablation_metrics.items():
        metrics["exact_no_missing_course"] = score(reproduced_no_missing, name)
        metrics["exact_with_missing_course"] = score(reproduced_missing, name)
        metrics["paired_hit_transitions_exact_with_missing"] = transitions_against_baseline(reproduced_missing, name)
        metrics["paired_hit_transitions_exact_no_missing"] = transitions_against_baseline(reproduced_no_missing, name)
        metrics["same_six_tickets_as_full_candidate"] = sum(
            r[name + "_main"] == r["candidate_main"] and r[name + "_backup"] == r["candidate_backup"]
            for r in scored
        )
    by_date = []
    for day in sorted({r["date"] for r in reproduced}):
        subset = [r for r in reproduced if r["date"] == day]
        by_date.append({"date": day, "n": len(subset),
                        "baseline_hits": sum(r["baseline_hit"] for r in subset),
                        "candidate_hits": sum(r["candidate_hit"] for r in subset),
                        "baseline_roi": score(subset, "baseline")["roi_percent"],
                        "candidate_roi": score(subset, "candidate")["roi_percent"]})
    def payout_bucket_metrics(rows, prefix):
        buckets = [
            ("le_2000", 0, 2000),
            ("2001_5000", 2001, 5000),
            ("5001_10000", 5001, 10000),
            ("gt_10000", 10001, float("inf")),
        ]
        out = {}
        for label, low, high in buckets:
            subset = [r for r in rows if low <= r["payout"] <= high]
            hits = sum(r[prefix + "_hit"] for r in subset)
            returned = sum(r["payout"] for r in subset if r[prefix + "_hit"])
            out[label] = {
                "races": len(subset),
                "hits": hits,
                "hit_rate_percent": round(100 * hits / len(subset), 3) if subset else 0,
                "return_yen": returned,
                "roi_percent": round(100 * returned / (600 * len(subset)), 3) if subset else 0,
            }
        high = [r for r in rows if r["payout"] > 10000]
        out["high_payout_summary"] = {
            "races": len(high),
            "hits": sum(r[prefix + "_hit"] for r in high),
            "return_yen": sum(r["payout"] for r in high if r[prefix + "_hit"]),
            "largest_hit_yen": max((r["payout"] for r in high if r[prefix + "_hit"]), default=0),
        }
        return out

    payout_audit = {
        "all_races": {
            "baseline": payout_bucket_metrics(scored, "baseline"),
            "candidate": payout_bucket_metrics(scored, "candidate"),
        },
        "exact_reproduction_subset": {
            "baseline": payout_bucket_metrics(reproduced, "baseline"),
            "candidate": payout_bucket_metrics(reproduced, "candidate"),
        },
        "exact_subset_with_missing_course": {
            "baseline": payout_bucket_metrics(reproduced_missing, "baseline"),
            "candidate": payout_bucket_metrics(reproduced_missing, "candidate"),
        },
    }

    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "method": "Baseline uses the saved frozen probability-shadow tickets, including its existing partial-course fallback. Candidate reranks the same six-boat pre-deadline snapshot after imputing unknown course distributions from strictly prior-date racer history and an entry-change prior.",
        "snapshot_match_window_minutes": MAX_SNAPSHOT_DELTA_MINUTES,
        "matched_settled_races": len(scored),
        "snapshot_delta_minutes_median": round(sorted(age_minutes)[len(age_minutes)//2], 3) if age_minutes else None,
        "baseline": baseline,
        "candidate": candidate,
        "ablation_metrics": ablation_metrics,
        "payout_bucket_audit": payout_audit,
        "paired_hit_transitions_all": paired_transitions(scored),
        "exact_reproduction_subset": {
            "races": len(reproduced),
            "paired_hit_transitions": paired_transitions(reproduced),
            "baseline": reproduced_baseline,
            "candidate": reproduced_candidate,
            "delta_candidate_minus_baseline": {
                "hit_rate_pp": round(reproduced_candidate["hit_rate_percent"] - reproduced_baseline["hit_rate_percent"], 3),
                "roi_pp": round(reproduced_candidate["roi_percent"] - reproduced_baseline["roi_percent"], 3),
                "net_yen": reproduced_candidate["net_yen"] - reproduced_baseline["net_yen"],
                "max_drawdown_yen": reproduced_candidate["max_drawdown_yen"] - reproduced_baseline["max_drawdown_yen"],
            },
            "by_date": by_date,
        },
        "delta_candidate_minus_baseline": {
            "hit_rate_pp": round(candidate["hit_rate_percent"] - baseline["hit_rate_percent"], 3),
            "roi_pp": round(candidate["roi_percent"] - baseline["roi_percent"], 3),
            "net_yen": candidate["net_yen"] - baseline["net_yen"],
            "max_drawdown_yen": candidate["max_drawdown_yen"] - baseline["max_drawdown_yen"],
        },
        "audit": {
            "snapshot_history_rows": len(snapshots),
            "matched_original_predictions_reproduced_exactly": exact_reproductions,
            "baseline_reproduction_rate_percent": round(100 * exact_reproductions / len(scored), 3) if scored else 0,
            "unknown_course_boats": course_unknown_boats,
            "imputed_unknown_course_boats": imputed_boats,
            "imputed_boats_without_prior_racer_change_history": no_prior_racer_history,
            "prior_history_strictly_before_race_date": True,
        },
        "decision": "Research only. Do not deploy unless candidate improves frozen-ticket hit rate and recovery across later dates with adequate snapshot coverage.",
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = ["date", "venue", "race", "closed_at", "captured_at", "snapshot_delta_minutes",
              "winning", "payout", "baseline_reproduced", "unknown_course_boats",
              "imputed_with_prior_history", "baseline_main", "baseline_backup", "candidate_main",
              "candidate_backup", "baseline_hit", "candidate_hit"]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in scored:
            w.writerow({k: ";".join(r[k]) if isinstance(r[k], list) else r[k] for k in fields})
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
