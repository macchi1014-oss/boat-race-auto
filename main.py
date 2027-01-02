
import csv
import json
import os
import hashlib
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from itertools import permutations

import requests

from snapshot_storage import iter_snapshot_rows, append_snapshot_rows, latest_by_race
from research.legacy_backup_score_audit import build_legacy_backup_score_audit

try:
    from trifecta_live_model import load_model, predict_probability_race
except Exception:
    load_model = None
    predict_probability_race = None

JST = ZoneInfo("Asia/Tokyo")
DATA_DIR = "data"
PREDICTION_FILE = os.path.join(DATA_DIR, "predictions.csv")
RESULT_FILE = os.path.join(DATA_DIR, "race_results.csv")
SNAPSHOT_FILE = os.path.join(DATA_DIR, "race_snapshots.jsonl")
STATS_FILE = os.path.join(DATA_DIR, "statistics.csv")
PROBABILITY_SHADOW_FILE = os.path.join(DATA_DIR, "predictions_probability_shadow.csv")
PROBABILITY_SHADOW_FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "model_version",
    "main_candidates", "backup_candidates", "top1_lane", "top1_probability",
    "six_ticket_probability", "probability_mass", "course_known_count",
    "course_known_mask", "course_by_lane", "api_course_known_mask",
    "official_course_known_mask", "official_snapshot_captured_at",
    "official_snapshot_minutes_left", "feature_schema_version",
    "feature_vectors_json", "feature_payload_sha256", "model_parameters_sha256",
    "pl_candidate_probabilities_json",
    "pl_inference_model_version", "pl_inference_main_candidates", "pl_inference_backup_candidates",
    "pl_inference_top1_lane", "pl_inference_top1_probability",
    "pl_inference_six_ticket_probability", "pl_inference_probability_mass",
    "race_payload_captured_at", "generated_at"
]
PROBABILITY_SHADOW_RESULT_FILE = os.path.join(DATA_DIR, "results_probability_shadow.csv")
PROBABILITY_SHADOW_RESULT_FIELDS = [
    "date", "stadium_number", "race_number", "model_version", "winning_combination",
    "payout_yen", "main_hit", "backup_hit", "total_stake_yen",
    "total_return_yen", "profit_yen", "top1_lane", "top1_won", "settled_at"
]
API_URL = "https://boatraceopenapi.github.io/api/v1/today.json"

PREDICTION_FIELDS = [
    "date", "stadium_number", "race_number", "closed_at",
    "main_candidates", "backup_candidates",
    "exhibition_count", "generated_at",
    "confidence_score", "confidence_level",
    "evaluation_summary", "evaluation_details",
    "missing_metrics", "baseline_main_candidates",
    "baseline_backup_candidates", "selection_model",
    "course_known_count", "candidate_ranking_schema_version",
    "candidate_lane_scores_json", "candidate_ranking_json",
    "legacy_backup_score_audit_json"
]

RESULT_FIELDS = [
    "date", "stadium_number", "race_number",
    "winning_combination", "payout_yen",
    "main_hit", "main_return_yen",
    "backup_hit", "backup_return_yen",
    "total_stake_yen", "total_return_yen",
    "profit_yen", "settled_at"
]


def number(value):
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (ValueError, TypeError):
        return None


def load_official_beforeinfo_map(date_filter=None):
    snapshots = {}
    for item in iter_snapshot_rows("official", date_filter=date_filter):
        key = (
            str(item.get("date", "")),
            str(item.get("stadium_number", "")),
            str(item.get("race_number", ""))
        )
        captured = str(item.get("captured_at", ""))
        if key[0] and key[1] and key[2] and captured:
            previous = snapshots.get(key)
            if previous is None or captured > str(previous.get("captured_at", "")):
                snapshots[key] = item
    return snapshots

