#!/usr/bin/env python3
"""Append-only prospective lock for fixed-axis conditional pair candidates.

Frozen research policy: keep the baseline main first-place axis and rank all
20 ordered second/third pairs with the historical metric weights. This file
intentionally does not import main.py, read results, or read payout fields.
"""
import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATA = Path("data")
START_DATE = "2026-12-20"
PREDICTIONS = DATA / "predictions.csv"
PREDICTION_SNAPSHOTS = DATA / "race_snapshots.jsonl"
SNAPSHOTS = DATA / "official_beforeinfo_snapshots.jsonl"
OUT = DATA / "fixed_axis_pair_forward_lock.csv"
WEIGHTS = (
    ("national_win_rate", True, 2),
    ("local_win_rate", True, 1),
    ("motor_top_2_percent", True, 2),
    ("average_start_timing", False, 1),
    ("exhibition_time", False, 2),
)
FIELDS = (
    "date", "stadium_number", "race_number", "snapshot_at",
    "baseline_generated_at", "fixed_axis", "pair_rank", "second_lane",
    "third_lane", "second_third_score", "conditional_ticket",
    "scorer_metric_count", "available_metric_weight",
)


def number(value):
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_timestamp(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
        return parsed.replace(tzinfo=timezone(timedelta(hours=9))) if parsed.tzinfo is None else parsed
    except ValueError:
        return None


def load_prediction_timeline():
    """Rebuild the prediction version that existed immediately before each preview.

    The append-only race_snapshots ledger is authoritative. predictions.csv is
    only a fallback for events whose archived prediction snapshots are absent.
    Use main_candidates because that is the contemporaneous six-ticket baseline
    stored by the historical shadow protocol.
    """
    versions = {}
    if PREDICTION_SNAPSHOTS.exists():
        with PREDICTION_SNAPSHOTS.open(encoding="utf-8") as stream:
            for line in stream:
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    continue
                key = (str(item.get("date", "")), str(item.get("stadium_number", "")),
                       str(item.get("race_number", "")))
                captured = parse_timestamp(item.get("captured_at"))
                prediction = item.get("prediction") or {}
                if (key[0] >= START_DATE and captured
                        and prediction.get("main_candidates")
                        and prediction.get("backup_candidates")):
                    versions.setdefault(key, []).append((captured, prediction))
    # Fallback only where an archived prediction version is unavailable.
    for row in read_csv(PREDICTIONS):
        key = (str(row.get("date", "")), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        captured = parse_timestamp(row.get("generated_at"))
        if (key[0] >= START_DATE and captured and row.get("main_candidates")
                and row.get("backup_candidates")):
            versions.setdefault(key, []).append((captured, row))
    for key, items in versions.items():
        unique = {}
        for captured, prediction in items:
            signature = (captured.isoformat(),
                         prediction.get("main_candidates", ""),
                         prediction.get("backup_candidates", ""))
            unique[signature] = (captured, prediction)
        versions[key] = sorted(unique.values(), key=lambda pair: pair[0])
    return versions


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
    """Return chronologically ordered official snapshots grouped by race.

    The forward comparison must use the same first complete 12-20 minute
    snapshot window as the frozen historical shadow protocol. Locking the
    first snapshot within 120 minutes would create a timing mismatch.
    """
    found = {}
    if not SNAPSHOTS.exists():
        return found
    with SNAPSHOTS.open(encoding="utf-8") as f:
        for line in f:
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            key = (str(item.get("date", "")), str(item.get("stadium_number", "")),
                   str(item.get("race_number", "")))
            captured = str(item.get("captured_at", ""))
            if not all(key) or not captured:
                continue
            found.setdefault(key, []).append(item)
    for items in found.values():
        items.sort(key=lambda item: str(item.get("captured_at", "")))
    return found


def complete_normal_snapshot(snapshot):
    boats = snapshot.get("boats") or {}
    if set(boats) != set("123456"):
        return False
    return all(
        str(boat.get("start_timing_flag") or "").upper() == "NORMAL"
        and number(boat.get("start_timing_value")) is not None
        and number(boat.get("exhibition_time")) is not None
        and number(boat.get("course_number")) is not None
        for boat in boats.values()
    )


def build_boats(race, snapshot):
    racers = race.get("racers") or {}
    preview = race.get("preview") or {}
    preview_racers = preview.get("racers") or {}
    if {str(k) for k in racers} != set("123456"):
        return None
    boats = {}
    for lane in "123456":
        base = racers.get(lane) or racers.get(int(lane)) or {}
        before = preview_racers.get(lane) or preview_racers.get(int(lane)) or {}
        merged = {**base, **before}
        official = (snapshot.get("boats") or {}).get(lane) or {}
        # Match the frozen official-beforeinfo overlay: course and exhibition time only.
        for field in ("course_number", "exhibition_time"):
            if official.get(field) is not None:
                merged[field] = official[field]
        boats[lane] = merged
    return boats


def rank_scores(boats, field, higher, weight):
    values = []
    for lane, boat in boats.items():
        value = number(boat.get(field))
        if value is not None:
            values.append((lane, value))
    values.sort(key=lambda item: item[1], reverse=higher)
    scores = {}
    index = 0
    total = len(values)
    while index < total:
        end = index + 1
        while end < total and values[end][1] == values[index][1]:
            end += 1
        tied_points = ((total - index) + (total - end + 1)) / 2 * weight
        for lane, _ in values[index:end]:
            scores[lane] = tied_points
        index = end
    return scores


def score_lanes(boats):
    scores = {lane: 0.0 for lane in "123456"}
    metric_count = 0
    metric_weight = 0
    for field, higher, weight in WEIGHTS:
        values = [number(boats[lane].get(field)) for lane in "123456"]
        if sum(v is not None for v in values) < 6:
            continue
        points = rank_scores(boats, field, higher, weight)
        if not points:
            continue
        metric_count += 1
        metric_weight += weight
        for lane, points_value in points.items():
            scores[lane] += points_value
    if metric_count < 3:
        return None
    return scores, metric_count, metric_weight


def main():
    prediction_timeline = load_prediction_timeline()
    existing = read_csv(OUT)
    existing_keys = {
        (r["date"], r["stadium_number"], r["race_number"], r["snapshot_at"])
        for r in existing
    }
    races = load_races()
    snapshots = load_snapshots()
    new_rows = []
    missing_snapshot = missing_race = unavailable = invalid_axis = 0

    for key, prediction_versions in prediction_timeline.items():
        date, venue, race_no = key
        if any(existing_key[:3] == key for existing_key in existing_keys):
            continue
        eligible = []
        for candidate in snapshots.get(key, []):
            captured_at = str(candidate.get("captured_at", ""))
            minutes_left = number(candidate.get("minutes_left"))
            captured_dt = parse_timestamp(captured_at)
            if not captured_dt:
                continue
            if minutes_left is None or not 12.0 <= minutes_left <= 20.0:
                continue
            if not complete_normal_snapshot(candidate):
                continue
            prior_predictions = [(generated, prediction) for generated, prediction in prediction_versions
                                 if generated < captured_dt]
            if not prior_predictions:
                continue
            generated_dt, prediction = prior_predictions[-1]
            eligible.append((captured_dt, candidate, generated_dt, prediction))
        if not eligible:
            missing_snapshot += 1
            continue
        captured_dt, snapshot, generated_dt, prediction = eligible[0]
        captured = str(snapshot.get("captured_at", ""))
        event_key = (*key, captured)
        if any(existing_key[:3] == key for existing_key in existing_keys):
            continue
        if event_key in existing_keys:
            continue
        race = races.get(key)
        if race is None:
            missing_race += 1
            continue
        boats = build_boats(race, snapshot)
        if boats is None:
            unavailable += 1
            continue
        result = score_lanes(boats)
        if result is None:
            unavailable += 1
            continue
        scores, metric_count, metric_weight = result
        baseline_main = [x for x in (prediction.get("main_candidates") or "").split(";") if x]
        fixed_axis = baseline_main[0].split("-")[0] if baseline_main else ""
        if fixed_axis not in "123456" or len(fixed_axis) != 1:
            invalid_axis += 1
            continue

        pairs = []
        for second in "123456":
            if second == fixed_axis:
                continue
            for third in "123456":
                if third in (fixed_axis, second):
                    continue
                pairs.append((2 * scores[second] + scores[third], second, third))
        pairs.sort(key=lambda x: (-x[0], int(x[1]), int(x[2])))
        for rank, (score, second, third) in enumerate(pairs, 1):
            new_rows.append({
                "date": date, "stadium_number": venue, "race_number": race_no,
                "snapshot_at": captured,
                "baseline_generated_at": generated_dt.isoformat(),
                "fixed_axis": fixed_axis, "pair_rank": rank,
                "second_lane": second, "third_lane": third,
                "second_third_score": round(score, 6),
                "conditional_ticket": f"{fixed_axis}-{second}-{third}",
                "scorer_metric_count": metric_count,
                "available_metric_weight": metric_weight,
            })
        existing_keys.add(event_key)

    combined = existing + new_rows
    combined.sort(key=lambda r: (r["date"], r["stadium_number"], r["race_number"],
                                 r["snapshot_at"], int(r["pair_rank"])))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(combined)

    counts = {}
    for row in combined:
        key = (row["date"], row["stadium_number"], row["race_number"], row["snapshot_at"])
        counts[key] = counts.get(key, 0) + 1
    malformed = sum(n != 20 for n in counts.values())
    print(json.dumps({
        "forward_start_date": START_DATE,
        "prediction_source": str(PREDICTIONS),
        "results_or_payouts_used_for_generation": False,
        "candidate_events": len(counts),
        "candidate_rows": len(combined),
        "new_events_this_run": len(new_rows) // 20,
        "new_candidate_rows_this_run": len(new_rows),
        "malformed_events": malformed,
        "missing_snapshot": missing_snapshot,
        "missing_race": missing_race,
        "scorer_unavailable": unavailable,
        "invalid_axis": invalid_axis,
        "policy_frozen_in_this_script": True,
        "outcomes_or_payouts_read": False,
        "live_logic_changed": False,
    }, ensure_ascii=False))
    if malformed:
        raise SystemExit("Forward lock file contains an event without exactly 20 pairs")


if __name__ == "__main__":
    main()
