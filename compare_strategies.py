
import csv
import json
import os
from itertools import permutations

DATA_DIR = "data"
PREDICTION_FILE = os.path.join(DATA_DIR, "predictions.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
COMPARE_FILE = os.path.join(DATA_DIR, "compare_results.csv")

FIELDS = [
    "date", "stadium_number", "race_number",
    "confidence_score", "winning_combination", "payout_yen",
    "current_candidates", "compare_candidates",
    "current_hit", "current_return_yen",
    "compare_hit", "compare_return_yen",
    "stake_yen"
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
        str(row.get("race_number", ""))
    )


def make_compare_candidates(details):
    scores = {str(i): 0 for i in range(1, 7)}

    for metric in details.values():
        points = metric.get("points") or {}
        for lane, value in points.items():
            if str(lane) in scores:
                scores[str(lane)] += float(value or 0)

    top_boats = sorted(
        scores,
        key=lambda lane: (-scores[lane], int(lane))
    )[:4]

    combinations = []
    for first, second, third in permutations(top_boats, 3):
        total = (
            scores[first] * 2
            + scores[second] * 2
            + scores[third] * 2
        )
        combinations.append((total, first, second, third))

    combinations.sort(
        key=lambda item: (
            -item[0],
            int(item[1]),
            int(item[2]),
            int(item[3])
        )
    )

    main = combinations[:3]
    if len(main) != 3:
        return []

    main_axis = main[0][1]
    main_set = {
        f"{a}-{b}-{c}" for _, a, b, c in main
    }

    backup = []
    for _, first, second, third in combinations:
        combo = f"{first}-{second}-{third}"
        if first == main_axis or combo in main_set:
            continue
        backup.append(combo)
        if len(backup) == 3:
            break

    if len(backup) != 3:
        return []

    return [
        f"{a}-{b}-{c}" for _, a, b, c in main
    ] + backup


def main():
    predictions = read_csv(PREDICTION_FILE)
    results = read_csv(RESULT_FILE)

    result_map = {
        make_key(row): row for row in results
        if row.get("winning_combination")
    }

    records = []

    for prediction in predictions:
        key = make_key(prediction)
        result = result_map.get(key)
        if key[0] < "2026-12-01":
            continue 
        if not result:
            continue

        try:
            details = json.loads(
                prediction.get("evaluation_details") or "{}"
            )
        except (json.JSONDecodeError, TypeError):
            continue

        compare = make_compare_candidates(details)
        if len(compare) != 6:
            continue

        current = (
            (prediction.get("main_candidates") or "").split(";")
            + (prediction.get("backup_candidates") or "").split(";")
        )
        current = [x for x in current if x]

        winning = result["winning_combination"]
        payout = int(float(result.get("payout_yen") or 0))

        current_hit = int(winning in current)
        compare_hit = int(winning in compare)

        records.append({
            "date": key[0],
            "stadium_number": key[1],
            "race_number": key[2],
            "confidence_score": prediction.get("confidence_score", ""),
            "winning_combination": winning,
            "payout_yen": payout,
            "current_candidates": ";".join(current),
            "compare_candidates": ";".join(compare),
            "current_hit": current_hit,
            "current_return_yen": payout if current_hit else 0,
            "compare_hit": compare_hit,
            "compare_return_yen": payout if compare_hit else 0,
            "stake_yen": 600
        })

    os.makedirs(DATA_DIR, exist_ok=True)

    with open(COMPARE_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)

    count = len(records)
    current_hits = sum(int(r["current_hit"]) for r in records)
    compare_hits = sum(int(r["compare_hit"]) for r in records)
    current_return = sum(int(r["current_return_yen"]) for r in records)
    compare_return = sum(int(r["compare_return_yen"]) for r in records)
    investment = count * 600

    print("===== 3・2・1 と 2・2・2 比較 =====")
    print(f"比較レース数: {count}")
    print(f"投資額: {investment}円")
    print(
        f"現行3・2・1: {current_hits}的中 / "
        f"払戻{current_return}円 / "
        f"回収率{current_return / investment * 100:.1f}%"
        if investment else "現行3・2・1: データなし"
    )
    print(
        f"比較2・2・2: {compare_hits}的中 / "
        f"払戻{compare_return}円 / "
        f"回収率{compare_return / investment * 100:.1f}%"
        if investment else "比較2・2・2: データなし"
    )
    print(f"保存先: {COMPARE_FILE}")


if __name__ == "__main__":
    main()