def race_with_official_beforeinfo(race, snapshot):
    if not snapshot:
        return race
    model_race = dict(race)
    preview = dict(race.get("preview") or {})
    preview_racers = {
        str(lane): dict(boat or {})
        for lane, boat in (preview.get("racers") or {}).items()
    }
    for lane, official_boat in (snapshot.get("boats") or {}).items():
        target = preview_racers.setdefault(str(lane), {})
        for field in ("course_number", "exhibition_time"):
            official_value = (official_boat or {}).get(field)
            if official_value is not None:
                target[field] = official_value
    preview["racers"] = preview_racers
    model_race["preview"] = preview
    return model_race


def parse_deadline(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JST)
        return dt.astimezone(JST)
    except ValueError:
        return None


def rank_scores(boats, field, higher, weight):
    values = []
    for lane, boat in boats.items():
        value = number(boat.get(field))
        if value is not None:
            values.append((lane, value))

    values.sort(key=lambda item: item[1], reverse=higher)

    # 同値の選手に艇番順で差がつかないよう、同順位グループには
    # 占有順位の平均点を付与する（例：1位タイ2艇なら両方5.5点×weight）。
    scores = {}
    index = 0
    total = len(values)
    while index < total:
        end = index + 1
        while end < total and values[end][1] == values[index][1]:
            end += 1

        tied_points = ((total - index) + (total - end + 1)) / 2 * weight
        for lane, value in values[index:end]:
            scores[lane] = tied_points
        index = end

    return scores




def build_rank_candidate_ranking(scores):
    """Return the legacy top-four pool and its fully ordered 24 trifecta candidates."""
    top_boats = sorted(
        scores,
        key=lambda lane: (-scores[lane], int(lane))
    )[:4]

    combinations = []
    for first, second, third in permutations(top_boats, 3):
        total = (
            scores[first] * 3
            + scores[second] * 2
            + scores[third]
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
    return top_boats, combinations


def predict_race(race):
    racers = race.get("racers") or {}
    preview = race.get("preview") or {}
    preview_racers = preview.get("racers") or {}

    if len(racers) != 6:
        return None

    boats = {}
    exhibition_count = 0

    for lane in range(1, 7):
        key = str(lane)
        base = racers.get(key) or {}
        before = preview_racers.get(key) or {}
        boats[key] = {**base, **before}

        if number(before.get("exhibition_time")) is not None:
            exhibition_count += 1

    scores = {str(lane): 0 for lane in range(1, 7)}
    used_metrics = 0
    used_metric_weight = 0
    evaluation_details = {}
    summary_parts = []
    missing_metrics = []

    metrics = [
        ("national_win_rate", True, 2),
        ("local_win_rate", True, 1),
        ("motor_top_2_percent", True, 2),
        ("average_start_timing", False, 1),
        ("exhibition_time", False, 2),
    ]

    for field, higher, weight in metrics:
        result = rank_scores(boats, field, higher, weight)

        values = {
            lane: number(boats[lane].get(field))
            for lane in boats
        }
        available = sum(
            value is not None for value in values.values()
        )
       
        if available < 6:
            missing_metrics.append(field)
            result = {}
        if result:
            used_metrics += 1
            used_metric_weight += weight

        for lane, points in result.items():
            scores[lane] += points

        ranked = sorted(
            result.items(),
            key=lambda item: (-item[1], int(item[0]))
        )

        evaluation_details[field] = {
            "weight": weight,
            "higher_is_better": higher,
            "available_boats": available,
            "values": values,
            "points": result,
            "ranking": [lane for lane, points in ranked]
        }

        if ranked:
            summary_parts.append(
                f"{field}: {ranked[0][0]}号艇が上位"
            )

    if used_metrics < 3:
        return None

    top_boats, combinations = build_rank_candidate_ranking(scores)

    # Research-only audit payload. This records the complete ordered 24-ticket
    # ranking and unrounded lane scores; the selection logic below is unchanged.
    candidate_ranking_schema_version = "legacy_rank_points_full24_v1"
    candidate_lane_scores_json = json.dumps(
        {lane: scores[lane] for lane in sorted(scores, key=int)},
        ensure_ascii=False,
        separators=(",", ":")
    )
    candidate_ranking_json = json.dumps(
        [
            {
                "rank": rank,
                "combination": f"{first}-{second}-{third}",
                "score": total,
                "first_lane": first
            }
            for rank, (total, first, second, third) in enumerate(combinations, start=1)
        ],
        ensure_ascii=False,
        separators=(",", ":")
    )

    # 本線：最上位の1着軸から上位3通り
    main = combinations[:3]
    main_axis = main[0][1]
    main_set = {
        f"{a}-{b}-{c}" for score, a, b, c in main
    }

    # 押さえ：本線とは異なる1着軸から3通り
    backup = []
    for item in combinations:
        score, first, second, third = item
        combo = f"{first}-{second}-{third}"

        if first == main_axis:
            continue
        if combo in main_set:
            continue

        backup.append(item)
        if len(backup) == 3:
            break

    if len(main) != 3 or len(backup) != 3:
        return None

    main_text = ";".join(
        f"{a}-{b}-{c}" for score, a, b, c in main
    )
    backup_text = ";".join(
        f"{a}-{b}-{c}" for score, a, b, c in backup
    )

    ordered_scores = sorted(
        scores.values(), reverse=True
    )
    first_score = ordered_scores[0]
    second_score = ordered_scores[1]

    # 欠損項目は順位評価にも加点にも使っていないため、
    # 信頼度の正規化分母からも除外する。
    max_possible = 6 * used_metric_weight

    confidence_score = round(
        max(0, first_score - second_score)
        / max_possible * 100,
        1
    )

    if confidence_score >= 15:
        confidence_level = "相対評価：高め"
    elif confidence_score >= 7:
        confidence_level = "相対評価：中程度"
    else:
        confidence_level = "相対評価：低め"

    evaluation_summary = " / ".join(summary_parts)

    return (
        main_text,
        backup_text,
        exhibition_count,
        confidence_score,
        confidence_level,
        evaluation_summary,
        json.dumps(evaluation_details, ensure_ascii=False),
        ";".join(missing_metrics),
        candidate_ranking_schema_version,
        candidate_lane_scores_json,
        candidate_ranking_json
    )


def read_csv(path):
    if not os.path.exists(path):
        return []

    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, records):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)

