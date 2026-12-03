"""Research-only direct capture from race.boatcast.jp preview TSV endpoints.

This collector is intentionally separate from the production predictor.
It records timestamped raw-source observations for leakage-safe evaluation.
"""
import json
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

JST = ZoneInfo("Asia/Tokyo")
BASE = "https://race.boatcast.jp"
OUT = Path("data/boatcast_preview_snapshots.jsonl")
DIAG = Path("data/boatcast_preview_capture_diagnostics.json")
WINDOW_MINUTES = 60
MIN_REQUEST_INTERVAL = 0.35


def parse_deadline(date_str, value):
    value = str(value or "").strip()
    if not re.fullmatch(r"\d{1,2}:\d{2}", value):
        return None
    hour, minute = map(int, value.split(":"))
    return datetime.strptime(date_str, "%Y-%m-%d").replace(
        hour=hour, minute=minute, tzinfo=JST
    )


def to_float(value):
    try:
        cleaned = str(value or "").strip()
        if cleaned.startswith("."):
            cleaned = "0" + cleaned
        return float(cleaned) if cleaned else None
    except (TypeError, ValueError):
        return None


def get_text(session, url):
    response = session.get(url, timeout=8)
    if response.status_code in (403, 404):
        return None, None
    response.raise_for_status()
    body = response.text
    if body.lstrip().startswith("<"):
        return None, None
    metadata = {
        "content_type": response.headers.get("Content-Type", ""),
        "declared_encoding": response.encoding,
        "apparent_encoding": response.apparent_encoding,
        "_raw_lines": response.content.splitlines(),
    }
    return body, metadata


def scrape_tkz(session, date8, stadium, race_no):
    url = f"{BASE}/hp_txt/{stadium}/bc_j_tkz_{date8}_{stadium}_{race_no}.txt"
    body, source_metadata = get_text(session, url)
    if not body:
        return {"available": False, "status": None, "boats": {}}
    lines = body.splitlines()
    if len(lines) < 2 or not lines[0].lstrip().startswith("data="):
        return {"available": False, "status": None, "boats": {}}
    status = lines[1].split("\t")[0].strip()
    boats = {}
    rows = [(index, line) for index, line in enumerate(lines[2:], 2) if line.strip()][:6]
    row_diagnostics = []
    for number, (source_line_index, line) in enumerate(rows, 1):
        cols = line.split("\t")
        diagnostic = {
            "row_number": number,
            "column_count": len(cols),
            "boat_number_inferred": number,
            "parseable": len(cols) >= 5,
        }
        if len(cols) < 5:
            raw_lines = source_metadata.get("_raw_lines", [])
            if source_line_index < len(raw_lines):
                diagnostic["raw_line_hex"] = raw_lines[source_line_index].hex()
        row_diagnostics.append(diagnostic)
        if len(cols) < 5:
            continue
        tilt = re.sub(r"[\s　]+", "", cols[6]) if len(cols) > 6 else ""
        try:
            tilt_value = float(tilt) if tilt else None
        except ValueError:
            tilt_value = None
        try:
            adjustment = int(cols[3].strip()) / 10 if cols[3].strip() else None
        except ValueError:
            adjustment = None
        boats[str(number)] = {
            "exhibition_time": to_float(cols[1]),
            "weight": to_float(cols[4]),
            "weight_adjustment": adjustment,
            "tilt_adjustment": tilt_value,
        }
    source_metadata.pop("_raw_lines", None)
    return {"available": status == "1", "status": status, "boats": boats,
            "source_metadata": source_metadata, "row_diagnostics": row_diagnostics}


def scrape_stt(session, date8, stadium, race_no):
    url = f"{BASE}/hp_txt/{stadium}/bc_j_stt_{date8}_{stadium}_{race_no}.txt"
    body, source_metadata = get_text(session, url)
    if not body:
        return {"available": False, "boats": {}}
    lines = body.splitlines()
    if not lines or not lines[0].lstrip().startswith("data="):
        return {"available": False, "boats": {}}
    boats = {}
    row_diagnostics = []
    for row_index, line in enumerate(lines[2:], 1):
        if not line.strip():
            continue
        cols = line.split("\t")
        raw_number = cols[1].strip() if len(cols) > 1 else ""
        raw_course = cols[0].strip() if cols else ""
        try:
            number = int(raw_number)
            course = int(raw_course)
            valid_numbers = 1 <= number <= 6 and 1 <= course <= 6
        except ValueError:
            number = None
            course = None
            valid_numbers = False
        diagnostic = {
            "row_number": row_index,
            "column_count": len(cols),
            "raw_columns": [value[:80] for value in cols[:8]],
            "boat_number_field": raw_number,
            "course_field": raw_course,
            "valid_numbers": valid_numbers,
            "parseable": len(cols) >= 5 and valid_numbers,
        }
        if len(cols) < 5 or not valid_numbers:
            raw_lines = source_metadata.get("_raw_lines", [])
            source_line_index = row_index + 1
            if source_line_index < len(raw_lines):
                diagnostic["raw_line_hex"] = raw_lines[source_line_index].hex()
        row_diagnostics.append(diagnostic)
        if len(cols) < 5 or not valid_numbers:
            continue
        flag = cols[5].strip().upper() if len(cols) > 5 else ""
        st = to_float(cols[4])
        if flag == "L":
            st = None
        elif flag == "F" and st is not None:
            st = -st
        boats[str(number)] = {"course_number": course, "start_timing": st}
    source_metadata.pop("_raw_lines", None)
    return {"available": bool(boats), "boats": boats,
            "source_metadata": source_metadata, "row_diagnostics": row_diagnostics}


