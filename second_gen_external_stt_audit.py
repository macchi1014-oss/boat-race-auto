#!/usr/bin/env python3
"""Research-only audit of an independent pre-race course source.

Fetches BoatraceCSV's stt snapshot CSV and checks timestamp validity,
six-boat course completeness, and unique course assignments. It never
changes live predictions or backfills the production snapshot database.
"""
import csv
import io
import json
import math
import statistics
from datetime import datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

JST = ZoneInfo("Asia/Tokyo")
OUT_JSON = Path("data/second_gen_external_stt_audit.json")
OUT_CSV = Path("data/second_gen_external_stt_audit.csv")
MAX_AGE_MINUTES = 30
BOAT_FIELDS = [f"艇{i}_コース" for i in range(1, 7)]


def parse_dt(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JST)
        return dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def parse_course(value):
    try:
        number = float(str(value).strip())
        if not math.isfinite(number) or not number.is_integer():
            return None
        number = int(number)
        return number if 1 <= number <= 6 else None
    except (TypeError, ValueError):
        return None


def write_outputs(summary, rows):
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = [
        "race_code", "date", "stadium_number", "race_number", "closed_at",
        "captured_at", "minutes_before_deadline", "valid_course_count",
        "six_unique_courses", *[f"boat_{i}_course" for i in range(1, 7)],
        "eligibility", "reason",
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    today = datetime.now(JST).date()
    date_text = today.isoformat()
    url = f"https://boatracecsv.github.io/data/previews/stt/{today:%Y/%m/%d}.csv"
    summary = {
        "status": "not_checked",
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strictly_pre_deadline_only": True,
        "does_not_backfill_production_snapshots": True,
        "external_source": "BoatraceCSV previews/stt",
        "source_url": url,
        "validation_date": date_text,
        "max_snapshot_age_minutes": MAX_AGE_MINUTES,
        "records_received": 0,
        "valid_pre_deadline_records": 0,
        "six_unique_course_records": 0,
        "partial_course_records": 0,
        "zero_course_records": 0,
        "stale_or_post_deadline_records": 0,
        "invalid_timestamp_records": 0,
        "coverage_percent": None,
        "mean_minutes_before_deadline": None,
        "caveat": "外部直前情報の取得・時刻・コース整合性を監査する研究用集計。予測精度・回収率を示さず、本番予想や本番スナップショットには反映しない。",
    }
    rows_out = []
    request = Request(url, headers={"User-Agent": "boat-race-auto-research/1.0"})
    try:
        with urlopen(request, timeout=20) as response:
            status_code = getattr(response, "status", 200)
            raw = response.read().decode("utf-8-sig")
        if status_code != 200:
            summary["status"] = "source_unavailable"
            summary["http_status"] = status_code
            write_outputs(summary, rows_out)
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return
    except HTTPError as exc:
        summary["status"] = "source_unavailable"
        summary["http_status"] = exc.code
        summary["error"] = str(exc)
        write_outputs(summary, rows_out)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return
    except (URLError, TimeoutError, UnicodeDecodeError, OSError) as exc:
        summary["status"] = "source_unavailable"
        summary["error"] = str(exc)
        write_outputs(summary, rows_out)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    reader = csv.DictReader(io.StringIO(raw))
    required = {"レースコード", "レース日", "レース場", "レース回", "締切時刻", "取得日時", *BOAT_FIELDS}
    headers = set(reader.fieldnames or [])
    if not required.issubset(headers):
        summary["status"] = "invalid_schema"
        summary["missing_columns"] = sorted(required - headers)
        write_outputs(summary, rows_out)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    valid_rows = []
    for row in reader:
        summary["records_received"] += 1
        date_value = str(row.get("レース日") or "").strip()
        if date_value != date_text:
            continue
        race_code = str(row.get("レースコード") or "").strip()
        date_part = str(row.get("レース日") or "").strip()
        stadium = str(row.get("レース場") or "").strip()
        race_text = str(row.get("レース回") or "").strip().upper().replace("R", "")
        deadline_text = str(row.get("締切時刻") or "").strip()
        captured = parse_dt(row.get("取得日時"))
        try:
            deadline_clock = datetime.strptime(deadline_text, "%H:%M").time()
            deadline = datetime.combine(today, deadline_clock, tzinfo=JST)
            race_number = int(race_text)
        except (TypeError, ValueError):
            deadline = None
            race_number = None

        courses = [parse_course(row.get(field)) for field in BOAT_FIELDS]
        count = sum(value is not None for value in courses)
        unique_six = count == 6 and set(courses) == {1, 2, 3, 4, 5, 6}
        reason = ""
        lead_minutes = None
        eligible = False
        if captured is None or deadline is None:
            summary["invalid_timestamp_records"] += 1
            reason = "invalid_timestamp_or_deadline"
        else:
            lead_minutes = (deadline - captured).total_seconds() / 60
            if lead_minutes <= 0 or lead_minutes > MAX_AGE_MINUTES:
                summary["stale_or_post_deadline_records"] += 1
                reason = "post_deadline_or_stale"
            else:
                summary["valid_pre_deadline_records"] += 1
                eligible = unique_six
                if unique_six:
                    summary["six_unique_course_records"] += 1
                    valid_rows.append(lead_minutes)
                elif count == 0:
                    summary["zero_course_records"] += 1
                    reason = "no_course_values"
                else:
                    summary["partial_course_records"] += 1
                    reason = "partial_or_duplicate_courses"

        rows_out.append({
            "race_code": race_code,
            "date": date_part,
            "stadium_number": stadium,
            "race_number": race_number if race_number is not None else race_text,
            "closed_at": deadline.isoformat() if deadline else deadline_text,
            "captured_at": captured.isoformat() if captured else str(row.get("取得日時") or ""),
            "minutes_before_deadline": round(lead_minutes, 2) if lead_minutes is not None else "",
            "valid_course_count": count,
            "six_unique_courses": int(unique_six),
            **{f"boat_{i}_course": courses[i - 1] if courses[i - 1] is not None else "" for i in range(1, 7)},
            "eligibility": int(eligible),
            "reason": reason,
        })

    total_today = len(rows_out)
    summary["status"] = "completed"
    summary["records_for_validation_date"] = total_today
    summary["coverage_percent"] = round(100 * summary["six_unique_course_records"] / total_today, 2) if total_today else None
    summary["mean_minutes_before_deadline"] = round(statistics.mean(valid_rows), 2) if valid_rows else None
    write_outputs(summary, rows_out)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