def record_prediction_snapshots(stadiums, prediction_map, now):
    last_snapshots = {}
    for key, old in latest_by_race("race", date_filter=now.strftime("%Y%m%d")).items():
        last_snapshots[key] = {
            "signature": old.get("signature"),
            "captured_at": old.get("captured_at")
        }

    records = []

    for stadium_no, stadium in stadiums.items():
        for race_no, race in (stadium.get("races") or {}).items():
            date = race.get("date", now.strftime("%Y-%m-%d"))
            key = (str(date), str(stadium_no), str(race_no))

            prediction = prediction_map.get(key)
            if not prediction:
                continue

            captured_now = datetime.now(JST)
            deadline = parse_deadline(race.get("closed_at"))
            if deadline is None or deadline <= captured_now:
                continue

            racers = race.get("racers") or {}
            preview = race.get("preview") or {}

            payload = {
                "date": date,
                "stadium_number": stadium_no,
                "race_number": race_no,
                "closed_at": race.get("closed_at", ""),
                "prediction": {
                    "main_candidates": prediction.get("main_candidates"),
                    "backup_candidates": prediction.get("backup_candidates"),
                    "confidence_score": prediction.get("confidence_score"),
                    "evaluation_details": prediction.get("evaluation_details"),
                    "candidate_ranking_schema_version": prediction.get("candidate_ranking_schema_version"),
                    "candidate_lane_scores_json": prediction.get("candidate_lane_scores_json"),
                    "candidate_ranking_json": prediction.get("candidate_ranking_json"),
                    "legacy_backup_score_audit_json": prediction.get("legacy_backup_score_audit_json")
                },
                "racers": racers,
                "preview": preview
            }

            signature = hashlib.sha256(
                json.dumps(
                    payload,
                    ensure_ascii=False,
                    sort_keys=True
                ).encode("utf-8")
            ).hexdigest()

            previous = last_snapshots.get(key) or {}
            should_record = previous.get("signature") != signature

            # 締切30分前から、情報が同じでも約10分ごとに記録
            if not should_record and deadline - captured_now <= timedelta(minutes=30):
                previous_time = previous.get("captured_at")
                if previous_time:
                    try:
                        previous_dt = datetime.fromisoformat(previous_time)
                        if previous_dt.tzinfo is None:
                            previous_dt = previous_dt.replace(tzinfo=JST)
                        should_record = captured_now - previous_dt >= timedelta(minutes=10)
                    except ValueError:
                        should_record = True
                else:
                    should_record = True

            if not should_record:
                continue

            record = {
                **payload,
                "captured_at": captured_now.strftime("%Y-%m-%d %H:%M:%S"),
                "signature": signature
            }

            records.append(record)
            last_snapshots[key] = {
                "signature": signature,
                "captured_at": record["captured_at"]
            }

    if records:
        append_snapshot_rows("race", records)

    print(f"予想時点スナップショット記録: {len(records)}件")
