#!/usr/bin/env python3
"""Research-only historical archive replay. Outcomes are joined after prediction."""
import concurrent.futures
import csv
import json
import time
from datetime import date, timedelta
from collections import defaultdict
from itertools import permutations
from pathlib import Path

import requests

OUT = Path("data/historical_archive_shadow")
OUT.mkdir(parents=True, exist_ok=True)
SOURCES = ("programs", "previews", "results")
BASE = "https://boatraceopenapi.github.io"
HEADERS = {"User-Agent": "boat-race-auto-research/1.0"}
# Source snapshots are final historical files; do not treat them as live-time captures.
STAKE = 600
START_DATE = date(2025, 1, 1)
END_DATE = date(2025, 12, 31)
DATES = [(START_DATE + timedelta(days=i)).isoformat()
         for i in range((END_DATE - START_DATE).days + 1)]


def fetch(session, source, date):
    compact = date.replace("-", "")
    url = f"{BASE}/{source}/v3/{date[:4]}/{compact}.json"
    for attempt in range(4):
        try:
            response = session.get(url, headers=HEADERS, timeout=35)
            if response.status_code == 404:
                return None, "not_found"
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict) or not isinstance(payload.get(source), list):
                raise ValueError(f"unexpected {source} response shape")
            return payload[source], None
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            if attempt == 3:
                return None, error
            time.sleep(1 + attempt * 1.5)


def fetch_date(date):
    session = requests.Session()
    payload, errors = {}, {}
    for source in SOURCES:
        rows, error = fetch(session, source, date)
        if error:
            errors[source] = error
        else:
            payload[source] = rows
    session.close()
    return date, payload, errors


def number(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        value = float(value)
        return value if value == value and abs(value) != float("inf") else None
    except (TypeError, ValueError):
        return None


def key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")),
            str(row.get("number", "")))


def index(rows):
    return {key(row): row for row in rows if isinstance(row, dict)}


def build_boats(program, preview):
    pboats = {str(b.get("racer_boat_number")): b for b in (program.get("boats") or [])
              if b.get("racer_boat_number") is not None}
    vboats = {str(b.get("racer_boat_number")): b for b in (preview.get("boats") or [])
              if b.get("racer_boat_number") is not None}
    if set(pboats) != set(map(str, range(1, 7))):
        return None
    boats = {}
    for lane in map(str, range(1, 7)):
        p, v = pboats[lane], vboats.get(lane) or {}
        exhibition = number(v.get("racer_exhibition_time"))
        if exhibition == 0:
            exhibition = None
        boats[lane] = {
            "national_win_rate": p.get("racer_national_top_1_percent"),
            "local_win_rate": p.get("racer_local_top_1_percent"),
            "motor_top_2_percent": p.get("racer_assigned_motor_top_2_percent"),
            "average_start_timing": p.get("racer_average_start_timing"),
            "exhibition_time": exhibition,
        }
    return boats


def rank_points(boats, field, higher, weight):
    values = [(lane, number(boats[lane].get(field))) for lane in map(str, range(1, 7))]
    if any(value is None for _, value in values):
        return {}
    # Stable sorting preserves lane order for exact ties, as in main.py.
    values.sort(key=lambda item: item[1], reverse=higher)
    return {lane: (6 - i) * weight for i, (lane, _) in enumerate(values)}


def make_tickets(scores):
    top4 = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    if len(top4) != 4:
        return None
    combos = []
    for a, b, c in permutations(top4, 3):
        combos.append((scores[a] * 3 + scores[b] * 2 + scores[c], a, b, c))
    combos.sort(key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))
    main = ["-".join(x[1:]) for x in combos[:3]]
    axis = combos[0][1]
    main_set = set(main)
    backup = ["-".join(x[1:]) for x in combos if x[1] != axis and "-".join(x[1:]) not in main_set][:3]
    if len(main) != 3 or len(backup) != 3 or len(set(main + backup)) != 6:
        return None
    return {"main": main, "backup": backup}


def predict(boats, variant):
    metrics = [
        ("national_win_rate", True, 2), ("local_win_rate", True, 1),
        ("motor_top_2_percent", True, 2), ("average_start_timing", False, 1),
        ("exhibition_time", False, 2),
    ]
    if variant == "motor_st":
        metrics = [("motor_top_2_percent", True, 2), ("average_start_timing", False, 1)]
    scores = {str(lane): 0.0 for lane in range(1, 7)}
    used = 0
    for field, higher, weight in metrics:
        points = rank_points(boats, field, higher, weight)
        if points:
            used += 1
            for lane, value in points.items():
                scores[lane] += value
    if (variant == "baseline" and used < 3) or (variant == "motor_st" and used != 2):
        return None
    return make_tickets(scores)


def get_payouts(result):
    payouts = {}
    for item in ((result.get("payouts") or {}).get("trifecta") or []):
        combo = str(item.get("combination") or "").strip()
        amount = number(item.get("amount"))
        if combo and amount is not None and amount > 0:
            payouts[combo] = int(amount)
    return payouts


def evaluate(tickets, payouts):
    main_return = sum(payouts.get(t, 0) for t in tickets["main"])
    backup_return = sum(payouts.get(t, 0) for t in tickets["backup"])
    return {
        "hit": int(main_return + backup_return > 0),
        "main_hit": int(main_return > 0),
        "backup_hit": int(backup_return > 0),
        "return_yen": main_return + backup_return,
        "main_return_yen": main_return,
        "backup_return_yen": backup_return,
    }


