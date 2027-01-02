#!/usr/bin/env python3
"""Capture one frozen rank-vs-PL pair per race in the fixed 12-20 minute window.

Research-only. Uses only official beforeinfo snapshots captured no later than
the paired prediction timestamp. Races without a valid as-of snapshot are held.
"""
import argparse
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import main as live_logic
from research.dual_model_pair_logger import build_pair_record, canonical_json
from trifecta_live_model import load_model

JST = ZoneInfo("Asia/Tokyo")
MINUTES_LEFT = 12.0
MAX_MINUTES_LEFT = 20.0


def parse_snapshot_time(value):
    if not value:
        return None
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=JST)
    return stamp.astimezone(JST)


def load_official_beforeinfo_map_as_of(date_filter, as_of):
    """Latest official snapshot per race, strictly no later than as_of."""
    snapshots = {}
    for item in live_logic.iter_snapshot_rows("official", date_filter=date_filter):
        key = (
            str(item.get("date", "")),
            str(item.get("stadium_number", "")),
            str(item.get("race_number", "")),
        )
        captured = parse_snapshot_time(item.get("captured_at"))
        if not all(key) or captured is None or captured > as_of:
            continue
        previous = snapshots.get(key)
        previous_time = parse_snapshot_time(previous.get("captured_at")) if previous else None
        if previous_time is None or captured > previous_time:
            snapshots[key] = item
    return snapshots


def existing_race_keys(output_dir):
    keys = set()
    for path in sorted(Path(output_dir).glob("dual_prediction_pairs_*.jsonl")):
        with path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                row = json.loads(line)
                key = (str(row.get("date", "")), str(row.get("stadium_number", "")),
                       str(row.get("race_number", "")))
                if not all(key):
                    raise ValueError(f"Invalid race key in {path}:{line_number}")
                keys.add(key)
    return keys


def has_settled_result(race):
    """Treat a race as settled only when an official finishing place is populated."""
    result = race.get("result") or {}
    result_racers = result.get("racers") or {}
    return any(
        (racer or {}).get("place_number") not in (None, "")
        for racer in result_racers.values()
    )


def collect_items(payload, now, output_dir, model, official_map):
    programs = payload.get("programs") or {}
    stadiums = programs.get("stadiums") or {}
    captured_keys = existing_race_keys(output_dir)
    records = []
    skipped = {
        "outside_window": 0,
        "already_captured": 0,
        "missing_deadline": 0,
        "deadline_passed": 0,
        "settled": 0,
        "incomplete_racers": 0,
        "missing_or_future_official_snapshot": 0,
    }

    for stadium_number, stadium in stadiums.items():
        for race_number, race in (stadium.get("races") or {}).items():
            date = str(race.get("date") or now.strftime("%Y-%m-%d"))
            key = (date, str(stadium_number), str(race_number))
            if key in captured_keys:
                skipped["already_captured"] += 1
                continue
            deadline = live_logic.parse_deadline(race.get("closed_at"))
            if deadline is None:
                skipped["missing_deadline"] += 1
                continue
            if deadline <= now:
                skipped["deadline_passed"] += 1
                continue
            if has_settled_result(race):
                skipped["settled"] += 1
                continue
            minutes_left = (deadline - now).total_seconds() / 60.0
            if not MINUTES_LEFT <= minutes_left <= MAX_MINUTES_LEFT:
                skipped["outside_window"] += 1
                continue
            if len(race.get("racers") or {}) != 6:
                skipped["incomplete_racers"] += 1
                continue

            snapshot = official_map.get(key)
            snapshot_time = parse_snapshot_time(snapshot.get("captured_at")) if snapshot else None
            if snapshot_time is None or snapshot_time > now:
                skipped["missing_or_future_official_snapshot"] += 1
                continue

            item = {
                "date": date,
                "stadium_number": str(stadium_number),
                "race_number": str(race_number),
                "race": race,
                "official_snapshot": snapshot,
            }
            record = build_pair_record(item, model, generated_at=now)
            record["capture_minutes_before_deadline"] = round(minutes_left, 3)
            records.append(record)
            captured_keys.add(key)

    return records, skipped


def capture(input_path, output_dir="data", model_path="data/trifecta_probability_model.json",
            now=None):
    now = now or datetime.now(JST)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = json.loads(Path(input_path).read_text(encoding="utf-8"))
    model = load_model(model_path)
    date_filter = now.strftime("%Y%m%d")
    official_map = load_official_beforeinfo_map_as_of(date_filter, now)
    records, skipped = collect_items(payload, now, output_dir, model, official_map)

    if not records:
        return {"records_written": 0, "skipped": skipped, "output": None,
                "research_only": True}

    output_path = output_dir / f"dual_prediction_pairs_{now.strftime('%Y%m%d_%H%M%S')}.jsonl"
    with output_path.open("x", encoding="utf-8") as handle:
        for record in records:
            handle.write(canonical_json(record) + "\n")

    return {"records_written": len(records), "skipped": skipped,
            "output": str(output_path), "research_only": True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Today's API JSON saved by main.py")
    parser.add_argument("--output-dir", default="data")
    parser.add_argument("--model", default="data/trifecta_probability_model.json")
    args = parser.parse_args()
    result = capture(args.input, args.output_dir, args.model)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