def get_winning_result(race):
    result = race.get("result") or {}
    result_racers = result.get("racers") or {}

    places = []
    for lane, racer in result_racers.items():
        place = number((racer or {}).get("place_number"))
        if place in (1, 2, 3):
            places.append((int(place), str(lane)))

    if len(places) != 3:
        return None

    places.sort()
    winning = "-".join(lane for place, lane in places)

    payouts = result.get("payouts") or {}
    trifecta = payouts.get("trifecta") or []

    payout_yen = None
    for item in trifecta:
        if item.get("combination") == winning:
            payout_yen = number(item.get("amount"))
            break

    if payout_yen is None:
        return None

    return winning, int(payout_yen)


def settle_results(stadiums, predictions, results):
    result_map = {
        (
            row["date"],
            row["stadium_number"],
            row["race_number"]
        ): row
        for row in results
    }

    prediction_map = {
        (
            row["date"],
            row["stadium_number"],
            row["race_number"]
        ): row
        for row in predictions
    }

    settled_count = 0
    now_text = datetime.now(JST).strftime("%Y-%m-%d %H:%M:%S")

    for stadium_no, stadium in stadiums.items():
        for race_no, race in (stadium.get("races") or {}).items():
            date = race.get("date", datetime.now(JST).strftime("%Y-%m-%d"))
            key = (str(date), str(stadium_no), str(race_no))

            prediction = prediction_map.get(key)
            if not prediction:
                continue

            # 旧形式の予想は新方式の成績に混ぜない
            if not prediction.get("main_candidates"):
                continue

            if key in result_map:
                continue

            actual = get_winning_result(race)
            if actual is None:
                continue

            winning, payout = actual
            main = prediction["main_candidates"].split(";")
            backup = prediction["backup_candidates"].split(";")

            main_hit = winning in main
            backup_hit = winning in backup

            main_return = payout if main_hit else 0
            backup_return = payout if backup_hit else 0

            # 1通り100円、各グループ3通り
            total_stake = 600
            total_return = main_return + backup_return

            row = {
                "date": date,
                "stadium_number": stadium_no,
                "race_number": race_no,
                "winning_combination": winning,
                "payout_yen": payout,
                "main_hit": int(main_hit),
                "main_return_yen": main_return,
                "backup_hit": int(backup_hit),
                "backup_return_yen": backup_return,
                "total_stake_yen": total_stake,
                "total_return_yen": total_return,
                "profit_yen": total_return - total_stake,
                "settled_at": now_text
            }

            results.append(row)
            result_map[key] = row
            settled_count += 1

    return settled_count


