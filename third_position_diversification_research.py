#!/usr/bin/env python3
"""Research-only test of third-place ticket diversity; never changes live picks."""
import csv
import json
import os
from datetime import datetime
from itertools import permutations

DATA = "data"
PRED = os.path.join(DATA, "predictions.csv")
RESULT = os.path.join(DATA, "race_results.csv")
OUT = os.path.join(DATA, "third_position_diversification_audit.csv")
START_DATE = "2026-12-01"

def read(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def key(r):
    return (r.get("date", ""), str(r.get("stadium_number", "")), str(r.get("race_number", "")))

def winner_parts(value):
    p = str(value or "").split("-")
    return p if len(p) == 3 and len(set(p)) == 3 and all(x in "123456" for x in p) else None

def rank_pool(details):
    scores = {str(i): 0.0 for i in range(1, 7)}
    for metric in details.values():
        for lane, points in (metric.get("points") or {}).items():
            if str(lane) in scores:
                scores[str(lane)] += float(points or 0)
    return scores

def ranked_combos(scores, pool):
    rows = []
    for a, b, c in permutations(pool, 3):
        rows.append((scores[a] * 3 + scores[b] * 2 + scores[c], a, b, c))
    return sorted(rows, key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))

def diverse_axis(rows, axis):
    candidates = [r for r in rows if r[1] == axis]
    # Choose the highest-scoring ordering for each possible third-place boat.
    chosen = {}
    for r in candidates:
        chosen.setdefault(r[3], r)
    return sorted(chosen.values(), key=lambda x: (-x[0], int(x[2]), int(x[3])))[:3]

def metrics(rows, actual):
    combos = [f"{a}-{b}-{c}" for _, a, b, c in rows]
    return {
        "hit": int("-".join(actual) in combos),
        "first": int(any(x[1] == actual[0] for x in rows)),
        "second": int(any(x[2] == actual[1] for x in rows)),
        "third": int(any(x[3] == actual[2] for x in rows)),
        "all_positions": int(
            any(x[1] == actual[0] for x in rows)
            and any(x[2] == actual[1] for x in rows)
            and any(x[3] == actual[2] for x in rows)
        ),
    }

def main():
    predictions = read(PRED)
    result_map = {key(r): r for r in read(RESULT) if r.get("winning_combination")}
    records = []
    for p in predictions:
        k = key(p)
        if k[0] < START_DATE or k not in result_map:
            continue
        try:
            generated = datetime.strptime(p["generated_at"], "%Y-%m-%d %H:%M:%S")
            closed = datetime.strptime(p["closed_at"], "%Y-%m-%d %H:%M:%S")
            details = json.loads(p.get("evaluation_details") or "{}")
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            continue
        if generated >= closed or not isinstance(details, dict):
            continue
        actual = winner_parts(result_map[k].get("winning_combination"))
        if not actual:
            continue
        scores = rank_pool(details)
        pool = sorted(scores, key=lambda x: (-scores[x], int(x)))[:4]
        rows = ranked_combos(scores, pool)
        main = rows[:3]
        main_axis = main[0][1]
        main_set = {f"{a}-{b}-{c}" for _, a, b, c in main}
        backup_candidates = [
            r for r in rows
            if r[1] != main_axis and f"{r[1]}-{r[2]}-{r[3]}" not in main_set
        ]
        if len(backup_candidates) < 3:
            continue
        baseline = main + backup_candidates[:3]

        # Keep the live main three unchanged. Diversify only the backup three:
        # prefer distinct third-place boats, then fill any remaining slots by score.
        alternative_backup = []
        used_thirds = set()
        for r in backup_candidates:
            if r[3] not in used_thirds:
                alternative_backup.append(r)
                used_thirds.add(r[3])
            if len(alternative_backup) == 3:
                break
        if len(alternative_backup) < 3:
            for r in backup_candidates:
                if r not in alternative_backup:
                    alternative_backup.append(r)
                if len(alternative_backup) == 3:
                    break
        alternative = main + alternative_backup
        # Experimental longshot policy: keep the main three, allocate two
        # backups to the best alternate axis and one to a third distinct axis.
        alternate_axis = backup_candidates[0][1]
        third_axis_candidate = next(
            (r for r in backup_candidates if r[1] != alternate_axis),
            None,
        )
        third_axis_policy = (
            main
            + [r for r in backup_candidates if r[1] == alternate_axis][:2]
            + ([third_axis_candidate] if third_axis_candidate else [])
        )
        if len(baseline) != 6 or len(alternative) != 6 or len(third_axis_policy) != 6:
            continue
        payout = int(float(result_map[k].get("payout_yen") or 0))
        for name, tickets in (("baseline", baseline), ("third_diverse", alternative),
                              ("third_axis_backup", third_axis_policy)):
            m = metrics(tickets, actual)
            records.append({
                "date": k[0], "stadium_number": k[1], "race_number": k[2],
                "policy": name, "winning_combination": "-".join(actual),
                "payout_yen": payout, "tickets": ";".join(f"{a}-{b}-{c}" for _,a,b,c in tickets),
                "hit": m["hit"], "return_yen": payout if m["hit"] else 0,
                "first_position_covered": m["first"], "second_position_covered": m["second"],
                "third_position_covered": m["third"], "all_positions_covered": m["all_positions"],
                "prediction_before_deadline": 1,
            })
    os.makedirs(DATA, exist_ok=True)
    fields = list(records[0]) if records else [
        "date","stadium_number","race_number","policy","winning_combination","payout_yen",
        "tickets","hit","return_yen","first_position_covered","second_position_covered",
        "third_position_covered","all_positions_covered","prediction_before_deadline"
    ]
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(records)
    print("===== 3着位置分散テスト（研究専用・本番予想は変更なし） =====")
    for name in ("baseline", "third_diverse", "third_axis_backup"):
        group = [r for r in records if r["policy"] == name]
        n = len(group)
        if not n:
            print(f"{name}: データなし"); continue
        hit = sum(r["hit"] for r in group); ret = sum(r["return_yen"] for r in group)
        print(f"{name}: {n}レース / 的中{hit} ({hit/n*100:.1f}%) / 払戻{ret}円 / "
              f"仮想投資{n*600}円 / 回収率{ret/(n*600)*100:.1f}%")
        for col, label in (("first_position_covered","1着位置"),("second_position_covered","2着位置"),
                           ("third_position_covered","3着位置"),("all_positions_covered","全着順位置")):
            v = sum(r[col] for r in group)
            print(f"  {label}カバー: {v}/{n} ({v/n*100:.1f}%)")
    print(f"保存先: {OUT}")
    print("注意: 研究用の代替6点。ROIは仮想値で、未検証のため本番採用しない。")

if __name__ == "__main__":
    main()
