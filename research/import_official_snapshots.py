"""Validate official pre-race snapshots imported from main into the research checkout.

This module is intentionally read-only: it reports same-day coverage and freshness.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from snapshot_storage import iter_snapshot_rows

TODAY = datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%Y%m%d")
OUT = Path("data/research_official_snapshot_import_audit.json")


def main() -> int:
    rows = list(iter_snapshot_rows("official", include_legacy=False, date_filter=TODAY))
    keys = {
        (
            str(row.get("date", "")),
            str(row.get("stadium_number", "")),
            str(row.get("race_number", "")),
        )
        for row in rows
    }
    stamps = sorted(str(row.get("captured_at", "")) for row in rows if row.get("captured_at"))
    report = {
        "date_jst": TODAY,
        "research_only": True,
        "production_predictions_changed": False,
        "snapshot_rows": len(rows),
        "unique_races": len(keys),
        "latest_captured_at": stamps[-1] if stamps else None,
        "earliest_captured_at": stamps[0] if stamps else None,
        "source": "main:data/snapshots/official",
        "status": "available" if rows else "no_same_day_official_snapshots_yet",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
