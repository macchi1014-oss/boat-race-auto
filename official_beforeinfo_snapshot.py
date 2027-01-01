#!/usr/bin/env python3
"""Research-only capture of official BOAT RACE pre-race exhibition information."""
import json
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

from snapshot_storage import latest_by_race, append_snapshot_rows

from exhibition_time_st_interaction_research import (
    DATA as AUDIT_DATA, build_frozen_forecasts, dt as audit_dt,
    key as audit_key, rows as audit_rows,
)

JST = ZoneInfo("Asia/Tokyo")
API_URL = "https://boatraceopenapi.github.io/api/v1/today.json"
BASE_URL = "https://www.boatrace.jp/owpc/pc/race/beforeinfo"
OUT = Path("data/official_beforeinfo_snapshots.jsonl")
DIAG = Path("data/official_beforeinfo_capture_diagnostics.json")
WINDOW_MINUTES = 35  # Avoid polling races long before official preview fields are normally published; retry inside the final 35 minutes.
REPEAT_MINUTES = 4
REQUEST_INTERVAL = 1.0
PROBE_DATE = "20261203"
PROBE_STADIUM = 19
PROBE_RACE = 12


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


def number(value):
    match = re.search(r"-?(?:\d+(?:\.\d*)?|\.\d+)", str(value or "").replace(",", ""))
    if not match:
        return None
    try:
        return float(match.group(0))
    except ValueError:
        return None


def parse_st(value):
    raw = " ".join(str(value or "").split()).upper()
    if not raw:
        return None, raw
    if raw.startswith("L"):
        return None, raw
    if raw.startswith("F"):
        parsed = number(raw[1:])
        return (-parsed if parsed is not None else None), raw
    parsed = number(raw)
    return parsed, raw


def parse_st_fields(value):
    """Separate the numeric ST magnitude from F/L status; preserve legacy value."""
    legacy_value, raw = parse_st(value)
    flag = (
        "F" if raw.startswith("F") else
        "L" if raw.startswith("L") else
        "NORMAL" if legacy_value is not None else "UNKNOWN"
    )
    value_number = (
        abs(legacy_value) if legacy_value is not None and flag == "F"
        else legacy_value
    )
    return legacy_value, value_number, flag, raw or None


def browser_headers(now):
    anchor = datetime(2026, 8, 7, tzinfo=JST)
    major = 149 + max(0, (now.date() - anchor.date()).days // 28) + 2
    return {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            f"(KHTML, like Gecko) Chrome/{major}.0.0.0 Safari/537.36"
        ),
        "Accept": (
            "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,"
            "image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7"
        ),
        "Accept-Language": "ja,en-US;q=0.9,en;q=0.8",
        "Cache-Control": "max-age=0",
        "Upgrade-Insecure-Requests": "1",
        "Sec-CH-UA": (
            f'"Google Chrome";v="{major}", "Chromium";v="{major}", "Not)A;Brand";v="24"'
        ),
        "Sec-CH-UA-Platform": '"Windows"',
        "Sec-CH-UA-Mobile": "?0",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-User": "?1",
        "Sec-Fetch-Dest": "document",
        "Priority": "u=0, i",
    }


