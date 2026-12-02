import csv
import json
import os
from datetime import datetime

DATA_DIR = "data"
PREDICTION_FILE = os.path.join(DATA_DIR, "predictions.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
AUDIT_FILE = os.path.join(DATA_DIR, "strategy_candidate_audit.csv")
START_DATE = "2026-12-01"

FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at", "prediction_before_deadline", "confidence_score",
    "winning_combination", "payout_yen", "current_candidates",
    "current_hit", "current_return_yen", "top4_candidate_pool",
    "winner_all_in_top4", "pool_hit_is_not_ordered_trifecta",
    "first_position_covered", "second_position_covered", "third_position_covered",
    "all_three_positions_covered", "payout_band",
]


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def make_key(row):
    return (
        str(row.get("date", "")),
        str(row.get("stadium_number", "")),
        str(row.get("race_number", "")),
    )


def score_candidate_pool(details):
    """Rank the six lanes by summed evaluation points; this is a pool only."""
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
    return sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]


def parse_winner(value):
    parts = str(value or "").replace(" ", "").split("-")
    if len(parts) != 3 or any(p not in {"1", "2", "3", "4", "5", "6"} for p in parts):
        return None
    if len(set(parts)) != 3:
        return None
    return parts


def main():
    predictions = read_csv(PREDICTION_FILE)
    results = read_csv(RESULT_FILE)
    result_map = {
        make_key(row): row for row in results
        if row.get("winning_combination")
    }

    records = []
    skipped_after_deadline = 0
    skipped_invalid_time = 0
    for prediction in predictions:
        key = make_key(prediction)
        if key[0] < START_DATE:
            continue
        result = result_map.get(key)
        if not result:
            continue

        # Only evaluate predictions generated before betting closed.
        # This prevents late writes or post-race corrections from leaking into the audit.
        try:
            generated_at = datetime.strptime(prediction.get("generated_at", ""), "%Y-%m-%d %H:%M:%S")
            closed_at = datetime.strptime(prediction.get("closed_at", ""), "%Y-%m-%d %H:%M:%S")
        except (TypeError, ValueError):
            skipped_invalid_time += 1
            continue
        if generated_at >= closed_at:
            skipped_after_deadline += 1
            continue

        try:
            details = json.loads(prediction.get("evaluation_details") or "{}")
        except (json.JSONDecodeError, TypeError):
            continue
        if not isinstance(details, dict):
            continue

        pool = score_candidate_pool(details)
        if len(pool) != 4:
            continue
        winner = parse_winner(result.get("winning_combination"))
        if winner is None:
            continue

        current = (
            (prediction.get("main_candidates") or "").split(";")
            + (prediction.get("backup_candidates") or "").split(";")
        )
        current = [x.strip() for x in current if x.strip()]
        payout = int(float(result.get("payout_yen") or 0))
        current_hit = int(result["winning_combination"] in current)
        winner_all_in_pool = int(set(winner).issubset(set(pool)))
        # Position coverage asks whether each actual finisher appears in that
        # exact position in at least one of the six current tickets.
        first_covered = int(any(c.split("-")[0] == winner[0] for c in current if len(c.split("-")) == 3))
        second_covered = int(any(c.split("-")[1] == winner[1] for c in current if len(c.split("-")) == 3))
        third_covered = int(any(c.split("-")[2] == winner[2] for c in current if len(c.split("-")) == 3))
        payout_band = "under_3000" if payout < 3000 else "3000_9999" if payout < 10000 else "10000_plus"

        records.append({
            "date": key[0],
            "stadium_number": key[1],
            "race_number": key[2],
            "closed_at": prediction.get("closed_at", ""),
            "generated_at": prediction.get("generated_at", ""),
            "prediction_before_deadline": 1,
            "confidence_score": prediction.get("confidence_score", ""),
            "winning_combination": result["winning_combination"],
            "payout_yen": payout,
            "current_candidates": ";".join(current),
            "current_hit": current_hit,
            "current_return_yen": payout if current_hit else 0,
            "top4_candidate_pool": ";".join(pool),
            "winner_all_in_top4": winner_all_in_pool,
            "pool_hit_is_not_ordered_trifecta": 1,
            "first_position_covered": first_covered,
            "second_position_covered": second_covered,
            "third_position_covered": third_covered,
            "all_three_positions_covered": int(first_covered and second_covered and third_covered),
            "payout_band": payout_band,
        })

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(AUDIT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)

    count = len(records)
    current_hits = sum(int(r["current_hit"]) for r in records)
    current_return = sum(int(r["current_return_yen"]) for r in records)
    pool_hits = sum(int(r["winner_all_in_top4"]) for r in records)
    first_covered = sum(int(r["first_position_covered"]) for r in records)
    second_covered = sum(int(r["second_position_covered"]) for r in records)
    third_covered = sum(int(r["third_position_covered"]) for r in records)
    all_positions = sum(int(r["all_three_positions_covered"]) for r in records)
    investment = count * 600
    payout_groups = {}
    for row in records:
        group = row["payout_band"]
        bucket = payout_groups.setdefault(group, {"races": 0, "hits": 0, "pool": 0})
        bucket["races"] += 1
        bucket["hits"] += int(row["current_hit"])
        bucket["pool"] += int(row["winner_all_in_top4"])

    print("===== 候補4艇プール監査（研究専用） =====")
    print(f"締切前予想のみの照合レース数: {count}")
    print(f"締切後予想の除外: {skipped_after_deadline}件 / 時刻不正の除外: {skipped_invalid_time}件")
    print(f"現行6点: {current_hits}的中 / 払戻{current_return}円 / "
          f"仮想回収率{current_return / investment * 100:.1f}%"
          if investment else "現行6点: データなし")
    print(f"上位4艇に実際の1〜3着が全て含まれたレース: "
          f"{pool_hits}/{count} ({pool_hits / count * 100:.1f}%)"
          if count else "候補4艇プール: データなし")
    if count:
        print(f"現行6点の着順別カバー: 1着 {first_covered}/{count} ({first_covered/count*100:.1f}%) / "
              f"2着 {second_covered}/{count} ({second_covered/count*100:.1f}%) / "
              f"3着 {third_covered}/{count} ({third_covered/count*100:.1f}%)")
        print(f"実際の1〜3着がそれぞれ対応する着順位置に全て存在: {all_positions}/{count} "
              f"({all_positions/count*100:.1f}%)")
        print("高配当帯別 (レース数 / 6点的中 / 上位4艇内包):")
        for group in ("under_3000", "3000_9999", "10000_plus"):
            bucket = payout_groups.get(group, {"races": 0, "hits": 0, "pool": 0})
            print(f"  {group}: {bucket['races']} / {bucket['hits']} / {bucket['pool']}")
    print("注意: 上位4艇プールは着順を予測せず、三連単の的中・払戻・回収率ではありません。")
    print(f"保存先: {AUDIT_FILE}")


if __name__ == "__main__":
    main()
