"""Lightweight research-only capture of near-deadline race snapshots."""
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

JST = ZoneInfo("Asia/Tokyo")
API_URL = "https://boatraceopenapi.github.io/api/v1/today.json"
OUT = Path("data/race_snapshots_fast.jsonl")
WINDOW_MINUTES = 35
REPEAT_MINUTES = 4


def parse_dt(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JST)
        return dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def main():
    now = datetime.now(JST)
    response = requests.get(API_URL, timeout=20)
    response.raise_for_status()
    data = response.json()
    stadiums = data.get("programs", {}).get("stadiums", {}) or {}

    latest = {}
    if OUT.exists():
        with OUT.open(encoding="utf-8") as handle:
            for line in handle:
                try:
                    old = json.loads(line)
                    key = (str(old["date"]), str(old["stadium_number"]), str(old["race_number"]))
                    previous = latest.get(key)
                    captured = parse_dt(old.get("captured_at"))
                    if captured and (previous is None or captured > previous[0]):
                        latest[key] = (captured, old.get("signature", ""))
                except (json.JSONDecodeError, KeyError):
                    continue

    records = []
    for stadium_no, stadium in stadiums.items():
        for race_no, race in (stadium.get("races") or {}).items():
            deadline = parse_dt(race.get("closed_at"))
            if deadline is None:
                continue
            minutes_left = (deadline - now).total_seconds() / 60
            if not 0 < minutes_left <= WINDOW_MINUTES:
                continue

            date = str(race.get("date", now.strftime("%Y-%m-%d")))
            key = (date, str(stadium_no), str(race_no))
            payload = {
                "date": date,
                "stadium_number": str(stadium_no),
                "race_number": str(race_no),
                "closed_at": race.get("closed_at", ""),
                "racers": race.get("racers") or {},
                "preview": race.get("preview") or {},
            }
            signature = hashlib.sha256(
                json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
            ).hexdigest()
            previous = latest.get(key)
            should_record = previous is None or previous[1] != signature
            if previous and not should_record:
                should_record = now - previous[0] >= timedelta(minutes=REPEAT_MINUTES)
            if not should_record:
                continue

            record = {
                **payload,
                "captured_at": now.isoformat(timespec="seconds"),
                "signature": signature,
                "capture_source": "lightweight_near_deadline",
            }
            records.append(record)
            latest[key] = (now, signature)

    OUT.parent.mkdir(exist_ok=True)
    if records:
        with OUT.open("a", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"軽量・締切35分以内スナップショット: {len(records)}件")
    print("研究専用。本番予想ロジック・予想結果には変更なし。")


if __name__ == "__main__":
    main()
