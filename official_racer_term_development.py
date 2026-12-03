#!/usr/bin/env python3
"""Research-only importer and term-over-term racer development analysis.

Downloads BOAT RACE official fixed-width racer term files (2014+ layout),
extracts them with lhasa, and compares each racer across consecutive terms.
No live prediction fields are modified.
"""
import csv
import io
import json
import math
import os
import shutil
import subprocess
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

OUT = Path("data/racer_term_development")
OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://www.boatrace.jp/static_extra/pc_static/download/data/kibetsu/"
TERMS = []
# The official layout changed from 2014 second half. Start there to keep
# a single, verified parser layout; include the newly published 2027 first half.
for year in range(2014, 2028):
    if year == 2014:
        TERMS.append(("2014", "後期", "fan1404.lzh", "2013-11-01", "2014-04-30"))
        continue
    start_year = year - 1
    TERMS.append((str(year), "前期", f"fan{start_year % 100:02d}10.lzh", f"{start_year}-05-01", f"{start_year}-10-31"))
    if year <= 2026:
        TERMS.append((str(year), "後期", f"fan{year % 100:02d}04.lzh", f"{start_year}-11-01", f"{year}-04-30"))

FIRST_WIDTHS = [4,16,15,4,2,1,6,1,2,3,2,2,4,4,3,3,3,2,2,3]
COURSE_FIELDS = ("starts", "top2_percent", "avg_st", "avg_st_rank")
TERM_WIDTHS = [2,2,2,4,4,4,1,8,8,3]
FINISH_WIDTHS = [3,3,3,3,3,3,2,2,2,2,2,2,2,2]
METRICS = [
    "win_rate", "top2_rate", "top3_rate", "avg_st",
    "course1_top3", "course2_top3", "course3_top3",
    "course4_top3", "course5_top3", "course6_top3",
    "course1_avg_st", "course2_avg_st", "course3_avg_st",
    "course4_avg_st", "course5_avg_st", "course6_avg_st",
    "ability_index", "grade_score",
]
GRADE = {"A1": 6, "A2": 5, "B1": 4, "B2": 3}

def fields(raw, widths, encoding):
    out, pos = [], 0
    for width in widths:
        out.append(raw[pos:pos+width].decode(encoding, errors="replace").strip())
        pos += width
    return out, pos

def num(v, scale=1.0):
    try:
        x = float(v)
        if not math.isfinite(x):
            return None
        return x / scale
    except (TypeError, ValueError):
        return None

def parse_record(raw, term):
    raw = raw.rstrip(b"\r\n")
    if len(raw) < 400:
        return None
    # Official fixed-width data is documented in bytes. Try Shift-JIS first,
    # then CP932 for vendor-specific extensions.
    for encoding in ("cp932", "shift_jis"):
        try:
            head, pos = fields(raw, FIRST_WIDTHS, encoding)
            racer = head[0]
            if not racer.isdigit() or len(racer) != 4:
                continue
            course_stats = []
            for _ in range(6):
                vals, used = fields(raw[pos:], [3,4,3,3], encoding)
                pos += used
                course_stats.append({
                    "starts": int(vals[0] or 0),
                    "top2_percent": num(vals[1], 10),
                    "avg_st": num(vals[2], 100),
                    "avg_st_rank": num(vals[3], 100),
                })
            term_values, used = fields(raw[pos:], TERM_WIDTHS, encoding)
            pos += used
            # Read six course-specific finish counts; derive top-2/top-3
            # from the actual count columns rather than ambiguous "複勝率".
            finish_stats = []
            for _ in range(6):
                vals, used = fields(raw[pos:], FINISH_WIDTHS, encoding)
                pos += used
                finish_counts = [int(x or 0) for x in vals[:6]]
                finish_stats.append(finish_counts)
            if len(raw) < pos + 14:
                continue
            grade = head[4]
            ability = num(term_values[4], 100)
            total_starts = int(head[16] or 0)
            total_top3 = sum(x[0] + x[1] + x[2] for x in finish_stats)
            for idx, counts in enumerate(finish_stats):
                course_starts = course_stats[idx]["starts"]
                course_stats[idx]["top3_percent"] = round(sum(counts[:3]) / course_starts * 100, 2) if course_starts else None
            return {
                "racer_number": racer,
                "name": head[1],
                "branch": head[3],
                "grade": grade,
                "grade_score": GRADE.get(grade),
                "national_win_rate": num(head[12], 100),
                "top2_rate": num(head[13], 10),
                "top3_rate": round(total_top3 / total_starts * 100, 2) if total_starts else None,
                "first_count": int(head[14] or 0),
                "second_count": int(head[15] or 0),
                "starts": int(head[16] or 0),
                "average_st": num(head[19], 100),
                "ability_index": ability,
                "previous_grade": term_values[0],
                "previous_previous_grade": term_values[1],
                "previous_previous_previous_grade": term_values[2],
                "period_start": term_values[7],
                "period_end": term_values[8],
                "training_class": term_values[9],
                "term_year": term[0],
                "term_half": term[1],
                "term_key": term[0] + ("1" if term[1] == "前期" else "2"),
                "courses": course_stats,
                "source_file": term[2],
            }
        except (UnicodeError, ValueError, IndexError):
            continue
    return None

