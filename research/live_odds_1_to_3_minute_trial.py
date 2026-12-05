#!/usr/bin/env python3
"""Research-only live trial timed to capture official odds 1-3 minutes before deadline.

The job selects the nearest upcoming race, waits until approximately 2.5 minutes
before its deadline, then uses the production DOM parser. Writes only to isolated
research files and never touches live predictions or production odds snapshots.
"""
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from official_trifecta_odds_snapshot import API_URL, JST, fetch_odds, parse_datetime

OUT = Path("data/research_odds_1_to_3_minute_trial.jsonl")
DIAG = Path("data/research_odds_1_to_3_minute_trial_diagnostics.json")
TARGET_REMAINING_SECONDS = 150
MIN_INITIAL_LEAD_SECONDS = 180
MAX_LOOKAHEAD_MINUTES = 12


def save_diag(diag):
    diag["completed_at"] = datetime.now(JST).isoformat(timespec="seconds")
    DIAG.parent.mkdir(parents=True, exist_ok=True)
    DIAG.write_text(json.dumps(diag, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(diag, ensure_ascii=False, indent=2))


def main():
    now = datetime.now(JST)
    diag = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "production_snapshot_file_untouched": True,
        "captured_at": now.isoformat(timespec="seconds"),
        "target_remaining_seconds": TARGET_REMAINING_SECONDS,
        "target_window_minutes": {"lower_exclusive": 1, "upper_inclusive": 3},
        "max_lookahead_minutes": MAX_LOOKAHEAD_MINUTES,
        "scheduled_races_seen": 0,
        "nearest_upcoming_races": [],
        "selected_race": None,
        "wait_seconds": 0,
        "attempted": 0,
        "saved": 0,
        "errors": [],
    }
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (compatible; BoatRaceResearch/1.0)",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ja,en-US;q=0.8",
    })
    try:
        response = session.get(API_URL, timeout=20)
        response.raise_for_status()
        payload = response.json()
    except Exception as exc:
        diag["api_error"] = f"{type(exc).__name__}: {exc}"
        save_diag(diag)
        return

    upcoming = []
    stadiums = (payload.get("programs") or {}).get("stadiums") or {}
    for stadium_key, stadium_data in stadiums.items():
        for race_key, race in ((stadium_data or {}).get("races") or {}).items():
            deadline = parse_datetime(race.get("closed_at"))
            if deadline is None:
                continue
            left = (deadline - now).total_seconds()
            if left > 0:
                upcoming.append((deadline, str(race.get("date") or now.strftime("%Y-%m-%d")),
                                 int(race.get("stadium_number") or stadium_key),
                                 int(race.get("race_number") or race_key), left))
    upcoming.sort(key=lambda item: item[0])
    diag["scheduled_races_seen"] = len(upcoming)
    diag["nearest_upcoming_races"] = [
        {"date": d, "stadium_number": st, "race_number": rn,
         "closed_at": deadline.isoformat(timespec="seconds"),
         "minutes_to_deadline": round(left / 60, 3)}
        for deadline, d, st, rn, left in upcoming[:5]
    ]

    eligible = [item for item in upcoming
                if MIN_INITIAL_LEAD_SECONDS < item[4] <= MAX_LOOKAHEAD_MINUTES * 60]
    if not eligible:
        diag["reason_no_capture"] = "No upcoming race within the timed-trial lookahead."
        save_diag(diag)
        return

    deadline, date_value, stadium, race_no, initial_left = eligible[0]
    target_at = deadline - timedelta(seconds=TARGET_REMAINING_SECONDS)
    wait_seconds = max(0, (target_at - datetime.now(JST)).total_seconds())
    diag["selected_race"] = {
        "date": date_value, "stadium_number": stadium, "race_number": race_no,
        "closed_at": deadline.isoformat(timespec="seconds"),
        "initial_minutes_to_deadline": round(initial_left / 60, 3),
        "target_capture_at": target_at.isoformat(timespec="seconds"),
    }
    diag["wait_seconds"] = round(wait_seconds, 1)
    if wait_seconds > 0:
        time.sleep(wait_seconds)

    diag["attempted"] = 1
    started = datetime.now(JST)
    diag["minutes_to_deadline_at_request_start"] = round(
        (deadline - started).total_seconds() / 60, 3
    )
    try:
        odds, http = fetch_odds(session, date_value.replace("-", ""), stadium, race_no)
        captured = datetime.now(JST)
        record = {
            "research_only": True,
            "date": date_value,
            "stadium_number": stadium,
            "race_number": race_no,
            "closed_at": deadline.isoformat(timespec="seconds"),
            "request_started_at": started.isoformat(timespec="seconds"),
            "captured_at": captured.isoformat(timespec="seconds"),
            "minutes_to_deadline_at_request_start": round((deadline-started).total_seconds()/60, 3),
            "minutes_to_deadline_after_response": round((deadline-captured).total_seconds()/60, 3),
            "http_status": http.status_code,
            "response_seconds": round(http.elapsed.total_seconds(), 3),
            "combination_count": len(odds),
            "mapping_verified": len(odds) == 120,
        }
        diag["race_result"] = record
        if record["mapping_verified"]:
            OUT.parent.mkdir(parents=True, exist_ok=True)
            with OUT.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\\n")
            diag["saved"] = 1
    except Exception as exc:
        diag["errors"].append({
            "date": date_value, "stadium_number": stadium, "race_number": race_no,
            "error": f"{type(exc).__name__}: {exc}",
        })
    save_diag(diag)


if __name__ == "__main__":
    main()