def settle_probability_shadow_results(stadiums, predictions, results):
    result_map = {
        (row["date"], row["stadium_number"], row["race_number"]): row
        for row in results
    }
    prediction_map = {
        (row["date"], row["stadium_number"], row["race_number"]): row
        for row in predictions
    }
    settled_count = 0
    now_text = datetime.now(JST).strftime("%Y-%m-%d %H:%M:%S")
    for stadium_no, stadium in stadiums.items():
        for race_no, race in (stadium.get("races") or {}).items():
            date = race.get("date", datetime.now(JST).strftime("%Y-%m-%d"))
            key = (str(date), str(stadium_no), str(race_no))
            prediction = prediction_map.get(key)
            if not prediction or key in result_map:
                continue
            actual = get_winning_result(race)
            if actual is None:
                continue
            winning, payout = actual
            main = (prediction.get("main_candidates") or "").split(";")
            backup = (prediction.get("backup_candidates") or "").split(";")
            main_hit = winning in main
            backup_hit = winning in backup
            total_return = (payout if main_hit else 0) + (payout if backup_hit else 0)
            row = {
                "date": date,
                "stadium_number": stadium_no,
                "race_number": race_no,
                "model_version": prediction.get("model_version", ""),
                "winning_combination": winning,
                "payout_yen": payout,
                "main_hit": int(main_hit),
                "backup_hit": int(backup_hit),
                "total_stake_yen": 600,
                "total_return_yen": total_return,
                "profit_yen": total_return - 600,
                "top1_lane": prediction.get("top1_lane", ""),
                "top1_won": int(str(prediction.get("top1_lane", "")) == winning.split("-")[0]),
                "settled_at": now_text
            }
            results.append(row)
            result_map[key] = row
            settled_count += 1
    return settled_count


def record_race_analysis(stadiums, predictions, results):
    path = os.path.join(DATA_DIR, "race_analysis.csv")

    fields = [
        "date", "stadium_number", "race_number",
        "main_candidates", "backup_candidates",
        "confidence_score", "evaluation_details",
        "winning_combination", "payout_yen",
        "actual_racers",
        "preview_weather", "result_weather",
        "technique_number", "remarks", "refunds"
    ]

    existing = read_csv(path)

    known = {
        (
            row.get("date", ""),
            str(row.get("stadium_number", "")),
            str(row.get("race_number", ""))
        )
        for row in existing
    }

    prediction_map = {
        (
            row.get("date", ""),
            str(row.get("stadium_number", "")),
            str(row.get("race_number", ""))
        ): row
        for row in predictions
    }

    result_map = {
        (
            row.get("date", ""),
            str(row.get("stadium_number", "")),
            str(row.get("race_number", ""))
        ): row
        for row in results
    }

    new_records = []

    weather_fields = [
        "wind_speed",
        "wind_direction_number",
        "wave_height",
        "weather_number",
        "air_temperature",
        "water_temperature"
    ]

    # 保存済みの日付別JSONをすべて確認する
    for filename in sorted(os.listdir(DATA_DIR)):
        if not (filename.endswith(".json") and filename[:8].isdigit()):
            continue

        json_path = os.path.join(DATA_DIR, filename)

        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError):
            continue

        all_stadiums = (
            data.get("programs", {}).get("stadiums", {})
        )

        for stadium_no, stadium in all_stadiums.items():
            for race_no, race in (stadium.get("races") or {}).items():

                date = race.get("date", "")
                key = (str(date), str(stadium_no), str(race_no))

                if key in known:
                    continue

                prediction = prediction_map.get(key)
                result_record = result_map.get(key)

                if not prediction or not result_record:
                    continue

                actual = race.get("result") or {}
                actual_racers = actual.get("racers") or {}

                places = [
                    (actual_racers.get(str(lane)) or {}).get("place_number")
                    for lane in range(1, 7)
                ]

                if not any(place in (1, 2, 3) for place in places):
                    continue

                racer_data = {}

                for lane in range(1, 7):
                    racer = actual_racers.get(str(lane)) or {}

                    racer_data[str(lane)] = {
                        "course_number": racer.get("course_number"),
                        "start_timing": racer.get("start_timing"),
                        "place_number": racer.get("place_number"),
                        "name": racer.get("name", "")
                    }

                preview = race.get("preview") or {}

                preview_weather = {
                    field: preview.get(field)
                    for field in weather_fields
                }

                result_weather = {
                    field: actual.get(field)
                    for field in weather_fields
                }

                new_records.append({
                    "date": date,
                    "stadium_number": stadium_no,
                    "race_number": race_no,
                    "main_candidates": prediction.get("main_candidates", ""),
                    "backup_candidates": prediction.get("backup_candidates", ""),
                    "confidence_score": prediction.get("confidence_score", ""),
                    "evaluation_details": prediction.get("evaluation_details", ""),
                    "winning_combination": result_record.get("winning_combination", ""),
                    "payout_yen": result_record.get("payout_yen", ""),
                    "actual_racers": json.dumps(
                        racer_data, ensure_ascii=False
                    ),
                    "preview_weather": json.dumps(
                        preview_weather, ensure_ascii=False
                    ),
                    "result_weather": json.dumps(
                        result_weather, ensure_ascii=False
                    ),
                    "technique_number": actual.get("technique_number"),
                    "remarks": actual.get("remarks", ""),
                    "refunds": json.dumps(
                        actual.get("refunds") or [],
                        ensure_ascii=False
                    )
                })

                known.add(key)

    if new_records:
        write_csv(path, fields, existing + new_records)

    print(f"レース分析データ記録: {len(new_records)}件")

    return len(new_records)

