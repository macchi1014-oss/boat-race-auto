import csv
import json
import os
from datetime import datetime
from itertools import permutations

DATA_DIR = "data"
PREDICTION_FILE = os.path.join(DATA_DIR, "predictions.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
AUDIT_FILE = os.path.join(DATA_DIR, "first_axis_switch_backtest.csv")
START_DATE = "2026-11-24"
STAKE_PER_TICKET = 100
TICKETS = 6
THRESHOLDS = (2, 3, 5, 8, 10)

FIELDS = [
    "date", "stadium_number", "race_number", "policy_threshold", "axis_lane", "runner_up_lane",
    "score_gap", "switch_trigger", "winning_combination", "payout_yen",
    "current_candidates", "switched_candidates", "current_hit",
    "switched_hit", "current_return_yen", "switched_return_yen",
]


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def make_key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def parse_combo(value):
    parts = str(value or "").strip().split("-")
    if len(parts) != 3 or any(x not in {str(i) for i in range(1, 7)} for x in parts):
        return None
    if len(set(parts)) != 3:
        return None
    return tuple(parts)


def scores_from_details(details):
    scores = {str(i): 0.0 for i in range(1, 7)}
    for metric in details.values():
        if not isinstance(metric, dict):
            continue
        points = metric.get("points") or {}
        if not isinstance(points, dict):
            continue
        for lane, value in points.items():
            lane = str(lane)
            if lane in scores:
                try:
                    scores[lane] += float(value or 0)
                except (TypeError, ValueError):
                    pass
    return scores


def ranked_combinations(scores):
    top_boats = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = []
    for first, second, third in permutations(top_boats, 3):
        total = scores[first] * 3 + scores[second] * 2 + scores[third]
        combos.append((total, first, second, third))
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    return combos


def tickets_for_axis(combos, axis):
    # For the baseline, reproduce main.py exactly: global top 3, then
    # the next 3 ranked combinations whose first-place axis differs.
    # For a counterfactual, take the top 3 combinations on the forced axis,
    # then fill backup with the highest-ranked combinations on other axes.
    if axis == combos[0][1]:
        main = combos[:3]
    else:
        main = [x for x in combos if x[1] == axis][:3]
    main_set = {f"{a}-{b}-{c}" for _, a, b, c in main}
    backup = []
    for _, first, second, third in combos:
        combo = f"{first}-{second}-{third}"
        if first == axis or combo in main_set:
            continue
        backup.append(combo)
        if len(backup) == 3:
            break
    main_text = [f"{a}-{b}-{c}" for _, a, b, c in main]
    if len(main_text) != 3 or len(backup) != 3:
        return None
    return main_text + backup


def stats(rows, label, ticket_field):
    n = len(rows)
    hits = sum(int(r[ticket_field + "_hit"]) for r in rows)
    returned = sum(int(r[ticket_field + "_return_yen"]) for r in rows)
    stake = n * TICKETS * STAKE_PER_TICKET
    profit = returned - stake
    roi = returned / stake * 100 if stake else 0
    hit_rate = hits / n * 100 if n else 0
    print(f"{label}: {n}レース / {hits}的中 ({hit_rate:.1f}%) / "
          f"払戻{returned:,}円 / 投資{stake:,}円 / "
          f"損益{profit:+,}円 / 仮想回収率{roi:.1f}%")


def main():
    predictions = read_csv(PREDICTION_FILE)
    results = read_csv(RESULT_FILE)
    result_map = {make_key(r): r for r in results if r.get("winning_combination")}
    records = []
    skipped_time = 0
    skipped_invalid = 0
    skipped_axis_mismatch = 0

    for p in predictions:
        if str(p.get("date", "")) < START_DATE:
            continue
        result = result_map.get(make_key(p))
        if not result:
            continue
        try:
            generated = datetime.strptime(p.get("generated_at", ""), "%Y-%m-%d %H:%M:%S")
            closed = datetime.strptime(p.get("closed_at", ""), "%Y-%m-%d %H:%M:%S")
        except (TypeError, ValueError):
            skipped_time += 1
            continue
        if generated >= closed:
            skipped_time += 1
            continue
        try:
            details = json.loads(p.get("evaluation_details") or "{}")
        except (json.JSONDecodeError, TypeError):
            skipped_invalid += 1
            continue
        if not isinstance(details, dict):
            skipped_invalid += 1
            continue
        scores = scores_from_details(details)
        ranked_lanes = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))
        current_axis = (p.get("main_candidates") or "").split(";")[0].split("-")[0]
        if current_axis not in scores or current_axis != ranked_lanes[0]:
            skipped_axis_mismatch += 1
            continue
        runner = ranked_lanes[1]
        gap = scores[current_axis] - scores[runner]
        combos = ranked_combinations(scores)
        current = [x.strip() for x in
                   ((p.get("main_candidates") or "") + ";" +
                    (p.get("backup_candidates") or "")).split(";") if x.strip()]
        # Confirm the regenerated baseline matches the actual saved six tickets.
        regenerated_current = tickets_for_axis(combos, current_axis)
        if not regenerated_current or set(regenerated_current) != set(current):
            skipped_axis_mismatch += 1
            continue

        winner = result.get("winning_combination", "")
        if not parse_combo(winner):
            skipped_invalid += 1
            continue
        payout = int(float(result.get("payout_yen") or 0))
        current_hit = int(winner in current)
        rec = {
            "date": p.get("date", ""),
            "stadium_number": p.get("stadium_number", ""),
            "race_number": p.get("race_number", ""),
            "axis_lane": current_axis,
            "runner_up_lane": runner,
            "score_gap": round(gap, 2),
            "switch_trigger": 0,
            "winning_combination": winner,
            "payout_yen": payout,
            "current_candidates": ";".join(current),
            "switched_candidates": "",
            "current_hit": current_hit,
            "switched_hit": current_hit,
            "current_return_yen": payout if current_hit else 0,
            "switched_return_yen": payout if current_hit else 0,
        }
        # Store per-policy alternatives in memory; write one audit row per threshold below.
        rec["_combos"] = combos
        records.append(rec)

    print("===== 1着軸切替・6点買い目の反実仮想比較（研究専用） =====")
    print(f"有効レース: {len(records)} / 時刻不正・締切後除外: {skipped_time} / "
          f"詳細不正: {skipped_invalid} / 軸不一致・再現不能: {skipped_axis_mismatch}")
    base_rows = []
    for rec in records:
        row = dict(rec)
        row.pop("_combos", None)
        base_rows.append(row)
    stats(base_rows, "現行方式（全レース）", "current")

    output = []
    for threshold in THRESHOLDS:
        policy_rows = []
        triggered = []
        for rec in records:
            trigger = rec["axis_lane"] != "1" and 1 <= rec["score_gap"] < threshold
            alternative = tickets_for_axis(rec["_combos"], rec["runner_up_lane"]) if trigger else None
            if trigger and alternative:
                candidates = alternative
            else:
                candidates = rec["current_candidates"].split(";")
            hit = int(rec["winning_combination"] in candidates)
            row = dict(rec)
            row.update({
                "policy_threshold": threshold,
                "switch_trigger": int(trigger and alternative is not None),
                "switched_candidates": ";".join(candidates),
                "switched_hit": hit,
                "switched_return_yen": rec["payout_yen"] if hit else 0,
            })
            row.pop("_combos", None)
            policy_rows.append(row)
            if trigger and alternative:
                triggered.append(row)
        print(f"\\n--- 非1号艇軸かつ 1<=スコア差<{threshold} で次点軸へ切替 ---")
        stats(policy_rows, "切替ポリシー（全レース）", "switched")
        stats(triggered, "切替対象レース・現行6点", "current")
        stats(triggered, "切替対象レース・変更後6点", "switched")
        changed = sum(1 for r in triggered if r["current_candidates"] != r["switched_candidates"])
        print(f"買い目構成が変わった対象レース: {changed}/{len(triggered)}")
        if threshold == 2:
            print("日別チェック（差1・非1号艇軸のみ切替）:")
            by_day = {}
            for row in policy_rows:
                by_day.setdefault(row["date"], []).append(row)
            for day in sorted(by_day):
                day_rows = by_day[day]
                n = len(day_rows)
                base_hit = sum(int(r["current_hit"]) for r in day_rows)
                alt_hit = sum(int(r["switched_hit"]) for r in day_rows)
                base_ret = sum(int(r["current_return_yen"]) for r in day_rows)
                alt_ret = sum(int(r["switched_return_yen"]) for r in day_rows)
                changed = [r for r in day_rows if int(r["switch_trigger"])]
                print(f"  {day}: 全{n}R / 対象{len(changed)}R / "
                      f"全体的中 現行{base_hit}→切替{alt_hit} / "
                      f"全体払戻 現行{base_ret:,}→切替{alt_ret:,}円")
        output.extend(policy_rows)

    with open(AUDIT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(output)
    print(f"保存先: {AUDIT_FILE}")
    print("注意: 6点各100円の仮想比較。現行予想・実際の投票・運用ロジックは変更しません。")


if __name__ == "__main__":
    main()
