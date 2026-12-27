#!/usr/bin/env python3
"""Research-only second/third-ordering evaluation; requires exact-input provenance."""
import csv
import json
import random
from datetime import datetime, timezone, timedelta
from collections import defaultdict
from pathlib import Path

SHADOW = Path("data/second_third_ordering_live_shadow.csv")
RESULTS = Path("data/race_results.csv")
OUT = Path("data/second_third_ordering_evaluation.json")
AUDIT = Path("data/second_third_ordering_provenance_audit.json")
LAMBDAS = (0.0, 0.10, 0.25, 0.50)
PRIMARY = 0.25
STAKE = 600
BOOTSTRAPS = 2000
SEED = 20261225
JST = timezone(timedelta(hours=9))


def parse_timestamp(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=JST)
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def metrics(rows, prefix):
    n = len(rows)
    hits = sum(x[f"{prefix}_hit"] for x in rows)
    backup_hits = sum(x[f"{prefix}_backup_hit"] for x in rows)
    ret = sum(x[f"{prefix}_return"] for x in rows)
    stake = STAKE * n
    return {
        "races": n, "hits": hits, "hit_rate": hits / n if n else 0.0,
        "main_hits": hits - backup_hits,
        "main_hit_rate": (hits - backup_hits) / n if n else 0.0,
        "backup_hits": backup_hits,
        "backup_hit_rate": backup_hits / n if n else 0.0,
        "return_yen": ret, "stake_yen": stake,
        "gross_roi": ret / stake if stake else 0.0,
        "profit_yen": ret - stake,
        "payout_10000_plus_hits": sum(x[f"{prefix}_payout"] >= 10000 for x in rows),
    }


def diff_metrics(rows, left, right):
    a, b = metrics(rows, left), metrics(rows, right)
    return {
        "hit_rate_pp": (a["hit_rate"] - b["hit_rate"]) * 100,
        "main_hit_rate_pp": (a["main_hit_rate"] - b["main_hit_rate"]) * 100,
        "backup_hit_rate_pp": (a["backup_hit_rate"] - b["backup_hit_rate"]) * 100,
        "gross_roi_pp": (a["gross_roi"] - b["gross_roi"]) * 100,
        "profit_yen": a["profit_yen"] - b["profit_yen"],
        "return_yen": a["return_yen"] - b["return_yen"],
    }


def evaluate_arm(row, winner, payout, lam):
    probs = json.loads(row["probabilities_json"])
    axis = row["axis_lane"]
    main = row["replayed_main_candidates"].split(";")
    baseline_backup = row["replayed_backup_candidates"].split(";")
    candidates = []
    for ticket, p in probs.items():
        a, b, c = ticket.split("-")
        if a == axis:
            continue
        score = p + lam * probs[f"{a}-{c}-{b}"]
        candidates.append((score, p, ticket))
    candidates.sort(key=lambda x: (-x[0], -x[1], x[2]))
    backup = [x[2] for x in candidates[:3]]
    if len(backup) != 3 or len(set(main + backup)) != 6 or set(main) & set(backup):
        raise ValueError(f"invalid six-ticket set: {row['date']} {row['stadium_number']}R{row['race_number']}")
    all_tickets = main + backup
    hit = winner in all_tickets
    backup_hit = winner in backup
    return {
        "hit": hit, "backup_hit": backup_hit,
        "return": payout if hit else 0,
        "payout": payout if hit else 0,
        "backup": backup,
        "baseline_backup": baseline_backup,
    }


def paired_bootstrap(rows, left, right, seed):
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)
    dates = sorted(by_date)
    if len(dates) < 2:
        return {"dates": len(dates), "replicates": 0}
    rng = random.Random(seed)
    hit_diffs, roi_diffs = [], []
    for _ in range(BOOTSTRAPS):
        sample_dates = [rng.choice(dates) for _ in dates]
        sample = [race for d in sample_dates for race in by_date[d]]
        a, b = metrics(sample, left), metrics(sample, right)
        hit_diffs.append((a["hit_rate"] - b["hit_rate"]) * 100)
        roi_diffs.append((a["gross_roi"] - b["gross_roi"]) * 100)
    def ci(values):
        values.sort()
        return [values[int(0.025 * (len(values)-1))], values[int(0.975 * (len(values)-1))]]
    return {"dates": len(dates), "replicates": BOOTSTRAPS,
            "hit_rate_pp_95ci": ci(hit_diffs), "gross_roi_pp_95ci": ci(roi_diffs)}