def fetch_preview(session, date8, stadium, race_no, now):
    url = BASE_URL
    params = {"hd": date8, "jcd": f"{int(stadium):02d}", "rno": str(int(race_no))}
    session.cookies.clear()
    response = session.get(url, params=params, timeout=22)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or response.encoding or "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")
    exhibition_table = soup.select_one("table.is-w748")
    start_table = soup.select_one("table.is-w238")
    if exhibition_table is None or start_table is None:
        raise ValueError(
            f"official page structure missing: is-w748={exhibition_table is not None}, "
            f"is-w238={start_table is not None}, html_chars={len(response.text)}"
        )

    boats = {str(n): {
        "entry_number": n, "course_number": None, "exhibition_course_number": None,
        "start_table_course_number": None, "start_timing": None,
        "start_timing_source": None, "start_timing_value": None,
        "start_timing_flag": "UNKNOWN", "weight": None, "exhibition_time": None,
        "tilt_adjustment": None, "propeller": None,
    } for n in range(1, 7)}

    for tbody in exhibition_table.find_all("tbody", recursive=False):
        tr = tbody.find("tr", recursive=False)
        if tr is None:
            continue
        cells = tr.find_all("td", recursive=False)
        if len(cells) < 6:
            continue
        entry = number(cells[0].get_text(" ", strip=True))
        if entry is None or int(entry) not in range(1, 7):
            continue
        boat = boats[str(int(entry))]
        # Current official DOM layout:
        # number, photo, racer, weight, F/L marker, exhibition time,
        # tilt, propeller, "R", course number. Older layouts may be shorter.
        boat["weight"] = number(cells[3].get_text(" ", strip=True)) if len(cells) > 3 else None
        # The official table has changed column layouts over time. Identify
        # exhibition time by its physical range (normally 6.0-8.0 seconds),
        # not by a fixed td index: the current page can place it in cell 4
        # even when the row contains 10+ cells. Never accept tilt/placeholder
        # values such as 0.0 or -0.5 as an exhibition time.
        boat["exhibition_start_flag"] = None
        exhibition_index = None
        exhibition_value = None
        for candidate_index in range(4, min(len(cells), 8)):
            candidate_text = cells[candidate_index].get_text(" ", strip=True).strip()
            candidate_upper = candidate_text.upper()
            if candidate_upper.startswith(("F", "L")):
                boat["exhibition_start_flag"] = candidate_upper
            candidate_value = number(candidate_text)
            if candidate_value is not None and 6.0 <= candidate_value <= 8.0:
                exhibition_index = candidate_index
                exhibition_value = candidate_value
                break
        boat["exhibition_time"] = exhibition_value
        current_layout = len(cells) >= 10
        tilt_index = (exhibition_index + 1) if exhibition_index is not None else (6 if current_layout else 5)
        propeller_index = tilt_index + 1
        boat["tilt_adjustment"] = (
            number(cells[tilt_index].get_text(" ", strip=True))
            if len(cells) > tilt_index else None
        )
        boat["propeller"] = (
            cells[propeller_index].get_text(" ", strip=True)
            if len(cells) > propeller_index else None
        )
        # Course assignment is rendered in the final cell of the racer row
        # (e.g. the cell following the "R" label); it is not the boat number.
        course_value = None
        if len(cells) >= 10:
            course_value = number(cells[9].get_text(" ", strip=True))
        elif len(cells) >= 8:
            course_value = number(cells[-1].get_text(" ", strip=True))
        if course_value is not None and int(course_value) in range(1, 7):
            boat["exhibition_course_number"] = int(course_value)
            boat["course_number"] = int(course_value)

    start_body = start_table.find("tbody")
    start_rows = start_body.find_all("tr", recursive=False) if start_body else []
    for course, tr in enumerate(start_rows, 1):
        number_node = tr.select_one(".table1_boatImage1Number")
        time_node = tr.select_one(".table1_boatImage1Time")
        entry = number(number_node.get_text(" ", strip=True)) if number_node else None
        if entry is None or int(entry) not in range(1, 7):
            continue
        boat = boats[str(int(entry))]
        boat["start_table_course_number"] = course
        boat["course_number"] = course
        st, st_value, st_flag, raw_st = parse_st_fields(
            time_node.get_text(" ", strip=True) if time_node else ""
        )
        boat["start_timing"] = st  # Legacy signed value retained for backward compatibility.
        boat["start_timing_source"] = raw_st
        boat["start_timing_value"] = st_value
        boat["start_timing_flag"] = st_flag

    # Preserve compact DOM diagnostics when the official page loads but selectors
    # no longer match its preview markup. This is research-only and stores no full page.
    if not any(field_counts(boats).values()):
        def preview_rows(table, limit=2):
            rows = table.select("tbody tr")[:limit]
            return [
                {
                    "text": row.get_text(" ", strip=True)[:500],
                    "html": str(row)[:1200],
                    "cells": [
                        {
                            "text": cell.get_text(" ", strip=True)[:120],
                            "classes": cell.get("class", []),
                        }
                        for cell in row.find_all(["th", "td"], recursive=False)[:10]
                    ],
                }
                for row in rows
            ]

        debug = {
            "html_chars": len(response.text),
            "page_title": soup.title.get_text(" ", strip=True)[:200] if soup.title else None,
            "exhibition_table_classes": exhibition_table.get("class", []),
            "exhibition_tbody_count": len(exhibition_table.find_all("tbody", recursive=False)),
            "exhibition_rows": preview_rows(exhibition_table),
            "start_table_classes": start_table.get("class", []),
            "start_tbody_count": len(start_table.find_all("tbody")),
            "start_row_count": len(start_rows),
            "start_number_selector_count": len(start_table.select(".table1_boatImage1Number")),
            "start_time_selector_count": len(start_table.select(".table1_boatImage1Time")),
            "start_rows": preview_rows(start_table),
        }
        raise ValueError(
            "official page loaded but no preview values were parsed; DOM="
            + json.dumps(debug, ensure_ascii=False, separators=(",", ":"))
        )

    counts = field_counts(boats)
    incomplete = (
        counts["exhibition_time"] != 6
        or counts["exhibition_course_number"] != 6
        or counts["start_table_course_number"] != 6
        or counts["course_number"] != 6
        or counts["start_timing"] != 6
    )
    parse_diagnostics = None
    if incomplete:
        def compact_cells(row, limit=12):
            return [
                {
                    "text": cell.get_text(" ", strip=True)[:120],
                    "classes": cell.get("class", []),
                }
                for cell in row.find_all(["th", "td"], recursive=False)[:limit]
            ]

        exhibition_rows = []
        for tbody in exhibition_table.find_all("tbody", recursive=False):
            tr = tbody.find("tr", recursive=False)
            if tr is None:
                continue
            cells = tr.find_all("td", recursive=False)
            entry = number(cells[0].get_text(" ", strip=True)) if cells else None
            if entry is not None and int(entry) in range(1, 7):
                exhibition_rows.append({
                    "entry_number": int(entry),
                    "cells": compact_cells(tr),
                })
        start_rows_diag = []
        for course, tr in enumerate(start_rows, 1):
            number_node = tr.select_one(".table1_boatImage1Number")
            entry = number(number_node.get_text(" ", strip=True)) if number_node else None
            if entry is not None and int(entry) in range(1, 7):
                time_node = tr.select_one(".table1_boatImage1Time")
                start_rows_diag.append({
                    "course_row": course,
                    "entry_number": int(entry),
                    "row_text": tr.get_text(" ", strip=True)[:300],
                    "boat_number_text": number_node.get_text(" ", strip=True)[:80],
                    "start_time_text": time_node.get_text(" ", strip=True)[:80] if time_node else None,
                    "cells": compact_cells(tr),
                })
        parse_diagnostics = {
            "reason": "partial_preview_parse",
            "field_counts": counts,
            "boats": {
                str(n): {
                    "exhibition_course_number": boats[str(n)]["exhibition_course_number"],
                    "start_table_course_number": boats[str(n)]["start_table_course_number"],
                    "exhibition_time": boats[str(n)]["exhibition_time"],
                    "start_timing_source": boats[str(n)]["start_timing_source"],
                    "start_timing_flag": boats[str(n)]["start_timing_flag"],
                }
                for n in range(1, 7)
            },
            "exhibition_rows": exhibition_rows,
            "start_rows": start_rows_diag,
        }

    edge = response.headers.get("server-timing", "")
    return {
        "boats": boats,
        "field_counts": counts,
        "parse_diagnostics": parse_diagnostics,
        "http_status": response.status_code,
        "response_seconds": round(response.elapsed.total_seconds(), 3),
        "server_timing": edge,
        "html_chars": len(response.text),
    }


