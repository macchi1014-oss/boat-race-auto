#!/usr/bin/env python3
"""Research-only, low-frequency Boat Ai DB schema/aggregate probe.

The upstream API is called at most three times per successful probe and no raw
API response or row-level CSV is committed to this public repository.
"""
import csv
import io
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = "https://boatrace-db.jp/api"
HISTORY = Path("data/racer_history.csv")
STATE = Path("data/second_gen_boatrace_db_probe.json")
MIN_INTERVAL_SECONDS = 20 * 60 * 60
TIMEOUT = 20


def fetch(url):
    request = Request(url, headers={"User-Agent": "boat-race-auto research probe"})
    with urlopen(request, timeout=TIMEOUT) as response:
        return response.status, response.read()


def choose_racer():
    if not HISTORY.exists():
        raise RuntimeError(f"Missing local history file: {HISTORY}")
    counts = Counter()
    with HISTORY.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            number = (row.get("racer_number") or "").strip()
            if number.isdigit():
                counts[number] += 1
    if not counts:
        raise RuntimeError("No valid racer_number values in racer_history.csv")
    return counts.most_common(1)[0][0], sum(counts.values())


def find_column(headers, candidates):
    normalized = {str(h).strip().lower(): h for h in headers}
    for candidate in candidates:
        if candidate.lower() in normalized:
            return normalized[candidate.lower()]
    for h in headers:
        low = str(h).strip().lower()
        if any(token.lower() in low for token in candidates):
            return h
    return None


def normalize_date(value):
    value = str(value or "").strip()
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%Y%m%d", "%Y/%m/%d", "%Y.%m.%d"):
        try:
            return datetime.strptime(value[:10], fmt).date().isoformat()
        except ValueError:
            pass
    digits = re.sub(r"\D", "", value)
    if len(digits) >= 8:
        try:
            return datetime.strptime(digits[:8], "%Y%m%d").date().isoformat()
        except ValueError:
            pass
    return None


def main():
    now = datetime.now(timezone.utc)
    if STATE.exists():
        try:
            previous = json.loads(STATE.read_text(encoding="utf-8"))
            if previous.get("status") not in ("completed", "rate_limited"):
                raise ValueError("Previous probe was not completed or rate-limited")
            last = datetime.fromisoformat(previous.get("checked_at_utc", "").replace("Z", "+00:00"))
            age = (now - last).total_seconds()
            if 0 <= age < MIN_INTERVAL_SECONDS:
                print(f"Skipped: previous probe was {age / 3600:.1f} hours ago; API cooldown is active.")
                return
        except (ValueError, TypeError, json.JSONDecodeError):
            pass

    racer_number, history_rows = choose_racer()
    calls = 0
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "does_not_backfill_pre_race_snapshots": True,
        "raw_api_payloads_persisted": False,
        "source": "艇愛ボートレースDB",
        "source_url": "https://boatrace-db.jp/",
        "api_base": BASE,
        "attribution": "データ提供：艇愛ボートレースDB (https://boatrace-db.jp/)",
        "checked_at_utc": now.isoformat().replace("+00:00", "Z"),
        "request_limit": "At most three API requests per probe; local 20-hour cooldown.",
        "local_history_rows_scanned": history_rows,
        "sample_racer_number": racer_number,
        "status": "failed",
    }

    try:
        calls += 1
        status, raw = fetch(f"{BASE}/meta/")
        meta = json.loads(raw.decode("utf-8"))
        result["meta_http_status"] = status
        result["meta_top_level_keys"] = sorted(meta.keys()) if isinstance(meta, dict) else []
        if isinstance(meta, dict):
            # Keep only compact, scalar coverage metadata; never persist raw payloads.
            result["coverage_metadata"] = {
                str(k): v for k, v in meta.items()
                if isinstance(v, (str, int, float, bool)) or v is None
            }

        calls += 1
        status, raw = fetch(f"{BASE}/racer/{racer_number}/")
        profile = json.loads(raw.decode("utf-8"))
        result["racer_http_status"] = status
        result["racer_profile_top_level_keys"] = sorted(profile.keys()) if isinstance(profile, dict) else []
        result["racer_profile_type"] = type(profile).__name__

        calls += 1
        status, raw = fetch(f"{BASE}/racer/{racer_number}/results/")
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
        headers = reader.fieldnames or []
        if not headers:
            raise RuntimeError("Racer results CSV has no header")

        date_col = find_column(headers, ["date", "race_date", "年月日", "開催日"])
        place_col = find_column(headers, ["place_number", "rank", "着順", "順位"])
        technique_col = find_column(headers, ["technique_number", "technique", "決まり手"])
        dates = [normalize_date(row.get(date_col)) for row in rows] if date_col else []
        dates = [d for d in dates if d]
        annual = Counter(d[:4] for d in dates)
        places = Counter(str(row.get(place_col, "")).strip() for row in rows) if place_col else Counter()
        techniques = Counter(str(row.get(technique_col, "")).strip() for row in rows) if technique_col else Counter()
        result.update({
            "results_http_status": status,
            "results_csv_columns": headers,
            "results_row_count": len(rows),
            "results_date_min": min(dates, default=None),
            "results_date_max": max(dates, default=None),
            "results_year_counts": dict(sorted(annual.items())),
            "finish_position_counts": dict(places.most_common(20)),
            "technique_counts": dict(techniques.most_common(20)),
            "date_column_detected": date_col,
            "finish_column_detected": place_col,
            "technique_column_detected": technique_col,
            "api_calls": calls,
            "status": "completed" if rows else "empty_results",
        })
    except HTTPError as exc:
        result.update({"api_calls": calls, "error": f"{type(exc).__name__}: HTTP {exc.code}"})
        if exc.code == 429:
            result["status"] = "rate_limited"
    except (URLError, TimeoutError, OSError, ValueError, RuntimeError) as exc:
        result.update({"api_calls": calls, "error": f"{type(exc).__name__}: {exc}"})

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] not in ("completed", "rate_limited"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