def fetch_archive(term):
    year, half, filename, start, end = term
    url = BASE + filename
    req = urllib.request.Request(url, headers={"User-Agent": "BoatRaceAutoResearch/1.0"})
    with urllib.request.urlopen(req, timeout=45) as response:
        payload = response.read()
    if len(payload) < 1000:
        raise RuntimeError(f"Unexpectedly small official archive: {filename}")
    with tempfile.TemporaryDirectory() as td:
        archive = Path(td) / filename
        archive.write_bytes(payload)
        dest = Path(td) / "extract"
        dest.mkdir()
        proc = subprocess.run(["lha", "x", str(archive)], cwd=dest,
                              capture_output=True, text=True, timeout=90)
        if proc.returncode != 0:
            raise RuntimeError(f"lha failed for {filename}: {proc.stderr[-500:]}")
        candidates = [p for p in dest.rglob("*") if p.is_file()]
        if not candidates:
            raise RuntimeError(f"No extracted file in {filename}")
        records = []
        for path in candidates:
            content = path.read_bytes()
            # Files are record-per-line; tolerate CRLF and final unterminated row.
            for raw in content.splitlines():
                row = parse_record(raw, term)
                if row:
                    row["term_start"] = start
                    row["term_end"] = end
                    records.append(row)
        if len(records) < 500:
            raise RuntimeError(f"Only {len(records)} valid racer rows parsed from {filename}")
        return records, len(payload)

def safe_delta(current, previous, key):
    a, b = current.get(key), previous.get(key)
    return round(a - b, 3) if a is not None and b is not None else None

