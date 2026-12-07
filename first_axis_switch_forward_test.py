import csv
import json
import os
from datetime import datetime
from itertools import permutations

DATA_DIR = "data"
PREDICTION_FILE = os.path.join(DATA_DIR, "predictions.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
AUDIT_FILE = os.path.join(DATA_DIR, "first_axis_switch_forward_audit.csv")
START_DATE = "2026-12-08"
POLICY_NAME = "non_lane1_gap_1_exact_runner_up_v2_frozen_20261208"
STAKE_PER_TICKET = 100
TICKETS = 6

FIELDS = [
    "policy_name", "date", "stadium_number", "race_number", "generated_at",
    "closed_at", "axis_lane", "runner_up_lane", "score_gap", "switch_trigger",
    "winning_combination", "payout_yen", "current_candidates",
    "policy_candidates", "current_hit", "policy_hit",
    "current_return_yen", "policy_return_yen",
]


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def valid_combo(value):
    parts = str(value or "").strip().split("-")
    return (len(parts) == 3 and len(set(parts)) == 3
            and all(x in {str(i) for i in range(1, 7)} for x in parts))


def get_scores(details):
    scores = {str(i): 0.0 for i in range(1, 7)}
    for metric in details.values():
        points = metric.get("points") if isinstance(metric, dict) else None
        if not isinstance(points, dict):
            continue
        for lane, value in points.items():
            if str(lane) in scores:
                try:
                    scores[str(lane)] += float(value or 0)
                except (TypeError, ValueError):
                    pass
    return scores


def rank_combinations(scores):
    top = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = []
    for a, b, c in permutations(top, 3):
        combos.append((scores[a] * 3 + scores[b] * 2 + scores[c], a, b, c))
    return sorted(combos, key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))


def build_tickets(combos, axis):
    # Existing live algorithm when axis is the highest-scored boat.
    # Counterfactual: force the chosen runner-up as the main axis, then
    # fill backup with the highest-ranked combinations from other axes.
    main = combos[:3] if combos[0][1] == axis else [x for x in combos if x[1] == axis][:3]
    main_set = {f"{a}-{b}-{c}" for _, a, b, c in main}
    backup = []
    for _, a, b, c in combos:
        combo = f"{a}-{b}-{c}"
        if a == axis or combo in main_set:
            continue
        backup.append(combo)
        if len(backup) == 3:
            break
    main_text = [f"{a}-{b}-{c}" for _, a, b, c in main]
    if len(main_text) != 3 or len(backup) != 3:
        return None
    return main_text + backup


def report(rows, label, hit_key, return_key):
    n = len(rows)
    hits = sum(int(r[hit_key]) for r in rows)
    returned = sum(int(r[return_key]) for r in rows)
    stake = n * TICKETS * STAKE_PER_TICKET
    roi = returned / stake * 100 if stake else 0.0
    print(f"{label}: {n}R / {hits}的中 / 払戻{returned:,}円 / "
          f"投資{stake:,}円 / 損益{returned-stake:+,}円 / 仮想回収率{roi:.1f}%")


def paired_date_cluster_bootstrap(rows, iterations=20000):
    """Paired ROI-delta bootstrap resampling whole race dates, not individual races."""
    import random

    by_date = {}
    for row in rows:
        delta = (int(row["policy_return_yen"]) - int(row["current_return_yen"])) / (TICKETS * STAKE_PER_TICKET) * 100
        by_date.setdefault(row["date"], []).append(delta)
    dates = sorted(by_date)
    values = [value for day in dates for value in by_date[day]]
    mean_delta = sum(values) / len(values) if values else 0.0
    result = {
        "bootstrap_unit": "date_cluster",
        "cluster_count": len(dates),
        "mean_roi_delta_pp": round(mean_delta, 2),
        "ci95_pp": None,
        "iterations": iterations if len(dates) >= 2 else 0,
    }
    if len(dates) < 2:
        result["ci_note"] = "At least two independent dates are required."
        return result
    rng = random.Random(20261206)
    n_dates = len(dates)
    estimates = []
    for _ in range(iterations):
        sampled_dates = [dates[rng.randrange(n_dates)] for _ in range(n_dates)]
        sampled = [value for day in sampled_dates for value in by_date[day]]
        estimates.append(sum(sampled) / len(sampled))
    estimates.sort()
    result["ci95_pp"] = [
        round(estimates[int(iterations * 0.025)], 2),
        round(estimates[min(iterations - 1, int(iterations * 0.975))], 2),
    ]
    return result


