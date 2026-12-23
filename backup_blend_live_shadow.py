#!/usr/bin/env python3
"""Research-only live shadow for fixed selected main + blended backup portfolios.

Does not modify main.py, predictions.csv, race_results.csv, or live ticket selection.
Run after predictions.csv has been refreshed and before race deadlines.
"""
import csv
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path("data")
PREDICTIONS = DATA / "predictions.csv"
RESULTS = DATA / "race_results.csv"
SHADOW = DATA / "backup_blend_live_shadow.csv"
EVALUATION = DATA / "backup_blend_live_shadow_evaluation.csv"
SUMMARY = DATA / "backup_blend_live_shadow_evaluation.json"
JST = ZoneInfo("Asia/Tokyo")
K_VALUES = (1, 2, 3)

SHADOW_FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "captured_at",
    "selection_model", "main_fixed",
    "selected_backup", "baseline_backup",
    "k1_backup", "k2_backup", "k3_backup",
]
EVAL_FIELDS = SHADOW_FIELDS + [
    "winning_combination", "payout_yen", "current_selected_hit",
    "k1_hit", "k2_hit", "k3_hit",
]


def read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def deadline(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JST)
        return dt.astimezone(JST)
    except ValueError:
        return None


def blend_backup(main, selected, baseline, baseline_slots):
    chosen = []

    def add(items):
        for ticket in items:
            if ticket not in main and ticket not in chosen and len(chosen) < 3:
                chosen.append(ticket)

    add(baseline[:baseline_slots])
    add(selected[:3 - baseline_slots])
    # Deterministic fill if overlap with the fixed main list reduced the count.
    add(baseline if baseline_slots else selected)
    add(selected if baseline_slots else baseline)
    if len(chosen) != 3:
        raise ValueError("Could not construct three unique backup tickets")
    return chosen


def validate_portfolio(main, backup):
    return (len(main) == 3 and len(backup) == 3
            and len(set(main + backup)) == 6)


def metrics(rows, hit_field):
    n = len(rows)
    hits = sum(int(r[hit_field]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[hit_field]))
    stake = n * 600
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2) if n else 0,
        "gross_stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "gross_roi_percent": round(100 * returned / stake, 2) if n else 0,
        "refunds_accounted": False,
    }


def main():
    now = datetime.now(JST)
    predictions = read_csv(PREDICTIONS)
    results = read_csv(RESULTS)
    if not predictions:
        raise SystemExit("data/predictions.csv is missing or empty")

    existing = read_csv(SHADOW)
    existing_map = {key(r): r for r in existing}
    if len(existing_map) != len(existing):
        raise SystemExit("Duplicate keys in append-only shadow file")

    captured = now.strftime("%Y-%m-%d %H:%M:%S")
    added = 0
    for p in predictions:
        race_key = key(p)
        if not all(race_key) or race_key in existing_map:
            continue
        close = deadline(p.get("closed_at"))
        if close is None or close <= now:
            continue

        main_tickets = split(p.get("main_candidates"))
        selected = split(p.get("backup_candidates"))
        baseline = split(p.get("baseline_backup_candidates"))
        if len(main_tickets) != 3 or len(selected) != 3 or len(baseline) != 3:
            continue
        if len(set(main_tickets + selected)) != 6:
            continue
        if len(set(main_tickets + baseline)) != 6:
            continue

        blends = {f"k{k}": blend_backup(main_tickets, selected, baseline, k)
                  for k in K_VALUES}
        if any(not validate_portfolio(main_tickets, backup)
               for backup in blends.values()):
            raise SystemExit(f"Invalid six-ticket portfolio: {race_key}")

        row = {
            "date": race_key[0], "stadium_number": race_key[1],
            "race_number": race_key[2], "closed_at": p.get("closed_at", ""),
            "captured_at": captured,
            "selection_model": p.get("selection_model", ""),
            "main_fixed": ";".join(main_tickets),
            "selected_backup": ";".join(selected),
            "baseline_backup": ";".join(baseline),
            **{f"{tag}_backup": ";".join(tickets)
               for tag, tickets in blends.items()},
        }
        existing.append(row)
        existing_map[race_key] = row
        added += 1

    existing.sort(key=lambda r: (r["date"], int(r["stadium_number"]),
                                 int(r["race_number"])))
    write_csv(SHADOW, SHADOW_FIELDS, existing)

    result_map = {key(r): r for r in results}
    evaluated = []
    for row in existing:
        result = result_map.get(key(row))
        if not result:
            continue
        winning = (result.get("winning_combination") or "").strip()
        payout = result.get("payout_yen")
        if not winning or payout in (None, ""):
            continue
        main_tickets = split(row["main_fixed"])
        current = main_tickets + split(row["selected_backup"])
        record = {
            **row,
            "winning_combination": winning,
            "payout_yen": int(float(payout)),
            "current_selected_hit": int(winning in set(current)),
        }
        for k in K_VALUES:
            tickets = main_tickets + split(row[f"k{k}_backup"])
            if len(tickets) != 6 or len(set(tickets)) != 6:
                raise SystemExit(f"Invalid frozen k{k} portfolio: {key(row)}")
            record[f"k{k}_hit"] = int(winning in set(tickets))
        evaluated.append(record)

    evaluated.sort(key=lambda r: (r["date"], int(r["stadium_number"]),
                                  int(r["race_number"])))
    write_csv(EVALUATION, EVAL_FIELDS, evaluated)

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "append_only_shadow": True,
        "races_captured": len(existing),
        "new_rows_added": added,
        "evaluated_races": len(evaluated),
        "refunds_accounted": False,
        "note": "ROI is gross six-ticket ROI; race_results.csv has no returned-lane field. Apply official refunds separately before net ROI decisions.",
        "policies": {
            "current_selected": metrics(evaluated, "current_selected_hit"),
            **{f"baseline_backup_slots_{k}": metrics(evaluated, f"k{k}_hit")
               for k in K_VALUES},
        },
        "daily": {},
    }
    for date in sorted({r["date"] for r in evaluated}):
        subset = [r for r in evaluated if r["date"] == date]
        summary["daily"][date] = {
            "current_selected": metrics(subset, "current_selected_hit"),
            **{f"baseline_backup_slots_{k}": metrics(subset, f"k{k}_hit")
               for k in K_VALUES},
        }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
    print(json.dumps({
        "new_rows_added": added,
        "total_shadow_races": len(existing),
        "evaluated_races": len(evaluated),
        "summary": str(SUMMARY),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
