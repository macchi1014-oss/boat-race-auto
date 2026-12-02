#!/usr/bin/env python3
"""Research-only, low-frequency probe of the public Boat Ai DB API.

This script makes at most three requests per successful probe (metadata,
one representative racer profile, and that racer's result CSV). It does not
feed production predictions or backfill pre-race snapshots.
"""
import csv
import io
import json
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = "https://boatrace-db.jp/api"
HISTORY = Path("data/racer_history.csv")
STATE = Path("data/second_gen_boatrace_db_probe.json")
CSV_OUT = Path("data/second_gen_boatrace_db_sample_results.csv")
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


def main():
    now = datetime.now(timezone.utc)
    if STATE.exists():
        try:
            previous = json.loads(STATE.read_text(encoding="utf-8"))
            # Only a successful probe starts the cooldown. Failed/empty attempts
            # must remain retryable so a transient API issue cannot lock us out.
            if previous.get("status") not in ("completed", "rate_limited"):
                raise ValueError("Previous probe did not complete or was not rate-limited")
            last = datetime.fromisoformat(previous.get("checked_at_utc", "").replace("Z", "+00:00"))
            age = (now - last).total_seconds()
            if 0 <= age < MIN_INTERVAL_SECONDS:
                print(f"Skipped: previous probe was {age / 3600:.1f} hours ago; API rate guard is active.")
                return
        except (ValueError, TypeError, json.JSONDecodeError):
            pass

    racer_number, history_rows = choose_racer()
    calls = 0
    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "does_not_backfill_pre_race_snapshots": True,
        "source": "艇愛ボートレースDB",
        "source_url": "https://boatrace-db.jp/",
        "api_base": BASE,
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
        result["meta_sample"] = meta if isinstance(meta, dict) else {"type": type(meta).__name__}

        calls += 1
        status, raw = fetch(f"{BASE}/racer/{racer_number}/")
        profile = json.loads(raw.decode("utf-8"))
        result["racer_http_status"] = status
        result["racer_profile_top_level_keys"] = sorted(profile.keys()) if isinstance(profile, dict) else []
        result["racer_profile_sample"] = profile if isinstance(profile, dict) else {"type": type(profile).__name__}

        calls += 1
        status, raw = fetch(f"{BASE}/racer/{racer_number}/results/")
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
        headers = reader.fieldnames or []
        if not headers:
            raise RuntimeError("Racer results CSV has no header")
        CSV_OUT.parent.mkdir(parents=True, exist_ok=True)
        CSV_OUT.write_text(text, encoding="utf-8-sig")
        dates = [row.get("date") or row.get("年月日") or "" for row in rows]
        result.update({
            "results_http_status": status,
            "results_csv_columns": headers,
            "results_row_count": len(rows),
            "results_date_min": min((x for x in dates if x), default=None),
            "results_date_max": max((x for x in dates if x), default=None),
            "results_sample_rows": rows[:3],
            "saved_sample_csv": str(CSV_OUT),
            "api_calls": calls,
            "status": "completed" if rows else "empty_results",
        })
    except HTTPError as exc:
        result.update({"api_calls": calls, "error": f"{type(exc).__name__}: {exc}"})
        if exc.code == 429:
            # Respect upstream throttling: do not retry daily; start the 20-hour cooldown.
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
