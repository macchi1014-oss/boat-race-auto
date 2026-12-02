import csv
import json
import os
from collections import defaultdict
from datetime import datetime

DATA_DIR = "data"
PREDICTION_FILE = os.path.join(DATA_DIR, "predictions.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
AUDIT_FILE = os.path.join(DATA_DIR, "first_axis_reliability_audit.csv")
START_DATE = "2026-11-24"

FIELDS = [
    "date", "stadium_number", "race_number", "generated_at", "closed_at",
    "axis_lane", "runner_up_lane", "axis_score", "runner_up_score",
    "score_gap", "confidence_score", "used_metrics", "exhibition_count",
    "missing_metrics_count", "axis_is_lane1", "winning_first_lane",
    "axis_hit", "runner_up_axis_hit", "winning_combination", "payout_yen",
]


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def parse_winner(value):
    parts = str(value or "").replace(" ", "").split("-")
    if len(parts) != 3 or any(x not in {str(i) for i in range(1, 7)} for x in parts):
        return None
    if len(set(parts)) != 3:
        return None
    return parts


def score_lanes(details):
    scores = {str(i): 0.0 for i in range(1, 7)}
    used = 0
    for metric in details.values():
        if not isinstance(metric, dict):
            continue
        points = metric.get("points") or {}
        if not isinstance(points, dict) or not points:
            continue
        used += 1
        for lane, value in points.items():
            if str(lane) in scores:
                try:
                    scores[str(lane)] += float(value or 0)
                except (TypeError, ValueError):
                    pass
    ranked = sorted(scores, key=lambda x: (-scores[x], int(x)))
    return scores, ranked, used


def band_gap(gap):
    if gap < 5:
        return "0-4.9"
    if gap < 10:
        return "5-9.9"
    if gap < 15:
        return "10-14.9"
    return "15+"


def summarize(records, label, predicate):
    rows = [r for r in records if predicate(r)]
    n = len(rows)
    if not n:
        print(f"{label}: n=0")
        return
    axis_hits = sum(r["axis_hit"] for r in rows)
    runner_hits = sum(r["runner_up_axis_hit"] for r in rows)
    print(f"{label}: n={n}, 現行1着軸 {axis_hits}/{n} ({axis_hits/n*100:.1f}%), "
          f"次点軸 {runner_hits}/{n} ({runner_hits/n*100:.1f}%)")


def main():
    predictions = read_csv(PREDICTION_FILE)
    results = read_csv(RESULT_FILE)
    result_map = {key(r): r for r in results if r.get("winning_combination")}
    rows = []
    excluded_time = 0
    invalid = 0

    for p in predictions:
        if str(p.get("date", "")) < START_DATE:
            continue
        result = result_map.get(key(p))
        if not result:
            continue
        try:
            generated = datetime.strptime(p.get("generated_at", ""), "%Y-%m-%d %H:%M:%S")
            closed = datetime.strptime(p.get("closed_at", ""), "%Y-%m-%d %H:%M:%S")
        except (TypeError, ValueError):
            invalid += 1
            continue
        if generated >= closed:
            excluded_time += 1
            continue
        winner = parse_winner(result.get("winning_combination"))
        if not winner:
            continue
        try:
            details = json.loads(p.get("evaluation_details") or "{}")
        except (json.JSONDecodeError, TypeError):
            continue
        if not isinstance(details, dict):
            continue

        scores, ranked, used = score_lanes(details)
        axis = (p.get("main_candidates") or "").split(";")[0].split("-")[0]
        if axis not in scores:
            continue
        # Confirm the stored ticket's axis agrees with the model's summed metric scores.
        if axis != ranked[0]:
            continue
        runner = ranked[1]
        gap = scores[ranked[0]] - scores[runner]
        try:
            exhibition_count = int(float(p.get("exhibition_count") or 0))
        except (TypeError, ValueError):
            exhibition_count = 0
        missing = [x for x in (p.get("missing_metrics") or "").split(";") if x]
        payout = int(float(result.get("payout_yen") or 0))
        rows.append({
            "date": p.get("date", ""),
            "stadium_number": p.get("stadium_number", ""),
            "race_number": p.get("race_number", ""),
            "generated_at": p.get("generated_at", ""),
            "closed_at": p.get("closed_at", ""),
            "axis_lane": axis,
            "runner_up_lane": runner,
            "axis_score": round(scores[axis], 2),
            "runner_up_score": round(scores[runner], 2),
            "score_gap": round(gap, 2),
            "confidence_score": p.get("confidence_score", ""),
            "used_metrics": used,
            "exhibition_count": exhibition_count,
            "missing_metrics_count": len(missing),
            "axis_is_lane1": int(axis == "1"),
            "winning_first_lane": winner[0],
            "axis_hit": int(axis == winner[0]),
            "runner_up_axis_hit": int(runner == winner[0]),
            "winning_combination": result.get("winning_combination", ""),
            "payout_yen": payout,
        })

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(AUDIT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print("===== 1着軸の信頼度・崩れ条件監査（研究専用） =====")
    print(f"締切前予想と結果の照合: {len(rows)}レース / 締切後除外 {excluded_time} / 時刻不正 {invalid}")
    summarize(rows, "全体", lambda r: True)
    for band in ("0-4.9", "5-9.9", "10-14.9", "15+"):
        summarize(rows, f"スコア差 {band}", lambda r, b=band: band_gap(r["score_gap"]) == b)
    summarize(rows, "1号艇を軸", lambda r: r["axis_is_lane1"] == 1)
    summarize(rows, "1号艇以外を軸", lambda r: r["axis_is_lane1"] == 0)
    for count in range(3, 6):
        summarize(rows, f"使用指標 {count}", lambda r, c=count: r["used_metrics"] == c)
    for count in (0, 1, 2, 3, 4, 5, 6):
        summarize(rows, f"展示タイム取得 {count}艇", lambda r, c=count: r["exhibition_count"] == c)
    summarize(rows, "低スコア差かつ非1号艇軸（崩れ候補）",
              lambda r: r["score_gap"] < 5 and r["axis_is_lane1"] == 0)
    summarize(rows, "非1号艇軸・完全同点（差=0）",
              lambda r: r["score_gap"] == 0 and r["axis_is_lane1"] == 0)
    summarize(rows, "非1号艇軸・僅差（1以上5未満）",
              lambda r: 1 <= r["score_gap"] < 5 and r["axis_is_lane1"] == 0)
    print("\\n===== 非1号艇軸のスコア差しきい値比較 =====")
    for threshold in (1, 2, 3, 5, 8, 10):
        group = [r for r in rows if r["axis_is_lane1"] == 0 and r["score_gap"] < threshold]
        n = len(group)
        if n:
            axis_hits = sum(r["axis_hit"] for r in group)
            runner_hits = sum(r["runner_up_axis_hit"] for r in group)
            print(f"差<{threshold}: n={n}, 現行軸 {axis_hits}/{n} ({axis_hits/n*100:.1f}%), 次点 {runner_hits}/{n} ({runner_hits/n*100:.1f}%)")
        else:
            print(f"差<{threshold}: n=0")
    print("\\n===== 日別の再現性チェック =====")
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)
    for day in sorted(by_date):
        day_rows = by_date[day]
        n = len(day_rows)
        axis_hits = sum(r["axis_hit"] for r in day_rows)
        runner_hits = sum(r["runner_up_axis_hit"] for r in day_rows)
        non1 = [r for r in day_rows if r["axis_is_lane1"] == 0]
        non1_hits = sum(r["axis_hit"] for r in non1)
        non1_runner = sum(r["runner_up_axis_hit"] for r in non1)
        if non1:
            print(f"{day}: 全体 {axis_hits}/{n} ({axis_hits/n*100:.1f}%), 次点 {runner_hits}/{n} ({runner_hits/n*100:.1f}%), 非1号艇軸 {non1_hits}/{len(non1)} ({non1_hits/len(non1)*100:.1f}%) vs 次点 {non1_runner}/{len(non1)} ({non1_runner/len(non1)*100:.1f}%)")
        else:
            print(f"{day}: 全体 {axis_hits}/{n} ({axis_hits/n*100:.1f}%), 次点 {runner_hits}/{n} ({runner_hits/n*100:.1f}%), 非1号艇軸なし")
    print("注意: 次点軸は診断用の比較対象。実運用の買い目・軸は変更しません。")
    print(f"保存先: {AUDIT_FILE}")


if __name__ == "__main__":
    main()
