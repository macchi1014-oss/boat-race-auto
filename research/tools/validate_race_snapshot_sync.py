#!/usr/bin/env python3
"""Research-only validator for copied race snapshot JSONL partitions.

This tool is deliberately outside the production prediction path. It checks byte
identity between source and destination, row structure, ticket shape, duplicate
race keys, and capture freshness. It never edits either input.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

LANES = {"1", "2", "3", "4", "5", "6"}
TICKET_RE = re.compile(r"^[1-6]-[1-6]-[1-6]$")
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_time(value: object) -> datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp is not a string")
    return datetime.strptime(value, TIME_FORMAT)


def validate_row(row: object, line_no: int, expected_date: str | None):
    errors: list[str] = []
    if not isinstance(row, dict):
        return ["row is not an object"], None

    required = ("date", "stadium_number", "race_number", "captured_at", "closed_at")
    for key in required:
        if row.get(key) in (None, ""):
            errors.append(f"missing {key}")

    if expected_date and row.get("date") != expected_date:
        errors.append(f"date mismatch: {row.get('date')} != {expected_date}")

    key = None
    try:
        key = (str(row["date"]), str(row["stadium_number"]), str(row["race_number"]))
    except KeyError:
        pass

    try:
        captured = parse_time(row.get("captured_at"))
        closed = parse_time(row.get("closed_at"))
        if captured >= closed:
            errors.append("captured_at is not earlier than closed_at")
        minutes_to_close = (closed - captured).total_seconds() / 60
    except (ValueError, TypeError):
        minutes_to_close = None
        errors.append("invalid captured_at/closed_at format")

    racers = row.get("racers")
    if not isinstance(racers, dict) or set(racers) != LANES:
        errors.append("racers must contain exactly lane keys 1..6")
    else:
        racer_ids = []
        for lane in sorted(LANES):
            racer = racers.get(lane)
            if not isinstance(racer, dict) or racer.get("number") in (None, ""):
                errors.append(f"racer ID missing for lane {lane}")
            else:
                racer_ids.append(str(racer["number"]))
        if len(racer_ids) == 6 and len(set(racer_ids)) != 6:
            errors.append("racer IDs are not unique")

    prediction = row.get("prediction")
    if not isinstance(prediction, dict):
        errors.append("prediction object missing")
        prediction = {}
    groups = []
    for field in ("main_candidates", "backup_candidates"):
        raw = prediction.get(field)
        tickets = raw.split(";") if isinstance(raw, str) and raw else []
        if len(tickets) != 3:
            errors.append(f"{field} must contain exactly 3 tickets")
        if any(not TICKET_RE.fullmatch(ticket) or len(set(ticket.split("-"))) != 3
               for ticket in tickets):
            errors.append(f"{field} contains malformed ticket")
        if len(set(tickets)) != len(tickets):
            errors.append(f"{field} contains duplicate tickets")
        groups.extend(tickets)
    if len(groups) == 6 and len(set(groups)) != 6:
        errors.append("main/backup tickets are not six unique combinations")

    return errors, (key, minutes_to_close)


def validate(source: Path, destination: Path, expected_date: str | None):
    if not source.is_file() or not destination.is_file():
        raise FileNotFoundError("source and destination must both be files")

    source_hash = sha256(source)
    destination_hash = sha256(destination)
    byte_identical = source.stat().st_size == destination.stat().st_size and source_hash == destination_hash

    errors: list[dict] = []
    race_keys = set()
    event_keys = Counter()
    freshness = {"under_5m": 0, "5_to_20m": 0, "20_to_60m": 0, "60m_or_more": 0}
    valid_rows = 0
    total_rows = 0
    with destination.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                errors.append({"line": line_no, "errors": ["blank JSONL line"]})
                continue
            total_rows += 1
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append({"line": line_no, "errors": [f"invalid JSON: {exc.msg}"]})
                continue
            row_errors, metadata = validate_row(row, line_no, expected_date)
            if metadata:
                key, minutes = metadata
                if key:
                    race_keys.add(key)
                    event_keys[(key, str(row.get("captured_at", "")))] += 1
                if minutes is not None:
                    if minutes < 5:
                        freshness["under_5m"] += 1
                    elif minutes < 20:
                        freshness["5_to_20m"] += 1
                    elif minutes < 60:
                        freshness["20_to_60m"] += 1
                    else:
                        freshness["60m_or_more"] += 1
            if row_errors:
                errors.append({"line": line_no, "errors": row_errors})
            else:
                valid_rows += 1

    duplicate_events = [
        {"race_key": list(key[0]), "captured_at": key[1], "count": count}
        for key, count in event_keys.items() if count > 1
    ]
    if duplicate_events:
        errors.append({"line": None, "errors": [f"{len(duplicate_events)} duplicate race+capture event keys"]})
    if not byte_identical:
        errors.append({"line": None, "errors": ["source/destination byte hash mismatch"]})

    report = {
        "source": str(source),
        "destination": str(destination),
        "source_sha256": source_hash,
        "destination_sha256": destination_hash,
        "byte_identical": byte_identical,
        "source_bytes": source.stat().st_size,
        "destination_bytes": destination.stat().st_size,
        "total_rows": total_rows,
        "valid_rows": valid_rows,
        "unique_race_keys": len(race_keys),
        "duplicate_race_capture_events": duplicate_events,
        "freshness_minutes_to_close": freshness,
        "error_count": len(errors),
        "errors": errors,
        "eligible_for_shadow_import": byte_identical and not errors and total_rows > 0,
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--destination", required=True, type=Path)
    parser.add_argument("--date", help="Expected YYYY-MM-DD date for every row")
    args = parser.parse_args()
    try:
        report = validate(args.source, args.destination, args.date)
    except (OSError, ValueError) as exc:
        print(json.dumps({"eligible_for_shadow_import": False, "fatal_error": str(exc)}, indent=2))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["eligible_for_shadow_import"] else 1


if __name__ == "__main__":
    sys.exit(main())
