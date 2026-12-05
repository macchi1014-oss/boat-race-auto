#!/usr/bin/env python3
"""One-shot live trial for the incremental 1-3 minute deadline window.

Only captures races with 1 < minutes_to_deadline <= 3. Writes to a separate
research JSONL file; never touches the production snapshot file or predictions.
"""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
import sys

# The script lives under research/, while the shared collector is at repo root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from official_trifecta_odds_snapshot import API_URL, JST, fetch_odds, parse_datetime

OUT = Path("data/research_odds_1_to_3_minute_trial.jsonl")
DIAG = Path("data/research_odds_1_to_3_minute_trial_diagnostics.json")
MAX_TRIAL_RACES = 2


def main():
    now = datetime.now(JST)
    diag = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "production_snapshot_file_untouched": True,
        "captured_at": now.isoformat(timespec="seconds"),
        "target_window_minutes": {"lower_exclusive": 1, "upper_inclusive": 3},
        "max_trial_races": MAX_TRIAL_RACES,
        "scheduled_races_seen": 0,
        "nearest_upcoming_races": [],
        "eligible_races": 0,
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
        DIAG.write_text(json.dumps(diag, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        print(json.dumps(diag, ensure_ascii=False))
        return

    candidates = []
    upcoming = []
    stadiums = (payload.get("programs") or {}).get("stadiums") or {}
    for stadium_key, stadium_data in stadiums.items():
        for race_key, race in ((stadium_data or {}).get("races") or {}).items():
            deadline = parse_datetime(race.get("closed_at"))
            if deadline is None:
                continue
            left = (deadline - now).total_seconds() / 60
            if left > 0:
                upcoming.append((deadline, str(race.get("date") or now.strftime("%Y-%m-%d")),
                                 int(race.get("stadium_number") or stadium_key),
                                 int(race.get("race_number") or race_key), left))
            if 1 < left <= 3:
                candidates.append((deadline, str(race.get("date") or now.strftime("%Y-%m-%d")),
                                  int(race.get("stadium_number") or stadium_key),
                                  int(race.get("race_number") or race_key)))
    candidates.sort(key=lambda item: item[0])
    upcoming.sort(key=lambda item: item[0])
    diag["scheduled_races_seen"] = len(upcoming)
    diag["nearest_upcoming_races"] = [
        {
            "date": date_value,
            "stadium_number": stadium,
            "race_number": race_no,
            "closed_at": deadline.isoformat(timespec="seconds"),
            "minutes_to_deadline": round(left, 3),
        }
        for deadline, date_value, stadium, race_no, left in upcoming[:5]
    ]
    diag["eligible_races"] = len(candidates)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    for deadline, date_value, stadium, race_no in candidates[:MAX_TRIAL_RACES]:
        diag["attempted"] += 1
        started = datetime.now(JST)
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
            if record["mapping_verified"]:
                with OUT.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":"))+"\n")
                diag["saved"] += 1
            diag.setdefault("race_results", []).append(record)
        except Exception as exc:
            diag["errors"].append({
                "date": date_value, "stadium_number": stadium, "race_number": race_no,
                "error": f"{type(exc).__name__}: {exc}",
            })
    diag["completed_at"] = datetime.now(JST).isoformat(timespec="seconds")
    DIAG.write_text(json.dumps(diag, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(diag, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