def main():
    now = datetime.now(JST)
    date_str = now.strftime("%Y-%m-%d")
    date8 = now.strftime("%Y%m%d")
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (compatible; BoatRaceResearch/1.0)"})

    # GitHub-hosted runners can be blocked by the source. Record that state
    # and back off instead of failing the entire workflow or hammering 403s.
    if DIAG.exists():
        try:
            previous = json.loads(DIAG.read_text(encoding="utf-8"))
            previous_status = previous.get("holding_list_http_status")
            previous_time = datetime.fromisoformat(previous.get("captured_at", ""))
            cooldown = timedelta(minutes=60 if previous_status == 403 else 15)
            if previous_status and now - previous_time < cooldown:
                diagnostics = {
                    "research_only": True,
                    "captured_at": now.isoformat(timespec="seconds"),
                    "source": "race.boatcast.jp",
                    "window_minutes": WINDOW_MINUTES,
                    "races_attempted": 0,
                    "tkz_ready_races": 0,
                    "stt_ready_races": 0,
                    "races_with_all_three_fields_for_all_six_boats": 0,
                    "new_records": 0,
                    "holding_list_http_status": previous_status,
                    "skipped_due_to_recent_source_error": True,
                    "does_not_change_live_predictions": True,
                }
                DIAG.parent.mkdir(parents=True, exist_ok=True)
                DIAG.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
                print(json.dumps(diagnostics, ensure_ascii=False))
                return
        except (OSError, ValueError, TypeError):
            pass

    url = f"{BASE}/api_txt/getHoldingList2_{date8}.json"
    try:
        response = session.get(url, timeout=15)
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        diagnostics = {
            "research_only": True,
            "captured_at": now.isoformat(timespec="seconds"),
            "source": "race.boatcast.jp",
            "window_minutes": WINDOW_MINUTES,
            "races_attempted": 0,
            "tkz_ready_races": 0,
            "stt_ready_races": 0,
            "races_with_all_three_fields_for_all_six_boats": 0,
            "new_records": 0,
            "holding_list_http_status": getattr(getattr(exc, "response", None), "status_code", None),
            "holding_list_error": f"{type(exc).__name__}: {exc}",
            "does_not_change_live_predictions": True,
        }
        DIAG.parent.mkdir(parents=True, exist_ok=True)
        DIAG.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
        print(json.dumps(diagnostics, ensure_ascii=False))
        return
    venues = payload.get("return_info") or []

    attempts = 0
    tkz_ready = 0
    stt_ready = 0
    complete = 0
    records = []
    errors = []
    for venue in venues:
        try:
            stadium_no = int(venue.get("RaceStudiumNo", ""))
        except (TypeError, ValueError):
            continue
        if not 1 <= stadium_no <= 24:
            continue
        stadium = f"{stadium_no:02d}"
        deadlines = venue.get("DeadlineTimeAll") or []
        cancels = venue.get("CancelStatusAll") or []
        for index, deadline_text in enumerate(deadlines[:12]):
            deadline = parse_deadline(date_str, deadline_text)
            if deadline is None or (index < len(cancels) and cancels[index]):
                continue
            minutes_left = (deadline - now).total_seconds() / 60
            if not 0 < minutes_left <= WINDOW_MINUTES:
                continue
            race_no = f"{index + 1:02d}"
            attempts += 1
            try:
                tkz = scrape_tkz(session, date8, stadium, race_no)
                time.sleep(MIN_REQUEST_INTERVAL)
                stt = scrape_stt(session, date8, stadium, race_no)
                if tkz["available"]:
                    tkz_ready += 1
                if stt["available"]:
                    stt_ready += 1
                tkz_count = sum(v.get("exhibition_time") is not None for v in tkz["boats"].values())
                stt_course_count = sum(v.get("course_number") is not None for v in stt["boats"].values())
                stt_count = sum(v.get("start_timing") is not None for v in stt["boats"].values())
                if tkz_count == 6 and stt_course_count == 6 and stt_count == 6:
                    complete += 1
                records.append({
                    "date": date_str,
                    "stadium_number": stadium,
                    "race_number": race_no,
                    "closed_at": deadline.isoformat(),
                    "minutes_left": round(minutes_left, 2),
                    "captured_at": now.isoformat(timespec="seconds"),
                    "source": "race.boatcast.jp_tsv",
                    "tkz": tkz,
                    "stt": stt,
                    "field_counts": {
                        "exhibition_time": tkz_count,
                        "course_number": stt_course_count,
                        "start_timing": stt_count,
                    },
                    "missing_boat_numbers": {
                        "exhibition_time": [str(n) for n in range(1, 7)
                                            if tkz["boats"].get(str(n), {}).get("exhibition_time") is None],
                        "course_number": [str(n) for n in range(1, 7)
                                          if stt["boats"].get(str(n), {}).get("course_number") is None],
                        "start_timing": [str(n) for n in range(1, 7)
                                         if stt["boats"].get(str(n), {}).get("start_timing") is None],
                    },
                })
            except Exception as exc:
                errors.append({
                    "stadium_number": stadium,
                    "race_number": race_no,
                    "error": f"{type(exc).__name__}: {exc}",
                })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    if records:
        with OUT.open("a", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    diagnostics = {
        "research_only": True,
        "captured_at": now.isoformat(timespec="seconds"),
        "source": "race.boatcast.jp",
        "window_minutes": WINDOW_MINUTES,
        "races_attempted": attempts,
        "tkz_ready_races": tkz_ready,
        "stt_ready_races": stt_ready,
        "races_with_all_three_fields_for_all_six_boats": complete,
        "new_records": len(records),
        "errors": errors[:20],
        "does_not_change_live_predictions": True,
    }
    DIAG.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(diagnostics, ensure_ascii=False))


if __name__ == "__main__":
    main()