def main():
    all_rows, archive_meta = [], []
    # Download/extract a small bounded batch concurrently; avoid a long
    # serial wait across 26 archives while keeping load on the official host low.
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(fetch_archive, term): term for term in TERMS}
        for future in as_completed(futures):
            term = futures[future]
            rows, size = future.result()
            all_rows.extend(rows)
            archive_meta.append({
                "term": term[0] + term[1], "file": term[2],
                "records": len(rows), "download_bytes": size,
                "period_start": term[3], "period_end": term[4],
            })
            print(f"Parsed {term[0]} {term[1]}: {len(rows)} racers", flush=True)
    archive_meta.sort(key=lambda x: x["term"])

    # Preserve a compact period panel with only numeric fields needed for trend.
    panel = []
    for row in all_rows:
        item = {k: row.get(k) for k in (
            "racer_number", "name", "branch", "grade", "term_year", "term_half",
            "term_key", "period_start", "period_end", "starts", "national_win_rate",
            "top3_rate", "average_st", "ability_index", "grade_score",
            "previous_grade", "training_class", "source_file"
        )}
        for i, c in enumerate(row["courses"], 1):
            item[f"course{i}_starts"] = c["starts"]
            item[f"course{i}_top2"] = c["top2_percent"]
            item[f"course{i}_top3"] = c["top3_percent"]
            item[f"course{i}_avg_st"] = c["avg_st"]
            item[f"course{i}_avg_st_rank"] = c["avg_st_rank"]
        panel.append(item)
    panel.sort(key=lambda r: (r["racer_number"], r["term_key"]))

    by_racer = {}
    for row in panel:
        by_racer.setdefault(row["racer_number"], []).append(row)
    changes = []
    for racer, rows in by_racer.items():
        rows.sort(key=lambda r: r["term_key"])
        for prev, cur in zip(rows, rows[1:]):
            if int(cur["term_key"]) != int(prev["term_key"]) + (1 if int(prev["term_key"]) % 2 else 1):
                # The encoded year/half is monotonic; require consecutive half-years.
                py, ph = int(prev["term_year"]), 1 if prev["term_half"] == "前期" else 2
                cy, ch = int(cur["term_year"]), 1 if cur["term_half"] == "前期" else 2
                if not (cy == py and ch == ph + 1 or cy == py + 1 and ph == 2 and ch == 1):
                    continue
            starts = cur["starts"] or 0
            prev_starts = prev["starts"] or 0
            enough = starts >= 20 and prev_starts >= 20
            deltas = {m: safe_delta(cur, prev, m) for m in (
                "national_win_rate", "top2_rate", "top3_rate", "average_st", "ability_index", "grade_score"
            )}
            course_deltas = {}
            for c in range(1, 7):
                n = cur.get(f"course{c}_starts") or 0
                pn = prev.get(f"course{c}_starts") or 0
                course_deltas[f"course{c}_top2_delta"] = safe_delta(cur, prev, f"course{c}_top2") if n >= 8 and pn >= 8 else None
                course_deltas[f"course{c}_top3_delta"] = safe_delta(cur, prev, f"course{c}_top3") if n >= 8 and pn >= 8 else None
                course_deltas[f"course{c}_avg_st_delta"] = safe_delta(cur, prev, f"course{c}_avg_st") if n >= 8 and pn >= 8 else None
            changes.append({
                "racer_number": racer, "name": cur["name"], "branch": cur["branch"],
                "from_term": prev["term_year"] + prev["term_half"],
                "to_term": cur["term_year"] + cur["term_half"],
                "from_starts": prev_starts, "to_starts": starts,
                "enough_samples": enough,
                "grade_from": prev["grade"], "grade_to": cur["grade"],
                "grade_change": (GRADE.get(cur["grade"], 0) - GRADE.get(prev["grade"], 0)),
                **deltas, **course_deltas,
            })

    panel_path = OUT / "official_racer_term_panel.csv"
    if panel:
        with panel_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(panel[0].keys()))
            writer.writeheader()
            writer.writerows(panel)
    change_path = OUT / "official_racer_term_changes.csv"
    if changes:
        with change_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(changes[0].keys()))
            writer.writeheader()
            writer.writerows(changes)

    qualified = [x for x in changes if x["enough_samples"]]
    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "source": "BOAT RACE official racer term LZH files",
        "layout_source": "https://www.boatrace.jp/owpc/pc/extra/data/layout.html",
        "download_source": "https://www.boatrace.jp/owpc/pc/extra/data/download.html",
        "terms": archive_meta,
        "racer_count": len(by_racer),
        "term_panel_rows": len(panel),
        "term_comparison_rows": len(changes),
        "comparisons_with_20_plus_starts_in_both_terms": len(qualified),
        "metrics": [
            "national win rate", "top-three rate", "average ST",
            "ability index", "grade change", "course-specific starts/top-two rate/average ST/ST rank; course top-three rates derived from finish counts"
        ],
        "growth_definition": "期別間の差分。前後期それぞれ20走以上を主分析対象とし、コース別比較は各期そのコース8走以上の場合のみ。能力指数・級別は別軸で保持。",
        "limitations": [
            "期別成績は半年単位の集計であり、短期の今節好調を意味しない",
            "前後期の出走数・級別・会場・モーター構成が異なるため単純差分は因果的な成長ではない",
            "平均STはFなどの扱いが公式定義に依存し、期別値の比較に限定する",
            "2014年後期以降のレイアウトを対象とする",
            "出走数が少ない選手やコースは参考値とする",
        ],
    }
    (OUT / "official_racer_term_development.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
