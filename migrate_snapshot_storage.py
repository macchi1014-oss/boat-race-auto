"""Safely split the three legacy snapshot logs into <=40 MiB date parts.

Default mode is read-only. Pass --apply to stage, verify, install partitions,
and only then remove the oversized legacy files from the working tree.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from collections import defaultdict
from datetime import date
from pathlib import Path

DATA = Path("data")
ROOT = DATA / "snapshots"
STAGING = DATA / ".snapshots_migration_staging"
LIMIT = 40 * 1024 * 1024
SOURCES = {
    "race": DATA / "race_snapshots.jsonl",
    "race_fast": DATA / "race_snapshots_fast.jsonl",
    "official": DATA / "official_beforeinfo_snapshots.jsonl",
}


def day_for(line: bytes) -> str:
    try:
        item = json.loads(line)
        raw = str(item.get("date", "")).replace("-", "") if isinstance(item, dict) else ""
        if len(raw) == 8 and raw.isdigit():
            date(int(raw[:4]), int(raw[4:6]), int(raw[6:8]))
            return raw
    except (ValueError, TypeError, json.JSONDecodeError):
        pass
    return "_undated"


def digest_add(state, day: str, line: bytes) -> None:
    state[day]["count"] += 1
    state[day]["bytes"] += len(line)
    state[day]["hash"].update(line)


def scan_sources():
    summaries = {}
    for kind, source in SOURCES.items():
        state = defaultdict(lambda: {"count": 0, "bytes": 0, "hash": hashlib.sha256()})
        if not source.exists():
            summaries[kind] = (source, state)
            continue
        with source.open("rb") as stream:
            for line in stream:
                digest_add(state, day_for(line), line)
        summaries[kind] = (source, state)
    return summaries


def write_staged(kind, source, expected):
    folder = STAGING / kind
    folder.mkdir(parents=True, exist_ok=True)
    sizes = defaultdict(int)
    parts = defaultdict(int)
    actual = defaultdict(lambda: {"count": 0, "bytes": 0, "hash": hashlib.sha256()})
    if not source.exists():
        return actual
    with source.open("rb") as stream:
        for line in stream:
            day = day_for(line)
            part = parts[day]
            name = f"{day}.part{part:03d}.jsonl"
            target = folder / name
            if sizes[day] and sizes[day] + len(line) > LIMIT:
                part += 1
                parts[day] = part
                name = f"{day}.part{part:03d}.jsonl"
                target = folder / name
            with target.open("ab") as out:
                out.write(line)
            sizes[day] += len(line)
            digest_add(actual, day, line)
    return actual


def comparable(state):
    return {day: (v["count"], v["bytes"], v["hash"].hexdigest()) for day, v in state.items()}


MIGRATED_READERS = {
    "main.py",
    "race_snapshot_history_collector.py",
    "racer_history_collector.py",
    "second_gen_near_deadline_snapshot.py",
    "official_beforeinfo_snapshot.py",
    "second_gen_course_snapshot_coverage.py",
    "official_beforeinfo_asof_audit.py",
    "official_beforeinfo_late_shadow.py",
    "official_beforeinfo_st_audit.py",
    "exhibition_time_st_interaction_research.py",
    "official_exhibition_actual_course_st_forward_shadow.py",
    "official_exhibition_course_st_forward_shadow.py",
    "official_exhibition_st_forward_shadow.py",
    "official_beforeinfo_12_20_shadow.py",
    "official_beforeinfo_ablation.py",
}


def check_reader_coverage():
    legacy_names = (
        "race_snapshots.jsonl",
        "race_snapshots_fast.jsonl",
        "official_beforeinfo_snapshots.jsonl",
    )
    leftovers = []
    for source in Path(".").rglob("*.py"):
        if "tests" in source.parts or source.name.startswith("test_"):
            continue  # Tests intentionally mention legacy names to verify backward compatibility.
        if source.name in MIGRATED_READERS or source.name in {
            "snapshot_storage.py", "migrate_snapshot_storage.py"
        }:
            continue
        try:
            content = source.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if any(name in content for name in legacy_names):
            leftovers.append(str(source))
    return sorted(leftovers)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="write, verify, install, then remove legacy logs")
    args = parser.parse_args()

    leftovers = check_reader_coverage()
    if leftovers:
        message = (
            "Unreviewed legacy snapshot path references remain: "
            + ", ".join(leftovers)
        )
        if args.apply:
            raise SystemExit(message + "; refusing migration.")
        print("PREFLIGHT WARNING:", message)
    else:
        print("PREFLIGHT: no unreviewed legacy snapshot readers found.")

    summaries = scan_sources()
    print("MODE:", "APPLY" if args.apply else "DRY-RUN")
    for kind, (source, state) in summaries.items():
        total = sum(v["count"] for v in state.values())
        size = source.stat().st_size if source.exists() else 0
        print(f"{kind}: source={source} bytes={size} rows={total} dates={len(state)}")
        for day, v in sorted(state.items()):
            print(f"  {day}: rows={v['count']} bytes={v['bytes']}")

    if not args.apply:
        print("Dry run only. No files changed.")
        return

    if ROOT.exists() and any(ROOT.glob("*/*.jsonl")):
        raise SystemExit(f"Destination already contains partitions; refusing to overwrite: {ROOT}")
    if STAGING.exists():
        shutil.rmtree(STAGING)
    STAGING.mkdir(parents=True, exist_ok=True)

    try:
        for kind, (source, expected) in summaries.items():
            actual = write_staged(kind, source, expected)
            if comparable(actual) != comparable(expected):
                raise RuntimeError(f"Verification failed for {kind}: source and staged partitions differ")
            # Check every generated part is below the per-file size limit.
            for part in (STAGING / kind).glob("*.jsonl"):
                if part.stat().st_size > LIMIT:
                    raise RuntimeError(f"Partition exceeds size limit: {part}")

        ROOT.mkdir(parents=True, exist_ok=True)
        for kind in SOURCES:
            staged = STAGING / kind
            if staged.exists():
                destination = ROOT / kind
                destination.mkdir(parents=True, exist_ok=True)
                for part in sorted(staged.glob("*.jsonl")):
                    shutil.move(str(part), str(destination / part.name))

        # Verify installed partitions before deleting any legacy source.
        for kind, (source, expected) in summaries.items():
            installed = defaultdict(lambda: {"count": 0, "bytes": 0, "hash": hashlib.sha256()})
            for part in sorted((ROOT / kind).glob("*.jsonl")):
                with part.open("rb") as stream:
                    for line in stream:
                        digest_add(installed, part.name.split(".part", 1)[0], line)
            if comparable(installed) != comparable(expected):
                raise RuntimeError(f"Installed partition verification failed for {kind}")

        for source, _ in summaries.values():
            if source.exists():
                source.unlink()
        shutil.rmtree(STAGING, ignore_errors=True)
        print("Migration verified. Legacy files removed from working tree.")
    except Exception:
        # Keep both source files and staging data for diagnosis; do not delete legacy inputs.
        raise


if __name__ == "__main__":
    main()
