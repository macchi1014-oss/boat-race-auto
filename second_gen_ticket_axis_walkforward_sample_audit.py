#!/usr/bin/env python3
"""Audit chronological sample depth available to daily ticket-axis walk-forward."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON = Path("data/second_gen_ticket_axis_walkforward_sample_audit.json")
OUT_CSV = Path("data/second_gen_ticket_axis_walkforward_sample_audit.csv")
MIN_PRIOR_SETTLED = 100


def main():
    grouped = {}
    source_base_only_rows = 0
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if row.get("variant") != "base_only":
                continue
            source_base_only_rows += 1
            key = (row["date"], row["stadium_number"], row["race_number"])
            if key in grouped:
                raise SystemExit(f"Duplicate base_only race row: {key}")
            grouped[key] = row

    if source_base_only_rows != len(grouped):
        raise SystemExit("base_only source row count does not reconcile with unique race keys")

    by_date = defaultdict(list)
    for (date, _, _), row in grouped.items():
        by_date[date].append(row)

    dates = sorted(by_date)
    daily = []
    for date in dates:
        prior = [r for d in dates if d < date for r in by_date[d]
                 if r.get("payout_yen") not in ("", None)]
        target = by_date[date]
        settled_target = [r for r in target if r.get("payout_yen") not in ("", None)]
        daily.append({
            "date": date,
            "prior_settled_races": len(prior),
            "target_races": len(target),
            "target_settled_races": len(settled_target),
            "eligible_for_walkforward": len(prior) >= MIN_PRIOR_SETTLED and bool(settled_target),
        })

    eligible = [r for r in daily if r["eligible_for_walkforward"]]
    if not eligible:
        raise SystemExit("No target dates have sufficient prior settled history")

    result = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "strict_prior_calendar_dates_only": True,
        "settled_prior_races_only": True,
        "minimum_prior_settled_races": MIN_PRIOR_SETTLED,
        "source_races": len(grouped),
        "source_base_only_rows": source_base_only_rows,
        "duplicate_race_keys": 0,
        "source_date_range": [dates[0], dates[-1]],
        "source_dates": len(dates),
        "eligible_target_dates": len(eligible),
        "eligible_target_date_range": [eligible[0]["date"], eligible[-1]["date"]],
        "eligible_target_races": sum(r["target_races"] for r in eligible),
        "eligible_settled_target_races": sum(r["target_settled_races"] for r in eligible),
        "daily_sample_depth": daily,
        "caveat": "Only settled races on strictly earlier calendar dates count toward training eligibility.",
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "date", "prior_settled_races", "target_races",
            "target_settled_races", "eligible_for_walkforward"
        ])
        writer.writeheader()
        writer.writerows(daily)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
