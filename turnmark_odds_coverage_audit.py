#!/usr/bin/env python3
"""Read-only audit of Turnmark 2026 trifecta-odds coverage."""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import os
import time
from collections import defaultdict
from pathlib import Path

import requests

START = dt.date(2026, 1, 1)
END = dt.date(2026, 12, 6)
BASE = "https://turnmark.github.io/api/v1/2026/{}.json"
OUT = Path("turnmark_odds_audit")
OUT.mkdir(exist_ok=True)
SESSION = requests.Session()
HEADERS = {"User-Agent": "boat-race-auto-research/1.0 (read-only coverage audit)"}

def get_day(day):
    url = BASE.format(day.strftime("%Y%m%d"))
    for attempt in range(4):
        try:
            r = requests.get(url, headers=HEADERS, timeout=60)
            if r.status_code == 404:
                return day.isoformat(), None, "404"
            r.raise_for_status()
            return day.isoformat(), r.json(), ""
        except Exception as exc:
            if attempt == 3:
                return day.isoformat(), None, str(exc)[:300]
            time.sleep(2 ** attempt)

def leaves(tree):
    vals = []
    def walk(node):
        if isinstance(node, dict):
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
        else:
            vals.append(node)
    walk(tree)
    return vals

def main():
    days = []
    d = START
    while d <= END:
        days.append(d)
        d += dt.timedelta(days=1)

    day_rows, race_rows = [], []
    venue = defaultdict(lambda: {"races": 0, "odds_present": 0, "no_odds": 0,
                                 "complete_120": 0, "incomplete": 0,
                                 "positive": 0, "null": 0})
    total = defaultdict(int)
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(get_day, days))

    for day, data, error in results:
        if data is None:
            day_rows.append({"date": day, "status": "missing_or_error", "error": error})
            total["missing_days"] += 1
            continue
        total["published_days"] += 1
        stadiums = data.get("programs", {}).get("stadiums", {})
        day_races = 0
        for stadium, st in stadiums.items():
            races = st.get("races", {})
            for race_no, race in races.items():
                day_races += 1
                total["races"] += 1
                v = venue[str(stadium)]
                v["races"] += 1
                odds = race.get("odds") or {}
                tri = odds.get("trifecta") if isinstance(odds, dict) else None
                vals = leaves(tri) if tri is not None else []
                numeric = [x for x in vals if isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0]
                nulls = sum(x is None for x in vals)
                racers = race.get("racers") or {}
                row = {
                    "date": day, "stadium_number": stadium, "race_number": race_no,
                    "racer_count": len(racers), "odds_present": bool(tri is not None),
                    "positive_trifecta_odds": len(numeric), "null_trifecta_values": nulls,
                    "full_120": len(numeric) == 120, "result_present": bool(race.get("result"))
                }
                race_rows.append(row)
                if tri is None:
                    total["races_no_odds"] += 1
                    v["no_odds"] += 1
                else:
                    total["races_odds_present"] += 1
                    v["odds_present"] += 1
                    total["positive_odds_values"] += len(numeric)
                    total["null_odds_values"] += nulls
                    v["positive"] += len(numeric)
                    v["null"] += nulls
                    if len(numeric) == 120:
                        total["races_full_120"] += 1
                        v["complete_120"] += 1
                    else:
                        total["races_incomplete"] += 1
                        v["incomplete"] += 1
                if race.get("result"):
                    total["races_with_result"] += 1
        day_rows.append({"date": day, "status": "ok", "venues": len(stadiums), "races": day_races})

    with (OUT / "daily.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=sorted({k for row in day_rows for k in row}))
        w.writeheader(); w.writerows(day_rows)
    with (OUT / "races.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(race_rows[0]) if race_rows else [])
        if race_rows: w.writeheader(); w.writerows(race_rows)
    with (OUT / "venues.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["stadium_number"] + list(next(iter(venue.values())).keys()))
        w.writeheader()
        for stadium, stats in sorted(venue.items(), key=lambda x: int(x[0])):
            w.writerow({"stadium_number": stadium, **stats})

    summary = {
        "period": {"start": START.isoformat(), "end": END.isoformat()},
        "expected_days": len(days),
        "published_days": total["published_days"],
        "missing_or_error_days": total["missing_days"],
        "race_totals": dict(total),
        "venue_totals": {k: v for k, v in sorted(venue.items(), key=lambda x: int(x[0]))},
        "method": "A trifecta board is counted complete when 120 positive numeric combinations exist. Nulls and absent trifecta objects are reported separately. No prediction or payout data is used as model input."
    }
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
