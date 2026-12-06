#!/usr/bin/env python3
"""Research-only, rate-limited snapshots of official BOAT RACE trifecta odds."""
import itertools
import json
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

JST = ZoneInfo("Asia/Tokyo")
API_URL = "https://boatraceopenapi.github.io/api/v1/today.json"
ODDS_URL = "https://www.boatrace.jp/owpc/pc/race/odds3t"
OUT = Path("data/official_trifecta_odds_snapshots.jsonl")
DIAG = Path("data/official_trifecta_odds_capture_diagnostics.json")
LOOKAHEAD_MINUTES = 90
MINUTES_AFTER_START = 3
COOLDOWN_MINUTES = 8
MAX_RACES_PER_RUN = 8
REQUEST_INTERVAL_SECONDS = 1.25
RETENTION_DAYS = 30
COMBINATIONS = [
    f"{a}-{b}-{c}"
    for a, b, c in itertools.permutations(range(1, 7), 3)
]



def parse_official_odds_html(html):
    """Map official DOM cells to combinations using the table's boat headers and rowspans."""
    soup = BeautifulSoup(html, "html.parser")
    cells = soup.select("td.oddsPoint")
    if len(cells) != 120:
        raise ValueError(
            f"expected 120 td.oddsPoint cells, got {len(cells)}; "
            f"html_chars={len(html)}; title={soup.title.get_text(' ', strip=True) if soup.title else ''}"
        )
    table = cells[0].find_parent("table")
    if table is None:
        raise ValueError("official odds table not found")
    rows = table.find_all("tr")
    if not rows:
        raise ValueError("official odds table has no rows")
    header_cells = rows[0].find_all(["th", "td"], recursive=False)
    header_boats = [
        cell.get_text(" ", strip=True)
        for cell in header_cells[::2]
    ]
    if len(header_boats) != 6 or header_boats != [str(i) for i in range(1, 7)]:
        raise ValueError(f"unexpected official odds headers: {header_boats!r}")

    # Expand HTML rowspans into a logical 18-column grid (six groups of 2 boat
    # numbers plus one odds cell), preserving the DOM's actual combination order.
    grid = [{} for _ in rows]
    odds_positions = []
    for row_index, row in enumerate(rows[1:], start=1):
        col_index = 0
        direct_cells = row.find_all(["th", "td"], recursive=False)
        for cell in direct_cells:
            while col_index in grid[row_index]:
                col_index += 1
            value = cell.get_text(" ", strip=True)
            grid[row_index][col_index] = value
            rowspan = int(cell.get("rowspan") or 1)
            for offset in range(1, rowspan):
                target_row = row_index + offset
                if target_row < len(grid):
                    grid[target_row][col_index] = value
            if "oddsPoint" in (cell.get("class") or []):
                odds_positions.append((row_index, col_index, value))
            col_index += 1

    values = {}
    ordered = []
    for row_index, col_index, raw in odds_positions:
        group = col_index // 3
        if col_index % 3 != 2 or group >= 6:
            raise ValueError(f"unexpected odds cell position row={row_index} col={col_index}")
        first = header_boats[group]
        second = grid[row_index].get(group * 3)
        third = grid[row_index].get(group * 3 + 1)
        combo = f"{first}-{second}-{third}"
        if combo not in COMBINATIONS or combo in values:
            raise ValueError(f"invalid or duplicate DOM combination {combo!r}")
        match = re.fullmatch(r"\d+(?:\.\d+)?", raw.replace(",", ""))
        if not match:
            raise ValueError(f"invalid odds cell for {combo}: {raw!r}")
        value = float(match.group(0))
        if value <= 0:
            raise ValueError(f"non-positive odds for {combo}: {raw!r}")
        values[combo] = value
        ordered.append({"combination": combo, "odds": value, "row": row_index, "column_group": group + 1})

    if len(values) != 120 or set(values) != set(COMBINATIONS):
        missing = sorted(set(COMBINATIONS) - set(values))
        extra = sorted(set(values) - set(COMBINATIONS))
        raise ValueError(
            f"DOM combination coverage failed: count={len(values)} missing={missing[:5]} extra={extra[:5]}"
        )
    return values, ordered


def parse_datetime(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=JST)
        return parsed.astimezone(JST)
    except (TypeError, ValueError):
        return None



def mark_legacy_snapshot_records():
    """Preserve old raw snapshots but explicitly exclude their unverified combo mapping."""
    if not OUT.exists():
        return 0
    rewritten = []
    marked = 0
    verified_metadata_added = 0
    with OUT.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                item = json.loads(line)
                if "odds_mapping_version" not in item:
                    item["odds_mapping_version"] = "legacy_flat_permutation_v0"
                    item["mapping_verified"] = False
                    item["mapping_note"] = (
                        "Legacy flat-cell zip did not follow official DOM row/column order; "
                        "retain for audit only, exclude from combination-level analysis."
                    )
                    marked += 1
                elif item.get("odds_mapping_version") == "official_dom_grid_v1" and "mapping_verified" not in item:
                    item["mapping_verified"] = True
                    verified_metadata_added += 1
                rewritten.append(json.dumps(item, ensure_ascii=False, separators=(",", ":")))
            except (ValueError, TypeError):
                rewritten.append(line.rstrip("\n"))
    if marked or verified_metadata_added:
        OUT.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
    return {"legacy_marked": marked, "verified_metadata_added": verified_metadata_added}