def summarize(rows):
    n = len(rows)
    if not n:
        return {"races": 0, "hits": 0, "hit_rate_percent": None,
                "stake_yen": 0, "return_yen": 0, "profit_yen": 0, "roi_percent": None}
    hits = sum(int(r["hit"]) for r in rows)
    returned = sum(int(r["return_yen"]) for r in rows)
    stake = n * STAKE
    return {"races": n, "hits": hits, "hit_rate_percent": round(100 * hits / n, 2),
            "stake_yen": stake, "return_yen": returned, "profit_yen": returned - stake,
            "roi_percent": round(100 * returned / stake, 2)}


def main():
    downloaded, errors = {}, {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(fetch_date, date) for date in DATES]
        for future in concurrent.futures.as_completed(futures):
            date, payload, date_errors = future.result()
            downloaded[date] = payload
            if date_errors:
                errors[date] = date_errors

    output, diagnostics = [], {}
    for date in DATES:
        payload = downloaded.get(date) or {}
        if not all(source in payload for source in SOURCES):
            diagnostics[date] = {"status": "incomplete_source",
                                 "available_sources": sorted(payload),
                                 "errors": errors.get(date, {})}
            continue
        programs, previews, results = (index(payload[s]) for s in SOURCES)
        skipped, paired = defaultdict(int), 0
        for race_key in sorted(set(programs) & set(previews) & set(results)):
            boats = build_boats(programs[race_key], previews[race_key])
            if boats is None:
                skipped["invalid_six_boats"] += 1
                continue
            # Both ticket sets are created before any result/payout is read.
            tickets = {v: predict(boats, v) for v in ("baseline", "motor_st")}
            if tickets["baseline"] is None:
                skipped["baseline_insufficient_metrics"] += 1
                continue
            payouts = get_payouts(results[race_key])
            if not payouts:
                skipped["missing_or_void_trifecta_payout"] += 1
                continue
            if tickets["motor_st"] is None:
                skipped["motor_st_insufficient_metrics"] += 1
                continue
            paired += 1
            for variant, ticket_set in tickets.items():
                output.append({
                    "date": race_key[0], "stadium_number": race_key[1],
                    "race_number": race_key[2], "variant": variant,
                    "main_candidates": ";".join(ticket_set["main"]),
                    "backup_candidates": ";".join(ticket_set["backup"]),
                    **evaluate(ticket_set, payouts), "six_unique": 1,
                })
        diagnostics[date] = {
            "status": "ok", "program_races": len(programs),
            "preview_races": len(previews), "result_races": len(results),
            "paired_races": paired, "skipped": dict(skipped),
        }

    if not output:
        raise SystemExit("No historical paired races were evaluated.")
    base_rows = [r for r in output if r["variant"] == "baseline"]
    motor_rows = [r for r in output if r["variant"] == "motor_st"]
    if len(base_rows) != len(motor_rows):
        raise SystemExit("Variant sample counts differ; refusing an unpaired comparison.")

    def metrics_for(date_rows, variant):
        return summarize([r for r in date_rows if r["variant"] == variant])

    by_date = {}
    for date in sorted({r["date"] for r in base_rows}):
        subset = [r for r in output if r["date"] == date]
        by_date[date] = {"baseline": metrics_for(subset, "baseline"),
                         "motor_st": metrics_for(subset, "motor_st")}
    by_quarter = {}
    for q in range(1, 5):
        months = range((q - 1) * 3 + 1, q * 3 + 1)
        subset = [r for r in output if int(r["date"][5:7]) in months]
        by_quarter[f"2025-Q{q}"] = {
            "baseline": metrics_for(subset, "baseline"),
            "motor_st": metrics_for(subset, "motor_st"),
        }

    output.sort(key=lambda r: (r["date"], int(r["stadium_number"]),
                               int(r["race_number"]), r["variant"]))
    csv_path = OUT / "historical_archive_shadow.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)

    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_pre_result_prediction": True,
        "same_race_paired_comparison": True,
        "sample_rule": "Every calendar day from 2025-01-01 through 2025-12-31",
        "source_endpoints": {
            s: f"https://boatraceopenapi.github.io/{s}/v3/YYYY/YYYYMMDD.json"
            for s in SOURCES
        },
        "stake_assumption": "600 yen per race (six trifecta tickets x 100 yen); hypothetical only",
        "sample_dates_requested": len(DATES),
        "sample_dates_with_complete_sources": sum(v["status"] == "ok" for v in diagnostics.values()),
        "paired_races": len(base_rows),
        "date_range": [min(r["date"] for r in base_rows), max(r["date"] for r in base_rows)],
        "variants": {
            "baseline": summarize(base_rows),
            "motor_st": summarize(motor_rows),
        },
        "by_quarter": by_quarter,
        "by_date": by_date,
        "date_diagnostics": diagnostics,
        "source_errors": errors,
        "caveats": [
            "Historical preview values are final archived snapshots, not proof of the exact value visible before the deadline.",
            "Only program and preview fields are used to form tickets; results and payouts are joined afterward as labels.",
            "All 365 calendar dates in 2025 are requested; dates without races or missing source files are recorded separately.",
            "Public API data may contain omissions or errors; verify important findings against official records.",
            "Six tickets x 100 yen is a hypothetical accounting assumption, not a purchase record.",
            "Relative improvement does not establish positive expected value or future profitability.",
        ],
    }
    (OUT / "historical_archive_shadow.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "paired_races": report["paired_races"],
        "date_range": report["date_range"],
        "variants": report["variants"],
        "by_quarter": report["by_quarter"],
        "complete_dates": report["sample_dates_with_complete_sources"],
        "source_errors": errors,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
