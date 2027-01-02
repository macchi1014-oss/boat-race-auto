#!/usr/bin/env python3
"""Independent paired audit for backup selection; research-only, no model writes."""
import csv, json
from collections import defaultdict
from datetime import datetime

PATH = "data/backup_blend_live_shadow_evaluation.csv"
STAKE = 600

with open(PATH, newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

keys = [(r["date"], r["stadium_number"], r["race_number"]) for r in rows]
assert len(keys) == len(set(keys)), "duplicate race key"

def evaluate(hit_key, cap=None, trim_largest=False):
    data = []
    for r in rows:
        hit = int(r[hit_key])
        payout = int(r["payout_yen"]) if hit else 0
        data.append({"date": r["date"], "venue": r["stadium_number"],
                     "closed": r["closed_at"], "hit": hit, "payout": payout})
    if trim_largest:
        largest = max((x["payout"] for x in data), default=0)
        for x in data:
            if x["payout"] == largest:
                x["payout"] = 0
    if cap is not None:
        for x in data:
            x["payout"] = min(x["payout"], cap)
    data.sort(key=lambda x: (x["closed"], x["date"], int(x["venue"])))
    hits = sum(x["hit"] for x in data)
    returned = sum(x["payout"] for x in data)
    balance = peak = max_dd = 0
    for x in data:
        balance += x["payout"] - STAKE
        peak = max(peak, balance)
        max_dd = max(max_dd, peak - balance)
    return {"n": len(data), "hits": hits, "hit_rate_pct": round(100*hits/len(data), 3),
            "stake_yen": STAKE*len(data), "return_yen": returned,
            "roi_pct": round(100*returned/(STAKE*len(data)), 3),
            "net_yen": returned-STAKE*len(data), "max_drawdown_yen": max_dd}

def subgroup(field, hit_key):
    groups = defaultdict(list)
    for r in rows: groups[r[field]].append(r)
    out = {}
    for k, group in sorted(groups.items()):
        out[k] = {"n": len(group),
                  "hits": sum(int(r[hit_key]) for r in group),
                  "return_yen": sum(int(r["payout_yen"]) for r in group if int(r[hit_key]))}
    return out

capture_leads = []
for r in rows:
    captured = datetime.strptime(r["captured_at"], "%Y-%m-%d %H:%M:%S")
    closed = datetime.strptime(r["closed_at"], "%Y-%m-%d %H:%M:%S")
    capture_leads.append((closed-captured).total_seconds()/60)

result = {
    "source": PATH, "rows": len(rows), "unique_races": len(set(keys)),
    "date_range": [min(r["date"] for r in rows), max(r["date"] for r in rows)],
    "date_count": len(set(r["date"] for r in rows)),
    "venue_count": len(set(r["stadium_number"] for r in rows)),
    "temporal_order_violations": sum(x < 0 for x in capture_leads),
    "capture_lead_minutes_min": round(min(capture_leads), 2),
    "current": evaluate("current_selected_hit"),
    "baseline_k1": evaluate("k1_hit"),
    "current_cap_10000": evaluate("current_selected_hit", cap=10000),
    "baseline_cap_10000": evaluate("k1_hit", cap=10000),
    "current_drop_largest": evaluate("current_selected_hit", trim_largest=True),
    "baseline_drop_largest": evaluate("k1_hit", trim_largest=True),
    "daily_current": subgroup("date", "current_selected_hit"),
    "daily_baseline": subgroup("date", "k1_hit"),
    "venue_current": subgroup("stadium_number", "current_selected_hit"),
    "venue_baseline": subgroup("stadium_number", "k1_hit"),
}
print(json.dumps(result, ensure_ascii=False, indent=2))
