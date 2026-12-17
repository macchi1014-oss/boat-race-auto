#!/usr/bin/env python3
"""Audit local-zero candidates against already-decompressed daily K text files.

This script does not download archives or modify prediction logic. Put decoded
official K text files in an input directory with filenames containing kYYMMDD.
"""
from __future__ import annotations

import argparse
import csv
import re
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

VENUES = {
    "桐生": "01", "戸田": "02", "江戸川": "03", "平和島": "04",
    "多摩川": "05", "浜名湖": "06", "蒲郡": "07", "常滑": "08",
    "津": "09", "三国": "10", "びわこ": "11", "住之江": "12",
    "尼崎": "13", "鳴門": "14", "丸亀": "15", "児島": "16",
    "宮島": "17", "徳山": "18", "下関": "19", "若松": "20",
    "芦屋": "21", "福岡": "22", "唐津": "23", "大村": "24",
}
COUNTED = {f"{n:02d}" for n in range(1, 7)} | {"S1", "S2", "F", "L1", "K1"}
EXCLUDED = {"S0", "L0", "K0"}
ROW_RE = re.compile(r"^\s*(?P<status>[A-Za-z0-9]{1,2})\s+(?P<lane>[1-6])\s+(?P<reg>\d{4})\s+")


def parse_day(path: Path) -> date:
    m = re.search(r"k(\d{6})", path.name, re.IGNORECASE)
    if not m:
        raise ValueError(f"filename must contain kYYMMDD: {path.name}")
    return datetime.strptime(m.group(1), "%y%m%d").date()


def load_candidates(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_windows(path: Path):
    windows = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            code = row["venue_code"].zfill(2)
            start_raw = row.get("start_date", "").strip()
            end_raw = row.get("end_date", "").strip()
            status = row.get("window_status", "provisional").strip() or "provisional"
            evidence_url = row.get("evidence_url", "").strip()
            start = date.fromisoformat(start_raw) if start_raw else None
            end = date.fromisoformat(end_raw) if end_raw else None
            windows[code] = (start, end, status, evidence_url)
    return windows


def venue_from_header(line: str):
    compact = re.sub(r"\s+", "", line)
    if "成績" not in compact:
        return None
    for name, code in VENUES.items():
        if name in compact:
            return code
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input-dir", required=True, type=Path, help="directory of decoded daily K text files")
    ap.add_argument("--candidates", required=True, type=Path)
    ap.add_argument("--windows", required=True, type=Path, help="CSV: venue_code,start_date,end_date,window_status,evidence_url; only official_page_confirmed windows are counted")
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()

    candidates = load_candidates(args.candidates)
    windows = load_windows(args.windows)
    targets = {(r["venue_code"].zfill(2), r["registration_number"].zfill(4)): r for r in candidates}
    counted = defaultdict(Counter)
    top3 = defaultdict(Counter)
    official_rows = Counter()
    excluded = defaultdict(Counter)
    unknown = defaultdict(Counter)
    seen_days = defaultdict(set)
    files_ok = 0
    parsed_rows = 0
    issues = []

    for path in sorted(args.input_dir.glob("*")):
        if not path.is_file():
            continue
        try:
            day = parse_day(path)
        except ValueError:
            continue
        try:
            content = path.read_text(encoding="cp932")
        except UnicodeDecodeError:
            content = path.read_text(encoding="shift_jis", errors="strict")
        files_ok += 1
        current_venue = None
        for line_no, line in enumerate(content.splitlines(), 1):
            header_code = venue_from_header(line)
            if header_code:
                current_venue = header_code
                continue
            match = ROW_RE.match(line)
            if not match or current_venue is None:
                continue
            reg = match.group("reg")
            key = (current_venue, reg)
            if key not in targets or current_venue not in windows:
                continue
            start, end, window_status, _evidence_url = windows[current_venue]
            if window_status != "official_page_confirmed" or start is None or end is None:
                continue
            if not (start <= day <= end):
                continue
            status = match.group("status").upper()
            parsed_rows += 1
            official_rows[key] += 1
            seen_days[key].add(day.isoformat())
            if status in COUNTED:
                counted[key][status] += 1
                if status in {"01", "02", "03"}:
                    top3[key][status] += 1
            elif status in EXCLUDED:
                excluded[key][status] += 1
            else:
                unknown[key][status] += 1
                issues.append(f"{path.name}:{line_no}: unknown status {status} for {current_venue}/{reg}")

    fields = [
        "venue_code", "registration_number", "racer_name", "window_start", "window_end",
        "window_status", "window_evidence_url", "official_result_rows", "counted_starts", "starts_with_finish_1_3",
        "top3_finish_statuses", "counted_statuses", "excluded_statuses", "unknown_statuses",
        "source_days", "review_status",
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for key, candidate in sorted(targets.items()):
            code, reg = key
            if code not in windows:
                issues.append(f"missing date window for venue {code}")
                continue
            start, end, window_status, window_evidence_url = windows[code]
            c, x, u = counted[key], excluded[key], unknown[key]
            writer.writerow({
                "venue_code": code,
                "registration_number": reg,
                "racer_name": candidate.get("racer_name", ""),
                "window_start": start.isoformat() if start else "",
                "window_end": end.isoformat() if end else "",
                "window_status": window_status,
                "window_evidence_url": window_evidence_url,
                "official_result_rows": official_rows[key],
                "counted_starts": sum(c.values()),
                "starts_with_finish_1_3": sum(top3[key].values()),
                "top3_finish_statuses": ";".join(f"{k}:{v}" for k, v in sorted(top3[key].items())),
                "counted_statuses": ";".join(f"{k}:{v}" for k, v in sorted(c.items())),
                "excluded_statuses": ";".join(f"{k}:{v}" for k, v in sorted(x.items())),
                "unknown_statuses": ";".join(f"{k}:{v}" for k, v in sorted(u.items())),
                "source_days": len(seen_days[key]),
                "review_status": (
                    "manual_review_required" if u else
                    "window_unverified" if window_status != "official_page_confirmed" or start is None or end is None else
                    "parsed_not_yet_officially_reconciled"
                ),
            })

    print(f"decoded_files={files_ok} candidate_rows={len(targets)} matched_entry_rows={parsed_rows}")
    print(f"output={args.output}")
    if issues:
        print(f"issues={len(issues)}")
        for item in issues[:30]:
            print(item)
    else:
        print("issues=0")


if __name__ == "__main__":
    main()
