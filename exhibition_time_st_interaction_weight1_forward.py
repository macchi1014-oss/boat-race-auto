#!/usr/bin/env python3
"""Prospective, append-only forward shadow for exhibition ST x exhibition-time interaction (weight 1.0)."""
import csv, json
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

from exhibition_time_st_interaction_research import DATA, dt, rows, key, ranks, combos, summary

JST = timezone(timedelta(hours=9))
DATA_PATH = Path(DATA)
LEDGER = DATA_PATH / "exhibition_time_st_interaction_forward_1_0.csv"
SCORE_CSV = DATA_PATH / "exhibition_time_st_interaction_forward_1_0_scored.csv"
REPORT = DATA_PATH / "exhibition_time_st_interaction_forward_1_0.json"
WEIGHT = 1.0
FREEZE_WINDOW_MINUTES = 10


def read_ledger():
    if not LEDGER.exists():
        return []
    with LEDGER.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def freeze_new(predictions, snapshots, now):
    existing = read_ledger()
    known = {(x["date"], str(x["stadium"]), str(x["race"])) for x in existing}
    added = []
    today = now.date().isoformat()
    for k, (generated, pred) in sorted(predictions.items(), key=lambda x: x[1][0]):
        # Only freeze races on the current local date, while still before deadline.
        # This prevents retroactively creating "forward" forecasts for prior dates.
        if k[0] != today or k in known:
            continue
        deadline = dt(pred.get("closed_at"))
        if not deadline or not (generated < deadline and deadline - timedelta(minutes=FREEZE_WINDOW_MINUTES) <= now < deadline):
            continue
        eligible = [(t, s) for t, s in snapshots.get(k, []) if generated <= t < deadline and t <= now]
        if not eligible:
            continue
        captured, snap = eligible[-1]
        if captured < deadline - timedelta(minutes=FREEZE_WINDOW_MINUTES):
            continue
        boats = snap.get("boats") or {}
        if set(boats) != {str(i) for i in range(1, 7)}:
            continue
        try:
            st = {str(i): float(boats[str(i)]["start_timing_value"]) for i in range(1, 7)}
            exh = {str(i): float(boats[str(i)]["exhibition_time"]) for i in range(1, 7)}
            details = json.loads(pred.get("evaluation_details") or "{}")
        except (KeyError, TypeError, ValueError):
            continue
        if any(str(boats[str(i)].get("start_timing_flag") or "").upper() != "NORMAL" for i in range(1, 7)):
            continue
        base = {str(i): 0.0 for i in range(1, 7)}
        for metric in details.values():
            if isinstance(metric, dict):
                for lane, value in (metric.get("points") or {}).items():
                    if str(lane) in base:
                        try:
                            base[str(lane)] += float(value or 0)
                        except (TypeError, ValueError):
                            pass
        baseline = combos(base)
        saved = [x.strip() for x in ((pred.get("main_candidates") or "") + ";" + (pred.get("backup_candidates") or "")).split(";") if x.strip()]
        if len(baseline) != 6 or len(saved) != 6 or set(baseline) != set(saved):
            continue
        sr, er = ranks(st), ranks(exh)
        candidate_scores = {lane: base[lane] + (WEIGHT if sr[lane] <= 2 and er[lane] <= 2 else 0.0) for lane in base}
        candidate = combos(candidate_scores)
        added.append({
            "date": k[0], "stadium": k[1], "race": k[2],
            "prediction_at": generated.isoformat(), "snapshot_at": captured.isoformat(),
            "frozen_at": now.isoformat(), "weight": str(WEIGHT),
            "baseline_tickets": ";".join(baseline), "candidate_tickets": ";".join(candidate)
        })
        known.add(k)
    if added:
        write_header = not LEDGER.exists() or LEDGER.stat().st_size == 0
        with LEDGER.open("a", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["date", "stadium", "race", "prediction_at", "snapshot_at", "frozen_at", "weight", "baseline_tickets", "candidate_tickets"])
            if write_header:
                w.writeheader()
            w.writerows(added)
    return read_ledger(), len(added)


def score(ledger, results):
    scored = []
    for frozen in ledger:
        result = results.get((frozen.get("date", ""), str(frozen.get("stadium", "")), str(frozen.get("race", ""))))
        if not result:
            continue
        winner = str(result.get("winning_combination") or "")
        if len(winner.split("-")) != 3:
            continue
        payout = int(float(result.get("payout_yen") or 0))
        base = [x for x in frozen.get("baseline_tickets", "").split(";") if x]
        cand = [x for x in frozen.get("candidate_tickets", "").split(";") if x]
        bh, ch = int(winner in base), int(winner in cand)
        scored.append({
            "date": frozen["date"], "stadium": frozen["stadium"], "race": frozen["race"],
            "prediction_at": frozen["prediction_at"], "snapshot_at": frozen["snapshot_at"],
            "frozen_at": frozen["frozen_at"], "winner": winner, "payout": payout,
            "baseline_hit": bh, "candidate_hit": ch,
            "baseline_return": payout if bh else 0, "candidate_return": payout if ch else 0,
            "changed": int(set(base) != set(cand)),
            "baseline_tickets": ";".join(base), "candidate_tickets": ";".join(cand)
        })
    return scored


def main():
    now = datetime.now(JST)
    predictions = {}
    for p in rows(DATA + "/predictions.csv"):
        k, generated, deadline = key(p), dt(p.get("generated_at")), dt(p.get("closed_at"))
        if generated and deadline and generated < deadline and (k not in predictions or generated > predictions[k][0]):
            predictions[k] = (generated, p)
    snapshots = defaultdict(list)
    path = DATA_PATH / "official_beforeinfo_snapshots.jsonl"
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for line in f:
                try:
                    snap = json.loads(line)
                    captured = dt(snap.get("captured_at"))
                    if captured:
                        snapshots[key(snap)].append((captured, snap))
                except (ValueError, TypeError, json.JSONDecodeError):
                    continue
    for values in snapshots.values():
        values.sort(key=lambda x: x[0])
    ledger, added = freeze_new(predictions, snapshots, now)
    results = {key(r): r for r in rows(DATA + "/race_results.csv")}
    scored = score(ledger, results)
    pending = len(ledger) - len(scored)
    report = {
        "research_only": True, "production_model_changed": False,
        "policy": "Append-only 1.0 point bonus only when official exhibition ST rank and exhibition-time rank are both top two.",
        "prospective_only": True, "freeze_date_rule": "Only races on the local current date are frozen within the final 10 minutes before deadline, using a snapshot captured in that same window and after prediction; prior dates are never backfilled.",
        "forecast_rows_frozen": len(ledger), "new_rows_frozen_this_run": added,
        "settled_rows": len(scored), "pending_rows": pending,
        "baseline": summary(scored, "baseline"), "candidate": summary(scored, "candidate"),
        "changed_ticket_races": sum(x["changed"] for x in scored),
        "hit_gains": sum(x["candidate_hit"] > x["baseline_hit"] for x in scored),
        "hit_losses": sum(x["candidate_hit"] < x["baseline_hit"] for x in scored),
        "last_frozen_at": max((x.get("frozen_at", "") for x in ledger), default=None),
        "last_scored_date": max((x.get("date", "") for x in scored), default=None)
    }
    fields = list(scored[0]) if scored else ["date", "stadium", "race", "prediction_at", "snapshot_at", "frozen_at", "winner", "payout", "baseline_hit", "candidate_hit"]
    with SCORE_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(scored)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