def main():
    predictions = read_csv(PREDICTION_FILE)
    results = read_csv(RESULT_FILE)
    result_map = {key(r): r for r in results if r.get("winning_combination")}
    audit = []
    skipped = {"no_result": 0, "time": 0, "details": 0, "baseline": 0, "invalid": 0}

    for p in predictions:
        if str(p.get("date", "")) < START_DATE:
            continue
        result = result_map.get(key(p))
        if not result:
            skipped["no_result"] += 1
            continue
        try:
            generated = datetime.strptime(p.get("generated_at", ""), "%Y-%m-%d %H:%M:%S")
            closed = datetime.strptime(p.get("closed_at", ""), "%Y-%m-%d %H:%M:%S")
        except (TypeError, ValueError):
            skipped["time"] += 1
            continue
        if generated >= closed:
            skipped["time"] += 1
            continue
        try:
            details = json.loads(p.get("evaluation_details") or "{}")
        except (json.JSONDecodeError, TypeError):
            skipped["details"] += 1
            continue
        if not isinstance(details, dict) or not details:
            skipped["details"] += 1
            continue

        scores = get_scores(details)
        ranked_lanes = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))
        current_axis = (p.get("main_candidates") or "").split(";")[0].split("-")[0]
        if current_axis not in scores or current_axis != ranked_lanes[0]:
            skipped["baseline"] += 1
            continue
        runner = ranked_lanes[1]
        gap = scores[current_axis] - scores[runner]
        combos = rank_combinations(scores)
        current = [x.strip() for x in
                   ((p.get("main_candidates") or "") + ";" +
                    (p.get("backup_candidates") or "")).split(";") if x.strip()]
        reproduced = build_tickets(combos, current_axis)
        if not reproduced or set(reproduced) != set(current):
            skipped["baseline"] += 1
            continue

        winner = result.get("winning_combination", "")
        if not valid_combo(winner):
            skipped["invalid"] += 1
            continue
        payout = int(float(result.get("payout_yen") or 0))
        trigger = current_axis != "1" and 1 <= gap < 2
        policy_tickets = build_tickets(combos, runner) if trigger else current
        if not policy_tickets:
            skipped["baseline"] += 1
            continue
        current_hit = int(winner in current)
        policy_hit = int(winner in policy_tickets)
        audit.append({
            "policy_name": POLICY_NAME,
            "date": p.get("date", ""),
            "stadium_number": p.get("stadium_number", ""),
            "race_number": p.get("race_number", ""),
            "generated_at": p.get("generated_at", ""),
            "closed_at": p.get("closed_at", ""),
            "axis_lane": current_axis,
            "runner_up_lane": runner,
            "score_gap": round(gap, 2),
            "switch_trigger": int(trigger),
            "winning_combination": winner,
            "payout_yen": payout,
            "current_candidates": ";".join(current),
            "policy_candidates": ";".join(policy_tickets),
            "current_hit": current_hit,
            "policy_hit": policy_hit,
            "current_return_yen": payout if current_hit else 0,
            "policy_return_yen": payout if policy_hit else 0,
        })

    audit.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(AUDIT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(audit)

    print("===== 固定条件・前向き検証 =====")
    print(f"方針: {POLICY_NAME} / 開始日: {START_DATE}")
    print(f"結果照合済み: {len(audit)}R / 未結果: {skipped['no_result']}R / "
          f"時刻除外: {skipped['time']}R / 詳細不備: {skipped['details']}R / "
          f"現行買い目再現不可: {skipped['baseline']}R / 結果不正: {skipped['invalid']}R")
    report(audit, "現行方式", "current_hit", "current_return_yen")
    report(audit, "固定切替方式", "policy_hit", "policy_return_yen")
    print("日付クラスター・ペアブートストラップ:", json.dumps(
        paired_date_cluster_bootstrap(audit), ensure_ascii=False
    ))
    triggered = [r for r in audit if int(r["switch_trigger"])]
    report(triggered, "切替対象・現行", "current_hit", "current_return_yen")
    report(triggered, "切替対象・固定切替", "policy_hit", "policy_return_yen")
    print(f"保存先: {AUDIT_FILE}")
    print("結果は予想保存時点の情報だけで買い目を再構成。実投票ではなく仮想検証。")


if __name__ == "__main__":
    main()
