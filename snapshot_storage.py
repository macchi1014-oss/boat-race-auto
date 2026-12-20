"""Shared, size-bounded storage for append-only boat-race snapshot JSONL files.

Legacy root-level files remain readable during the migration window. New writes go
only to date-partitioned files under data/snapshots/<kind>/.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Iterable, Iterator

DATA_DIR = Path("data")
SNAPSHOT_ROOT = DATA_DIR / "snapshots"
MAX_PART_BYTES = 40 * 1024 * 1024

KINDS = {
    "race": "race_snapshots.jsonl",
    "race_fast": "race_snapshots_fast.jsonl",
    "official": "official_beforeinfo_snapshots.jsonl",
}


def _safe_date(value: object) -> str:
    raw = str(value or "").replace("-", "")
    if len(raw) == 8 and raw.isdigit():
        try:
            date(int(raw[:4]), int(raw[4:6]), int(raw[6:8]))
            return raw
        except ValueError:
            pass
    return "_undated"


def iter_snapshot_files(kind: str, include_legacy: bool = True, date_filter: str | None = None) -> Iterator[Path]:
    if kind not in KINDS:
        raise ValueError(f"Unknown snapshot kind: {kind}")
    folder = SNAPSHOT_ROOT / kind
    day = _safe_date(date_filter) if date_filter else None
    if folder.exists():
        candidates = folder.glob(f"{day}.part*.jsonl") if day else folder.glob("*.jsonl")
        yield from sorted(
            candidates,
            key=lambda path: (
                path.name.split(".part", 1)[0],
                int(path.stem.rsplit("part", 1)[1]),
            ),
        )
    legacy = DATA_DIR / KINDS[kind]
    if include_legacy and legacy.exists():
        yield legacy


def iter_snapshot_rows(kind: str, include_legacy: bool = True, date_filter: str | None = None) -> Iterator[dict]:
    day = _safe_date(date_filter) if date_filter else None
    for path in iter_snapshot_files(kind, include_legacy=include_legacy, date_filter=date_filter):
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(item, dict) and (day is None or _safe_date(item.get("date")) == day):
                    yield item


def _next_part_path(kind: str, day: str) -> Path:
    folder = SNAPSHOT_ROOT / kind
    folder.mkdir(parents=True, exist_ok=True)
    parts = sorted(folder.glob(f"{day}.part*.jsonl"), key=lambda p: int(p.stem.rsplit("part", 1)[1]))
    if not parts:
        return folder / f"{day}.part000.jsonl"
    current = parts[-1]
    if current.stat().st_size < MAX_PART_BYTES:
        return current
    number = int(current.stem.rsplit("part", 1)[1]) + 1
    return folder / f"{day}.part{number:03d}.jsonl"


def append_snapshot_rows(kind: str, rows: Iterable[dict]) -> int:
    """Append rows to date partitions, rotating before a part reaches 40 MiB."""
    if kind not in KINDS:
        raise ValueError(f"Unknown snapshot kind: {kind}")
    written = 0
    for item in rows:
        if not isinstance(item, dict):
            continue
        day = _safe_date(item.get("date"))
        encoded = (json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        path = _next_part_path(kind, day)
        if path.exists() and path.stat().st_size + len(encoded) > MAX_PART_BYTES:
            number = int(path.stem.rsplit("part", 1)[1]) + 1
            path = path.with_name(f"{day}.part{number:03d}.jsonl")
        with path.open("ab") as stream:
            stream.write(encoded)
        written += 1
    return written


def latest_by_race(kind: str, include_legacy: bool = True, date_filter: str | None = None) -> dict:
    """Return latest row per (date, stadium_number, race_number) by captured_at."""
    latest = {}
    for item in iter_snapshot_rows(kind, include_legacy=include_legacy, date_filter=date_filter):
        key = (
            str(item.get("date", "")),
            str(item.get("stadium_number", "")),
            str(item.get("race_number", "")),
        )
        stamp = str(item.get("captured_at", ""))
        previous = latest.get(key)
        if previous is None or stamp >= str(previous.get("captured_at", "")):
            latest[key] = item
    return latest