def main():
    if not AUDIT.exists():
        raise SystemExit("Missing exact-input provenance audit; refusing to evaluate.")
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if (audit.get("parity_failure_count") != 0 or
            audit.get("full_pick_parity_count") != audit.get("exact_input_replay_rows") or
            audit.get("max_probability_mass_error", 1.0) >= 1e-8 or
            not audit.get("exact_input_replay_rows")):
        raise SystemExit("Exact-input provenance audit failed; refusing to evaluate.")
    shadow = read_csv(SHADOW)
    results = read_csv(RESULTS)
    result_map = {
        (r["date"], r["stadium_number"], r["race_number"]): r
        for r in results if r.get("winning_combination")
    }
    joined = []
    for r in shadow:
        parity_fields = (
            "main_pick_parity", "backup_pick_parity", "axis_parity",
            "top1_probability_parity", "six_ticket_probability_parity",
            "course_known_count_parity",
        )
        if any(r.get(f) != "True" for f in parity_fields):
            continue
        try:
            lag = float(r.get("race_snapshot_lag_seconds") or -1)
        except ValueError:
            continue
        if lag < 0 or lag > 300:
            continue
        snapshot_at = parse_timestamp(r.get("race_snapshot_captured_at"))
        closed_at = parse_timestamp(r.get("closed_at"))
        if snapshot_at is None or closed_at is None or snapshot_at >= closed_at:
            continue
        probs = json.loads(r["probabilities_json"])
        if len(probs) != 120 or abs(sum(probs.values()) - 1.0) >= 1e-8:
            continue
        key = (r["date"], r["stadium_number"], r["race_number"])
        result = result_map.get(key)
        if not result:
            continue
        winner = result["winning_combination"]
        try:
            payout = int(float(result.get("payout_yen") or 0))
        except ValueError:
            continue
        joined.append((r, winner, payout))

    dates = sorted({r["date"] for r, _, _ in joined})
    if not joined or len(dates) < 5:
        report = {
            "research_only": True,
            "live_predictions_unchanged": True,
            "status": "insufficient_sample",
            "eligibility": {
                "exact_provenance_rows": len(shadow),
                "settled_valid_joined_rows": len(joined),
                "settled_dates": dates,
                "minimum_settled_dates_required": 5,
                "excluded_invalid_or_unsettled": len(shadow) - len(joined),
                "provenance_audit": audit,
            },
            "decision": "wait_for_more_settled_dates_no_adoption",
            "notes": [
                "No performance comparison is reported until at least five settled dates are available.",
                "Exact-input provenance checks are still performed before this eligibility gate.",
                "Live prediction logic and ticket selection are unchanged.",
            ],
        }
        OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False))
        return
    split_index = max(1, min(len(dates)-1, int(len(dates) * 0.60)))
    train_dates = set(dates[:split_index])
    holdout_dates = set(dates[split_index:])

    enriched = []
    for r, winner, payout in joined:
        row = {"date": r["date"]}
        for lam in LAMBDAS:
            arm = evaluate_arm(r, winner, payout, lam)
            tag = f"l{str(lam).replace('.', '_')}"
            for key in ("hit", "backup_hit", "return", "payout"):
                row[f"{tag}_{key}"] = arm[key]
        enriched.append(row)

    def arm_name(lam):
        return f"l{str(lam).replace('.', '_')}"

    def summarize(subset):
        out = {}
        for lam in LAMBDAS:
            tag = arm_name(lam)
            out[str(lam)] = metrics(subset, tag)
        out["primary_vs_baseline"] = diff_metrics(subset, arm_name(PRIMARY), arm_name(0.0))
        return out

    # Date-level paired outcome counts for primary vs baseline.
    daily = defaultdict(lambda: {"primary_better": 0, "baseline_better": 0, "tie": 0})
    for d in dates:
        group = [x for x in enriched if x["date"] == d]
        a = metrics(group, arm_name(PRIMARY))
        b = metrics(group, arm_name(0.0))
        if a["hits"] > b["hits"]:
            daily[d]["primary_better"] += 1
        elif a["hits"] < b["hits"]:
            daily[d]["baseline_better"] += 1
        else:
            daily[d]["tie"] += 1

    date_level_metrics = {}
    leave_one_date_out = {}
    for d in dates:
        day_rows = [x for x in enriched if x["date"] == d]
        day_base = metrics(day_rows, arm_name(0.0))
        day_primary = metrics(day_rows, arm_name(PRIMARY))
        date_level_metrics[d] = {
            "races": len(day_rows),
            "baseline": day_base,
            "primary": day_primary,
            "primary_minus_baseline": diff_metrics(day_rows, arm_name(PRIMARY), arm_name(0.0)),
        }
        remaining = [x for x in enriched if x["date"] != d]
        leave_one_date_out[d] = {
            "omitted_date": d,
            "remaining_dates": sorted({x["date"] for x in remaining}),
            "remaining": summarize(remaining),
        }

    report = {
        "research_only": True, "live_predictions_unchanged": True,
        "eligibility": {
            "exact_provenance_rows": len(shadow), "settled_valid_joined_rows": len(joined),
            "provenance_audit": audit,
            "dates": dates, "excluded_invalid_or_unsettled": len(shadow) - len(joined),
            "split": {"train_dates": sorted(train_dates), "holdout_dates": sorted(holdout_dates)},
        },
        "all_period": summarize(enriched),
        "train_period": summarize([x for x in enriched if x["date"] in train_dates]),
        "holdout_period": summarize([x for x in enriched if x["date"] in holdout_dates]),
        "date_hit_comparison": dict(daily),
        "date_level_metrics": date_level_metrics,
        "leave_one_date_out_primary_vs_baseline": leave_one_date_out,
        "primary_vs_baseline_date_cluster_bootstrap_all": paired_bootstrap(
            enriched, arm_name(PRIMARY), arm_name(0.0), SEED),
        "primary_vs_baseline_date_cluster_bootstrap_holdout": paired_bootstrap(
            [x for x in enriched if x["date"] in holdout_dates],
            arm_name(PRIMARY), arm_name(0.0), SEED + 1),
        "decision": "research_only_no_adoption",
        "notes": [
            "First axis and exact main three tickets are frozen.",
            "Only three backup tickets are reranked.",
            "Primary lambda=0.25 was fixed before evaluation; other lambdas are sensitivity only.",
            "Gross ROI uses official trifecta payout for six tickets at 600 yen per race; ticket-specific returned-lane refunds are not represented in the source result CSV.",
            "Invalid/refund/no-result races without a winning combination are excluded and counted separately.",
        ],
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
