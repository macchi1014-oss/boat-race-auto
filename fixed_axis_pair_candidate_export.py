#!/usr/bin/env python3
"""Research-only exporter for all ordered 2nd/3rd pairs conditional on each fixed axis.

This does not modify main.py or live prediction selection. It replays the
stored qualifying official snapshot and the pre-race program data, then uses
the same rank_scores function/metric weights as main.predict_race.
"""
import csv
import json
from pathlib import Path

import main as engine

DATA = Path("data")
HISTORY = DATA / "official_beforeinfo_12_20_shadow_history.csv"
SNAPSHOTS = DATA / "official_beforeinfo_snapshots.jsonl"
OUT = DATA / "fixed_axis_pair_candidates.csv"
METRICS = [
    ("national_win_rate", True, 2),
    ("local_win_rate", True, 1),
    ("motor_top_2_percent", True, 2),
    ("average_start_timing", False, 1),
    ("exhibition_time", False, 2),
]
FIELDS = [
    "date", "stadium_number", "race_number", "snapshot_at",
    "fixed_axis", "pair_rank", "second_lane", "third_lane",
    "second_third_score", "conditional_ticket", "scorer_metric_count",
    "available_metric_weight",
]


def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def load_races():
    races = {}
    for path in sorted(DATA.glob("????????.json")):
        if not path.stem.isdigit():
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        for venue, venue_data in (payload.get("programs", {}).get("stadiums") or {}).items():
            for race_no, race in (venue_data.get("races") or {}).items():
                key = (str(race.get("date") or path.stem),
                       str(race.get("stadium_number") or venue),
                       str(race.get("race_number") or race_no))
                races[key] = race
    return races


def load_snapshots():
    found = {}
    if not SNAPSHOTS.exists():
        return found
    with SNAPSHOTS.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            key = (str(item.get("date", "")), str(item.get("stadium_number", "")),
                   str(item.get("race_number", "")), str(item.get("captured_at", "")))
            found[key] = item
    return found


def lane_scores(race):
    racers = race.get("racers") or {}
    preview = race.get("preview") or {}
    preview_racers = preview.get("racers") or {}
    if {str(k) for k in racers} != set("123456"):
        return None

    boats = {}
    for lane in "123456":
        base = racers.get(lane) or racers.get(int(lane)) or {}
        before = preview_racers.get(lane) or preview_racers.get(int(lane)) or {}
        boats[lane] = {**base, **before}

    scores = {lane: 0.0 for lane in "123456"}
    used_metrics = 0
    used_weight = 0
    for field, higher, weight in METRICS:
        values = [engine.number(boats[lane].get(field)) for lane in "123456"]
        # Match main.predict_race: incomplete metric fields are excluded entirely.
        if sum(value is not None for value in values) < 6:
            continue
        points = engine.rank_scores(boats, field, higher, weight)
        if not points:
            continue
        used_metrics += 1
        used_weight += weight
        for lane, value in points.items():
            scores[lane] += value
    if used_metrics < 3:
        return None
    return scores, used_metrics, used_weight


def main():
    races = load_races()
    snapshots = load_snapshots()
    output = []
    missing_snapshot = 0
    missing_race = 0
    unavailable = 0

    for event in read_csv(HISTORY):
        date = str(event.get("date", ""))
        venue = str(event.get("stadium_number", ""))
        race_no = str(event.get("race_number", ""))
        captured = str(event.get("snapshot_at", ""))
        key = (date, venue, race_no)
        snapshot = snapshots.get((date, venue, race_no, captured))
        if snapshot is None:
            missing_snapshot += 1
            continue
        race = races.get(key)
        if race is None:
            missing_race += 1
            continue

        # Same inference boundary as the late-refresh shadow: program + preview,
        # with official snapshot overriding course/exhibition fields.
        model_race = {
            "racers": race.get("racers") or {},
            "preview": race.get("preview") or {},
        }
        model_race = engine.race_with_official_beforeinfo(model_race, snapshot)
        result = lane_scores(model_race)
        if result is None:
            unavailable += 1
            continue
        scores, metric_count, metric_weight = result

        baseline_main = (event.get("baseline_main_candidates") or "").split(";")
        fixed_axis = baseline_main[0].split("-")[0] if baseline_main and baseline_main[0] else ""
        if fixed_axis not in "123456" or len(fixed_axis) != 1:
            continue

        pairs = []
        for second in "123456":
            if second == fixed_axis:
                continue
            for third in "123456":
                if third in (fixed_axis, second):
                    continue
                # The first-place term is constant for this axis, so the
                # original 3:2:1 ticket score reduces to 2*second + third.
                score = 2 * scores[second] + scores[third]
                pairs.append((score, second, third))
        pairs.sort(key=lambda x: (-x[0], int(x[1]), int(x[2])))
        for rank, (score, second, third) in enumerate(pairs, 1):
            output.append({
                "date": date, "stadium_number": venue, "race_number": race_no,
                "snapshot_at": captured, "fixed_axis": fixed_axis,
                "pair_rank": rank, "second_lane": second, "third_lane": third,
                "second_third_score": round(score, 6),
                "conditional_ticket": f"{fixed_axis}-{second}-{third}",
                "scorer_metric_count": metric_count,
                "available_metric_weight": metric_weight,
            })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(output)

    print(json.dumps({
        "events_in_history": len(read_csv(HISTORY)),
        "candidate_rows": len(output),
        "expected_rows_per_scored_event": 20,
        "missing_snapshot": missing_snapshot,
        "missing_race": missing_race,
        "scorer_unavailable": unavailable,
        "output": str(OUT),
        "research_only": True,
        "live_logic_changed": False,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