def create_statistics(results):
    groups = {
        "main": {
            "races": 0, "hits": 0, "stake": 0, "returned": 0
        },
        "backup": {
            "races": 0, "hits": 0, "stake": 0, "returned": 0
        },
        "total": {
            "races": 0, "hits": 0, "stake": 0, "returned": 0
        }
    }

    for row in results:
        groups["main"]["races"] += 1
        groups["backup"]["races"] += 1
        groups["total"]["races"] += 1

        main_hit = int(row["main_hit"])
        backup_hit = int(row["backup_hit"])
        total_hit = int(main_hit or backup_hit)

        groups["main"]["hits"] += main_hit
        groups["backup"]["hits"] += backup_hit
        groups["total"]["hits"] += total_hit

        groups["main"]["stake"] += 300
        groups["backup"]["stake"] += 300
        groups["total"]["stake"] += 600

        groups["main"]["returned"] += int(row["main_return_yen"])
        groups["backup"]["returned"] += int(row["backup_return_yen"])
        groups["total"]["returned"] += int(row["total_return_yen"])

    rows = []
    for name, values in groups.items():
        races = values["races"]
        hits = values["hits"]
        stake = values["stake"]
        returned = values["returned"]

        rows.append({
            "category": name,
            "races": races,
            "hits": hits,
            "hit_rate_percent": round(hits / races * 100, 2) if races else 0,
            "stake_yen": stake,
            "return_yen": returned,
            "profit_yen": returned - stake,
            "recovery_rate_percent": round(returned / stake * 100, 2) if stake else 0
        })

    write_csv(
        STATS_FILE,
        [
            "category", "races", "hits", "hit_rate_percent",
            "stake_yen", "return_yen", "profit_yen",
            "recovery_rate_percent"
        ],
        rows
    )


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    now = datetime.now(JST)
    today = now.strftime("%Y%m%d")

    print("レースデータを取得中...")
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()
    data = response.json()
    # API取得後の時刻を、以降の締切判定・予測生成の基準にする
    now = datetime.now(JST)
    today = now.strftime("%Y%m%d")

    file_path = os.path.join(DATA_DIR, f"{today}.json")
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    stadiums = (
        data.get("programs", {})
        .get("stadiums", {})
    )

    predictions = [
    row for row in read_csv(PREDICTION_FILE)
    if row.get("main_candidates") and row.get("backup_candidates")
]
    prediction_map = {
        (
            row["date"],
            row["stadium_number"],
            row["race_number"]
        ): row
        for row in predictions
    }

    probability_predictions = read_csv(PROBABILITY_SHADOW_FILE)
    probability_map = {
        (row["date"], row["stadium_number"], row["race_number"]): row
        for row in probability_predictions
    }
    official_beforeinfo_map = load_official_beforeinfo_map(today)
    probability_model = None
    probability_model_error = ""
    if load_model is not None:
        try:
            probability_model = load_model()
        except Exception as exc:
            probability_model_error = f"{type(exc).__name__}: {exc}"
    else:
        probability_model_error = "shadow inference module unavailable"

    new_count = 0
    update_count = 0

    for stadium_no, stadium in stadiums.items():
        for race_no, race in (stadium.get("races") or {}).items():
            date = race.get("date", now.strftime("%Y-%m-%d"))
            key = (str(date), str(stadium_no), str(race_no))

            race_now = datetime.now(JST)
            deadline = parse_deadline(race.get("closed_at"))
            if deadline is None or deadline <= race_now:
                continue

            shadow = None
            official_snapshot = None
            # Both models must receive the same race payload. The official
            # before-info snapshot can add course_number and exhibition_time;
            # apply it before either rank or PL inference.
            model_race = race
            if probability_model is not None and predict_probability_race is not None:
                try:
                    official_key = (str(date), str(stadium_no), str(race_no))
                    official_snapshot = official_beforeinfo_map.get(official_key)
                    model_race = race_with_official_beforeinfo(race, official_snapshot)
                    shadow = predict_probability_race(model_race, model=probability_model)
                except Exception as exc:
                    shadow = None
                    print(f"確率モデル影予想エラー {stadium_no}R{race_no}: {type(exc).__name__}: {exc}")

            prediction = predict_race(model_race)
            if prediction is None:
                continue

            (
                main_text,
                backup_text,
                exhibition_count,
                confidence_score,
                confidence_level,
                evaluation_summary,
                evaluation_details,
                missing_metrics,
                candidate_ranking_schema_version,
                candidate_lane_scores_json,
                candidate_ranking_json
            ) = prediction

            # Preserve the established rank-model picks for paired comparison.
            baseline_main_text = main_text
            baseline_backup_text = backup_text
            selection_model = "rank_points_v1"
            selected_course_known_count = ""

            if shadow is not None:
                # Historical paired testing found partial course data (1-5 of 6 boats)
                # materially degraded the probability model. In shadow only, fall back
                # to the established rank model for this incomplete-input condition.
                course_known_count = int(shadow.get("course_known_count", 0) or 0)
                selected_course_known_count = course_known_count
                if 0 < course_known_count < 6:
                    # Partial course information was the only condition where the
                    # probability model underperformed the rank baseline. Keep baseline.
                    shadow = dict(shadow)
                    shadow["model_version"] = (
                        f"{shadow.get('model_version', 'unknown')}_partial_course_fallback_base"
                    )
                    shadow["main_candidates"] = baseline_main_text
                    shadow["backup_candidates"] = baseline_backup_text
                    shadow["top1_lane"] = baseline_main_text.split(";")[0].split("-")[0]
                    shadow["top1_probability"] = ""
                    shadow["six_ticket_probability"] = ""
                    shadow["probability_mass"] = ""
                    selection_model = "rank_points_v1_partial_course"
                else:
                    # Prospective paired shadow results across 2,077 settled races:
                    # probability model improved both hit rate and recovery vs baseline.
                    main_text = shadow["main_candidates"]
                    backup_text = shadow["backup_candidates"]
                    selection_model = "pairwise_plackett_luce_2025_v1"

                probability_row = {
                    "date": date,
                    "stadium_number": stadium_no,
                    "race_number": race_no,
                    "closed_at": race.get("closed_at", ""),
                    **shadow,
                    "api_course_known_mask": "".join(
                        "1" if (
                            (course := number(
                                (
                                    ((race.get("preview") or {}).get("racers") or {}).get(lane)
                                    or ((race.get("preview") or {}).get("racers") or {}).get(int(lane))
                                    or {}
                                ).get("course_number")
                            )) is not None and 1 <= course <= 6
                        ) else "0" for lane in "123456"
                    ),
                    "official_course_known_mask": "".join(
                        "1" if (
                            (course := number(
                                ((official_snapshot or {}).get("boats") or {}).get(lane, {}).get("course_number")
                            )) is not None and 1 <= course <= 6
                        ) else "0" for lane in "123456"
                    ),
                    "official_snapshot_captured_at": (official_snapshot or {}).get("captured_at", ""),
                    "official_snapshot_minutes_left": (official_snapshot or {}).get("minutes_left", ""),
                    "race_payload_captured_at": now.strftime("%Y-%m-%d %H:%M:%S"),
                    "generated_at": race_now.strftime("%Y-%m-%d %H:%M:%S")
                }
                probability_map[key] = probability_row

            row = {
                "date": date,
                "stadium_number": stadium_no,
                "race_number": race_no,
                "closed_at": race.get("closed_at", ""),
                "main_candidates": main_text,
                "backup_candidates": backup_text,
                "exhibition_count": exhibition_count,
                "confidence_score": confidence_score,
                "confidence_level": confidence_level,
                "evaluation_summary": evaluation_summary + f" / 選択モデル: {selection_model}",
                "evaluation_details": evaluation_details,
                "missing_metrics": missing_metrics,
                "baseline_main_candidates": baseline_main_text,
                "baseline_backup_candidates": baseline_backup_text,
                "selection_model": selection_model,
                "course_known_count": selected_course_known_count,
                "candidate_ranking_schema_version": candidate_ranking_schema_version,
                "candidate_lane_scores_json": candidate_lane_scores_json,
                "candidate_ranking_json": candidate_ranking_json,
                "legacy_backup_score_audit_json": build_legacy_backup_score_audit(
                    baseline_backup_text, candidate_ranking_json
                ),
                "generated_at": race_now.strftime("%Y-%m-%d %H:%M:%S")
            }

            if key in prediction_map:
                update_count += 1
            else:
                new_count += 1

            prediction_map[key] = row

    predictions = list(prediction_map.values())
    probability_predictions = list(probability_map.values())
    write_csv(PROBABILITY_SHADOW_FILE, PROBABILITY_SHADOW_FIELDS, probability_predictions)
    if probability_model_error:
        print(f"確率モデル影予想は未実行: {probability_model_error}")
    print(f"公式直前情報スナップショット読込数: {len(official_beforeinfo_map)}")
    print(f"確率モデル影予想の保存件数: {len(probability_predictions)}")
    record_prediction_snapshots(stadiums, prediction_map, now)
    write_csv(PREDICTION_FILE, PREDICTION_FIELDS, predictions)

    results = read_csv(RESULT_FILE)
    settled_count = settle_results(stadiums, predictions, results)
    record_race_analysis(stadiums, predictions, results)

    write_csv(RESULT_FILE, RESULT_FIELDS, results)
    probability_results = read_csv(PROBABILITY_SHADOW_RESULT_FILE)
    probability_settled_count = settle_probability_shadow_results(
        stadiums, probability_predictions, probability_results
    )
    write_csv(
        PROBABILITY_SHADOW_RESULT_FILE,
        PROBABILITY_SHADOW_RESULT_FIELDS,
        probability_results
    )
    print(f"確率モデル影予想の今回の結果確定: {probability_settled_count}件")
    print(f"確率モデル影予想の結果記録数: {len(probability_results)}件")
    create_statistics(results)

    # Research-only paired capture. The capture module validates that its
    # official beforeinfo snapshot was available at or before capture time.
    # Keep this isolated so a research capture failure cannot stop predictions.
    try:
        from research.capture_dual_model_pairs import capture as capture_dual_model_pairs
        pair_capture = capture_dual_model_pairs(file_path, output_dir=DATA_DIR)
        print(f"研究用 rank-vs-PL 比較ペア取得: {json.dumps(pair_capture, ensure_ascii=False)}")
    except Exception as exc:
        print(f"研究用比較ペア取得エラー（予想処理は継続）: {type(exc).__name__}: {exc}")

    print("===== 自動処理完了 =====")
    print(f"開催場数: {len(stadiums)}")
    print(f"新規予想: {new_count}")
    print(f"予想更新: {update_count}")
    print(f"今回の結果確定: {settled_count}")
    print(f"結果記録数: {len(results)}")
    print("本線・押さえ・合計の成績を更新しました。")


if __name__ == "__main__":
    main()