def load_latest():
    latest = {}
    if not OUT.exists():
        return latest
    with OUT.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                item = json.loads(line)
                key = (item["date"], str(item["stadium_number"]), str(item["race_number"]))
                captured = parse_datetime(item.get("captured_at"))
                if captured and (key not in latest or captured > latest[key]):
                    latest[key] = captured
            except (ValueError, KeyError, TypeError):
                continue
    return latest


def fetch_odds(session, date8, stadium, race_number):
    params = {"hd": date8, "jcd": f"{int(stadium):02d}", "rno": str(int(race_number))}
    response = session.get(ODDS_URL, params=params, timeout=22)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or response.encoding or "utf-8"
    values, _ordered = parse_official_odds_html(response.text)
    return values, response


def prune_old_records(now):
    if not OUT.exists():
        return 0
    cutoff = now - timedelta(days=RETENTION_DAYS)
    kept = []
    removed = 0
    with OUT.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                item = json.loads(line)
                captured = parse_datetime(item.get("captured_at"))
                if captured and captured >= cutoff:
                    kept.append(line.rstrip("\n"))
                else:
                    removed += 1
            except (ValueError, TypeError):
                removed += 1
    OUT.write_text("\n".join(kept) + ("\n" if kept else ""), encoding="utf-8")
    return removed


def main():
    now = datetime.now(JST)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    migration = mark_legacy_snapshot_records()
    latest = load_latest()
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "ja,en-US;q=0.8",
        "Referer": "https://www.boatrace.jp/owpc/pc/race/index",
        "Upgrade-Insecure-Requests": "1",
    })

    diagnostics = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "captured_at": now.isoformat(timespec="seconds"),
        "legacy_records_marked_unverified": migration["legacy_marked"],
        "verified_metadata_added": migration["verified_metadata_added"],
        "attempted": 0,
        "saved": 0,
        "skipped_cooldown": 0,
        "errors": [],
        "records": [],
    }
    try:
        response = session.get(API_URL, timeout=20)
        response.raise_for_status()
        payload = response.json()
    except Exception as exc:
        diagnostics["api_error"] = f"{type(exc).__name__}: {exc}"
        DIAG.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(diagnostics, ensure_ascii=False))
        return

    candidates = []
    stadiums = (payload.get("programs") or {}).get("stadiums") or {}
    for stadium_key, stadium_data in stadiums.items():
        for race_key, race in ((stadium_data or {}).get("races") or {}).items():
            deadline = parse_datetime(race.get("closed_at"))
            if deadline is None:
                continue
            minutes_left = (deadline - now).total_seconds() / 60
            if not MINUTES_AFTER_START < minutes_left <= LOOKAHEAD_MINUTES:
                continue
            date_value = str(race.get("date") or now.strftime("%Y-%m-%d"))
            stadium = int(race.get("stadium_number") or stadium_key)
            race_number = int(race.get("race_number") or race_key)
            key = (date_value, str(stadium), str(race_number))
            previous = latest.get(key)
            if previous and now - previous < timedelta(minutes=COOLDOWN_MINUTES):
                diagnostics["skipped_cooldown"] += 1
                continue
            candidates.append((deadline, date_value, stadium, race_number, key))

    # Spread limited capture capacity across all eligible races before repeating a race.
    # Uncaptured races go first; then revisit the stalest snapshot, with deadline as tie-breaker.
    candidates.sort(key=lambda item: (
        latest.get(item[4]) is not None,
        latest.get(item[4]) or datetime.min.replace(tzinfo=JST),
        item[0],
    ))
    selected = candidates[:MAX_RACES_PER_RUN]
    diagnostics["eligible_races"] = len(candidates)
    diagnostics["selected_races"] = len(selected)

    for index, (deadline, date_value, stadium, race_number, key) in enumerate(selected):
        diagnostics["attempted"] += 1
        try:
            odds, response = fetch_odds(
                session, date_value.replace("-", ""), stadium, race_number
            )
            record = {
                "date": date_value,
                "stadium_number": stadium,
                "race_number": race_number,
                "closed_at": deadline.isoformat(timespec="seconds"),
                "captured_at": datetime.now(JST).isoformat(timespec="seconds"),
                "minutes_to_deadline": round((deadline - datetime.now(JST)).total_seconds() / 60, 2),
                "source": "official_boatrace_odds3t",
                "http_status": response.status_code,
                "response_seconds": round(response.elapsed.total_seconds(), 3),
                "combination_count": len(odds),
                "odds_mapping_version": "official_dom_grid_v1",
                "mapping_verified": True,
                "odds": odds,
            }
            with OUT.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
            latest[key] = parse_datetime(record["captured_at"])
            diagnostics["saved"] += 1
            diagnostics["records"].append({
                "date": date_value, "stadium_number": stadium,
                "race_number": race_number, "combination_count": len(odds),
            })
        except Exception as exc:
            diagnostics["errors"].append({
                "date": date_value, "stadium_number": stadium,
                "race_number": race_number, "error": f"{type(exc).__name__}: {exc}",
            })
        if index + 1 < len(selected):
            time.sleep(REQUEST_INTERVAL_SECONDS)

    diagnostics["pruned_records"] = prune_old_records(now)
    DIAG.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(diagnostics, ensure_ascii=False))


if __name__ == "__main__":
    main()