def field_counts(boats):
    return {
        "exhibition_time": sum(boats[str(n)]["exhibition_time"] is not None for n in range(1, 7)),
        "course_number": sum(boats[str(n)]["course_number"] is not None for n in range(1, 7)),
        "exhibition_course_number": sum(boats[str(n)]["exhibition_course_number"] is not None for n in range(1, 7)),
        "start_table_course_number": sum(boats[str(n)]["start_table_course_number"] is not None for n in range(1, 7)),
        "start_timing": sum(boats[str(n)]["start_timing"] is not None for n in range(1, 7)),
        "start_timing_value": sum(boats[str(n)]["start_timing_value"] is not None for n in range(1, 7)),
        "start_timing_f_flag": sum(boats[str(n)]["start_timing_flag"] == "F" for n in range(1, 7)),
        "start_timing_l_flag": sum(boats[str(n)]["start_timing_flag"] == "L" for n in range(1, 7)),
    }


def load_latest(date_filter=None):
    latest = {}
    for key, item in latest_by_race("official", date_filter=date_filter).items():
        captured = parse_dt(item.get("captured_at"))
        if captured:
            latest[key] = captured
    return latest


def run_probe(session, now):
    probe = {
        "date": "2026-12-03", "stadium_number": PROBE_STADIUM,
        "race_number": PROBE_RACE, "probe_only": True,
    }
    try:
        result = fetch_preview(session, PROBE_DATE, PROBE_STADIUM, PROBE_RACE, now)
        counts = field_counts(result["boats"])
        probe.update({
            "success": counts["exhibition_time"] == 6 and counts["start_timing"] == 6
                       and counts["course_number"] == 6,
            "field_counts": counts,
            "boat5_exhibition_time": result["boats"]["5"]["exhibition_time"],
            "boat5_start_timing": result["boats"]["5"]["start_timing"],
            "http_status": result["http_status"],
            "response_seconds": result["response_seconds"],
            "server_timing": result["server_timing"],
            "html_chars": result["html_chars"],
        })
    except Exception as exc:
        probe.update({"success": False, "error": f"{type(exc).__name__}: {exc}"})
    return probe


