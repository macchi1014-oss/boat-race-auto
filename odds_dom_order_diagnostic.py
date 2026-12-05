#!/usr/bin/env python3
"""One-shot diagnostic for the official trifecta odds table DOM order."""
import json
import requests
from bs4 import BeautifulSoup
from official_trifecta_odds_snapshot import parse_official_odds_html

URL = "https://www.boatrace.jp/owpc/pc/race/odds3t"
PARAMS = {"hd": "20261205", "jcd": "17", "rno": "10"}

def main():
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (compatible; BoatRaceResearch/1.0)",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ja,en-US;q=0.8",
    })
    response = session.get(URL, params=PARAMS, timeout=25)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or response.encoding or "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")
    mapped_values, mapped_order = parse_official_odds_html(response.text)
    cells = soup.select("td.oddsPoint")
    if len(cells) != 120:
        raise SystemExit(f"Expected 120 oddsPoint cells, got {len(cells)}")
    rows = {}
    target_table = cells[0].find_parent("table")
    table_headers = [th.get_text(" ", strip=True) for th in target_table.select("thead th")] if target_table else []
    for index, cell in enumerate(cells):
        tr = cell.find_parent("tr")
        table = cell.find_parent("table")
        row_index = list(table.find_all("tr")).index(tr) if table and tr else -1
        odds_cells_in_row = tr.select("td.oddsPoint") if tr else []
        col_index = odds_cells_in_row.index(cell) if cell in odds_cells_in_row else -1
        rows.setdefault(row_index, []).append({
            "flat_index": index,
            "col_index": col_index,
            "value": cell.get_text(" ", strip=True),
            "row_text": tr.get_text(" ", strip=True)[:180] if tr else "",
        })
    report = {
        "url": response.url,
        "http_status": response.status_code,
        "title": soup.title.get_text(" ", strip=True) if soup.title else "",
        "cell_count": len(cells),
        "dom_mapping_count": len(mapped_values),
        "dom_mapping_first_18": mapped_order[:18],
        "rows_with_odds": len(rows),
        "table_headers": table_headers,
        "first_3_rows_all_cells": [
            {"row": i, "cells": [
                {"tag": td.name, "class": td.get("class", []), "text": td.get_text(" ", strip=True),
                 "rowspan": td.get("rowspan"), "colspan": td.get("colspan")}
                for td in (target_table.find_all("tr")[i].find_all(["th", "td"], recursive=False))
            ]}
            for i in range(min(4, len(target_table.find_all("tr"))))
        ] if target_table else [],
        "first_36_flat": [
            {"index": i, "value": cells[i].get_text(" ", strip=True),
             "row": next((r for r, entries in rows.items()
                          if any(e["flat_index"] == i for e in entries)), None)}
            for i in range(36)
        ],
        "all_rows": [
            {"row": row, "cells": entries}
            for row, entries in list(rows.items())
        ],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
