"""Lightweight research-only capture of near-deadline race snapshots."""
import hashlib
import json
import os
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

JST = ZoneInfo("Asia/Tokyo")
API_URL = "https://boatraceopenapi.github.io/api/v1/today.json"
OUT = Path("data/race_snapshots_fast.jsonl")
DIAGNOSTICS = Path("data/race_snapshot_capture_diagnostics.json")
WINDOW_MINUTES = 120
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


def audit_schedule_runs():
    """Audit scheduled and non-scheduled workflow starts, including queue delay."""
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GITHUB_TOKEN", "")
    if not repository or not token:
        return {"available": False, "reason": "missing_repository_or_token"}

    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    workflow_files = {
        "boat_race_auto": "main.yml",
        "near_deadline_snapshot": "near-deadline-snapshot.yml",
    }
    output = {
        "available": True,
        "audit_scope": "first 100 workflow runs per workflow; all event types",
        "workflows": {},
    }

    for label, workflow_file in workflow_files.items():
        url = f"https://api.github.com/repos/{repository}/actions/workflows/{workflow_file}/runs"
        try:
            response = requests.get(
                url, headers=headers, params={"per_page": 100}, timeout=15
            )
            response.raise_for_status()
            runs = response.json().get("workflow_runs") or []
            normalized = []
            event_counts = Counter()
            for run in runs:
                created = parse_dt(run.get("created_at"))
                started = parse_dt(run.get("run_started_at"))
                event = str(run.get("event") or "unknown")
                event_counts[event] += 1
                if created:
                    normalized.append({
                        "run_id": run.get("id"),
                        "event": event,
                        "created_at": created.astimezone(ZoneInfo("UTC")).isoformat(),
                        "run_started_at": started.astimezone(ZoneInfo("UTC")).isoformat() if started else None,
                        "queue_delay_seconds": round((started-created).total_seconds(), 1) if started else None,
                        "status": run.get("status"),
                        "conclusion": run.get("conclusion"),
                    })

            def gap_audit(items):
                ordered = sorted(items, key=lambda item: item["created_at"])
                gaps = []
                for previous, current in zip(ordered, ordered[1:]):
                    previous_dt = parse_dt(previous["created_at"])
                    current_dt = parse_dt(current["created_at"])
                    gap = (current_dt-previous_dt).total_seconds()/60
                    if gap > 7:
                        gaps.append({
                            "from": previous["created_at"],
                            "to": current["created_at"],
                            "gap_minutes": round(gap, 2),
                            "previous_run_id": previous["run_id"],
                            "current_run_id": current["run_id"],
                            "previous_event": previous["event"],
                            "current_event": current["event"],
                        })
                max_gap = max(
                    ((parse_dt(b["created_at"])-parse_dt(a["created_at"])).total_seconds()/60
                     for a,b in zip(ordered, ordered[1:])), default=0
                )
                return ordered, round(max_gap, 2), gaps

            scheduled, max_schedule_gap, schedule_gaps = gap_audit(
                [item for item in normalized if item["event"] == "schedule"]
            )
            successful, max_successful_gap, successful_gaps = gap_audit(
                [item for item in normalized
                 if item["status"] == "completed" and item["conclusion"] == "success"]
            )
            all_runs, max_any_gap, all_gaps = gap_audit(normalized)

            delays = [item["queue_delay_seconds"] for item in normalized
                      if item["queue_delay_seconds"] is not None]
            output["workflows"][label] = {
                "workflow_file": workflow_file,
                "runs_checked": len(normalized),
                "event_counts": dict(event_counts),
                "workflow_dispatch_count": event_counts.get("workflow_dispatch", 0),
                "latest_runs": all_runs[-20:],
                "schedule_run_count": len(scheduled),
                "latest_schedule_run": scheduled[-1]["created_at"] if scheduled else None,
                "max_schedule_gap_minutes": max_schedule_gap,
                "schedule_gaps_over_7_minutes": schedule_gaps[-30:],
                "successful_run_count": len(successful),
                "max_successful_run_gap_minutes": max_successful_gap,
                "successful_run_gaps_over_7_minutes": successful_gaps[-30:],
                "max_any_run_gap_minutes": max_any_gap,
                "all_run_gaps_over_7_minutes": all_gaps[-30:],
                "queue_delay_seconds": {
                    "sample_count": len(delays),
                    "median": sorted(delays)[len(delays)//2] if delays else None,
                    "max": max(delays) if delays else None,
                },
            }
        except Exception as exc:
            output["workflows"][label] = {
                "available": False,
                "error": f"{type(exc).__name__}: {exc}",
            }
    return output

def main():
    now = datetime.now(JST)
    response = requests.get(API_URL, timeout=20)
    response.raise_for_status()
    data = response.json()
    programs = data.get("programs") or {}
    stadiums = programs.get("stadiums") or {}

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
    race_count = 0
    valid_deadline_count = 0
    in_window_count = 0
    preview_race_count = 0
    preview_racer_count = 0
    preview_non_null_counts = {"course_number": 0, "start_timing": 0, "exhibition_time": 0}
    window_preview_non_null_counts = {"course_number": 0, "start_timing": 0, "exhibition_time": 0}
    preview_racer_rows = 0
    window_preview_racer_rows = 0
    minutes_left_values = []
    sample_window_races = []
    preview_readiness_by_minutes_left = {}

    for stadium_no, stadium in stadiums.items():
        for race_no, race in (stadium.get("races") or {}).items():
            race_count += 1
            preview = race.get("preview") or {}
            preview_racers = preview.get("racers") or {}
            if preview_racers:
                preview_race_count += 1
                preview_racer_count += len(preview_racers)
                for preview_racer in preview_racers.values():
                    preview_racer_rows += 1
                    for field in preview_non_null_counts:
                        if preview_racer.get(field) is not None:
                            preview_non_null_counts[field] += 1

            deadline = parse_dt(race.get("closed_at"))
            if deadline is None:
                continue
            valid_deadline_count += 1
            minutes_left = (deadline - now).total_seconds() / 60
            if not 0 < minutes_left <= WINDOW_MINUTES:
                continue

            in_window_count += 1
            minute_band = f"{int(minutes_left // 10) * 10:02d}-{int(minutes_left // 10) * 10 + 9:02d}"
            band = preview_readiness_by_minutes_left.setdefault(
                minute_band,
                {"races": 0, "racer_rows": 0, **{field: 0 for field in window_preview_non_null_counts}}
            )
            band["races"] += 1
            band["racer_rows"] += len(preview_racers)
            for preview_racer in preview_racers.values():
                for field in window_preview_non_null_counts:
                    if preview_racer.get(field) is not None:
                        band[field] += 1
            for preview_racer in preview_racers.values():
                window_preview_racer_rows += 1
                for field in window_preview_non_null_counts:
                    if preview_racer.get(field) is not None:
                        window_preview_non_null_counts[field] += 1
            minutes_left_values.append(round(minutes_left, 2))
            if len(sample_window_races) < 10:
                sample_window_races.append({
                    "date": race.get("date", ""),
                    "stadium_number": str(stadium_no),
                    "race_number": str(race_no),
                    "minutes_left": round(minutes_left, 2),
                })

            date = str(race.get("date", now.strftime("%Y-%m-%d")))
            key = (date, str(stadium_no), str(race_no))
            payload = {
                "date": date,
                "stadium_number": str(stadium_no),
                "race_number": str(race_no),
                "closed_at": race.get("closed_at", ""),
                "racers": race.get("racers") or {},
                "preview": preview,
                "preview_non_null_field_counts": {
                    field: sum(1 for racer in preview_racers.values() if racer.get(field) is not None)
                    for field in window_preview_non_null_counts
                },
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
        OUT.parent.mkdir(exist_ok=True)
        if OUT.exists() and OUT.stat().st_size > 0:
            with OUT.open("rb+") as handle:
                handle.seek(-1, 2)
                if handle.read(1) not in (b"\n", b"\r"):
                    handle.seek(0, 2)
                    handle.write(b"\n")
        with OUT.open("a", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    schedule_audit = audit_schedule_runs()

    diagnostics = {
        "research_only": True,
        "schedule_run_audit": schedule_audit,
        "does_not_change_live_predictions": True,
        "window_minutes": WINDOW_MINUTES,
        "stadium_count": len(stadiums),
        "race_count": race_count,
        "valid_deadline_count": valid_deadline_count,
        "races_in_window_count": in_window_count,
        "preview_race_count": preview_race_count,
        "preview_racer_count": preview_racer_count,
        "preview_racer_rows_checked": preview_racer_rows,
        "preview_non_null_field_counts_all_races": preview_non_null_counts,
        "preview_non_null_field_counts_in_window": window_preview_non_null_counts,
        "preview_racer_rows_in_window": window_preview_racer_rows,
        "new_snapshot_records": len(records),
        "minutes_left_min": min(minutes_left_values) if minutes_left_values else None,
        "minutes_left_max": max(minutes_left_values) if minutes_left_values else None,
        "sample_window_races": sample_window_races,
        "preview_readiness_by_minutes_left": preview_readiness_by_minutes_left,
        "api_top_level_keys": sorted(data.keys()) if isinstance(data, dict) else [],
    }
    DIAGNOSTICS.write_text(
        json.dumps(diagnostics, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"確認時刻(JST): {now.isoformat(timespec='seconds')}")
    print("GitHub Actions schedule起動監査=" + json.dumps(schedule_audit, ensure_ascii=False))
    print(f"API stadiums={len(stadiums)} races={race_count} valid_deadlines={valid_deadline_count}")
    print(f"preview_races={preview_race_count} preview_racers={preview_racer_count}")
    print("展示項目の非null件数(全レース)=" + json.dumps(preview_non_null_counts, ensure_ascii=False))
    print("展示項目の非null件数(締切60分以内)=" + json.dumps(window_preview_non_null_counts, ensure_ascii=False))
    print(f"締切60分以内={in_window_count}件 / 新規保存={len(records)}件")
    if minutes_left_values:
        print(f"締切までの分数範囲={min(minutes_left_values)}〜{max(minutes_left_values)}分")
        print("対象レース例=" + json.dumps(sample_window_races, ensure_ascii=False))
    else:
        print("締切60分以内の対象が0件。APIのレース日付・締切時刻・取得時刻を診断ファイルに保存。")
    print(f"診断ファイル: {DIAGNOSTICS}")
    print("研究専用。本番予想ロジック・予想結果には変更なし。")


if __name__ == "__main__":
    main()