def main():
    now = datetime.now(JST)
    session = requests.Session()
    session.headers.update(browser_headers(now))
    previous = {}
    if DIAG.exists():
        try:
            previous = json.loads(DIAG.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            previous = {}

    probe = previous.get("historical_probe")
    if not isinstance(probe, dict) or not probe.get("success"):
        probe = run_probe(session, now)
        time.sleep(REQUEST_INTERVAL)

    try:
        response = requests.get(API_URL, timeout=20)
        response.raise_for_status()
        payload = response.json()
    except Exception as exc:
        diagnostics = {
            "research_only": True, "does_not_change_live_predictions": True,
            "captured_at": now.isoformat(timespec="seconds"),
            "historical_probe": probe, "api_error": f"{type(exc).__name__}: {exc}",
            "races_attempted": 0, "new_records": 0,
        }
        DIAG.parent.mkdir(parents=True, exist_ok=True)
        DIAG.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(diagnostics, ensure_ascii=False))
        return

    latest = load_latest(now.strftime("%Y%m%d"))
    attempts, saved, complete = 0, 0, 0
    errors, not_ready, counts_total = [], [], {
        "exhibition_time": 0, "course_number": 0, "exhibition_course_number": 0,
        "start_table_course_number": 0, "start_timing": 0, "start_timing_value": 0, "start_timing_f_flag": 0, "start_timing_l_flag": 0,
    }
    records = []
    date_today = now.strftime("%Y-%m-%d")
    stadiums = (payload.get("programs") or {}).get("stadiums") or {}
    race_count = valid_deadline_count = in_window_count = 0
    minutes_left_values = []
    sample_window_races = []

    for stadium_key, stadium_data in stadiums.items():
        for race_key, race in ((stadium_data or {}).get("races") or {}).items():
            race_count += 1
            deadline = parse_dt(race.get("closed_at"))
            if deadline is None:
                continue
            valid_deadline_count += 1
            minutes_left = (deadline - now).total_seconds() / 60
            if not 0 < minutes_left <= WINDOW_MINUTES:
                continue
            in_window_count += 1
            minutes_left_values.append(round(minutes_left, 2))
            if len(sample_window_races) < 10:
                sample_window_races.append({
                    "date": race.get("date", ""),
                    "stadium_number": str(race.get("stadium_number") or stadium_key),
                    "race_number": str(race.get("race_number") or race_key),
                    "minutes_left": round(minutes_left, 2),
                })
            date_str = str(race.get("date") or date_today)
            date8 = date_str.replace("-", "")
            stadium = int(race.get("stadium_number") or stadium_key)
            race_no = int(race.get("race_number") or race_key)
            key = (date_str, str(stadium), str(race_no))
            if key in latest and now - latest[key] < timedelta(minutes=REPEAT_MINUTES):
                continue
            attempts += 1
            try:
                result = fetch_preview(session, date8, stadium, race_no, now)
                boats = result["boats"]
                counts = field_counts(boats)
                if not any(counts.values()):
                    raise ValueError("official page loaded but no preview values were parsed")
                record = {
                    "date": date_str, "stadium_number": stadium, "race_number": race_no,
                    "closed_at": deadline.isoformat(), "captured_at": now.isoformat(timespec="seconds"),
                    "minutes_left": round(minutes_left, 2), "source": "boatrace.jp/owpc/pc/race/beforeinfo",
                    "boats": boats, "field_counts": counts,
                    "parse_diagnostics": result.get("parse_diagnostics"),
                    "all_six_exhibition_times": counts["exhibition_time"] == 6,
                    "all_six_courses": counts["course_number"] == 6,
                    "all_six_start_timings": counts["start_timing"] == 6,
                    "response_seconds": result["response_seconds"],
                    "server_timing": result["server_timing"],
                }
                records.append(record)
                saved += 1
                complete += int(counts["exhibition_time"] == 6 and counts["course_number"] == 6
                                 and counts["start_timing"] == 6)
                for field, value in counts.items():
                    counts_total[field] += value
                latest[key] = now
            except Exception as exc:
                message = str(exc)
                if "official page loaded but no preview values were parsed" in message:
                    # The official page can be available before exhibition/start fields are published.
                    # Keep this separate from parser/network failures; the next 5-minute run retries it.
                    not_ready.append({
                        "date": date_str, "stadium_number": stadium, "race_number": race_no,
                        "reason": "preview_fields_not_yet_available_or_unrecognized",
                        # Keep a bounded DOM diagnostic so an empty official preview
                        # can be distinguished from a parser/selector regression.
                        "detail": message[:2200],
                    })
                else:
                    errors.append({
                        "date": date_str, "stadium_number": stadium, "race_number": race_no,
                        "error": f"{type(exc).__name__}: {message[:500]}",
                    })
            time.sleep(REQUEST_INTERVAL)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    if records:
        append_snapshot_rows("official", records)

    # Freeze the exhibition-time x official-ST shadow at capture time,
    # while the race is still ahead. The ledger is append-only and research-only.
    if records:
        prediction_rows = audit_rows(AUDIT_DATA + "/predictions.csv")
        predictions = {}
        for prediction in prediction_rows:
            generated = audit_dt(prediction.get("generated_at"))
            deadline = audit_dt(prediction.get("closed_at"))
            if not generated or not deadline or generated >= deadline:
                continue
            race_key = audit_key(prediction)
            if race_key not in predictions or generated > predictions[race_key][0]:
                predictions[race_key] = (generated, prediction)
        snapshots = {}
        for record in records:
            captured = audit_dt(record.get("captured_at"))
            if captured:
                snapshots.setdefault(audit_key(record), []).append((captured, record))
        frozen = build_frozen_forecasts(predictions, snapshots)
        print(json.dumps({
            "frozen_forecast_ledger_rows": len(frozen),
            "frozen_forecast_ledger_path": AUDIT_DATA + "/exhibition_time_st_frozen_forecasts.csv",
        }, ensure_ascii=False))

    diagnostics = {
        "research_only": True, "does_not_change_live_predictions": True,
        "strictly_pre_deadline_snapshots_only": True,
        "captured_at": now.isoformat(timespec="seconds"),
        "source": "boatrace.jp/owpc/pc/race/beforeinfo",
        "window_minutes": WINDOW_MINUTES, "historical_probe": probe,
        "stadium_count": len(stadiums), "race_count": race_count,
        "valid_deadline_count": valid_deadline_count,
        "races_in_window_count": in_window_count,
        "minutes_left_min": min(minutes_left_values) if minutes_left_values else None,
        "minutes_left_max": max(minutes_left_values) if minutes_left_values else None,
        "sample_window_races": sample_window_races,
        "races_attempted": attempts, "new_records": saved,
        "races_with_all_three_fields_for_all_six_boats": complete,
        "races_deferred_no_preview_fields": len(not_ready),
        "not_ready_samples": not_ready[:20],
        "field_value_counts": counts_total, "errors": errors[:20],
    }
    DIAG.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(diagnostics, ensure_ascii=False))


if __name__ == "__main__":
    main()
