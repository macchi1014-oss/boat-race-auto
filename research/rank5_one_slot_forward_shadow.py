#!/usr/bin/env python3
"""Frozen prospective rank-5 one-slot ticket shadow. Research only."""
import csv
import itertools
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path("data")
PREDICTIONS = DATA / "predictions.csv"
RESULTS = DATA / "race_results.csv"
SHADOW = DATA / "rank5_one_slot_forward_shadow.csv"
EVALUATION = DATA / "rank5_one_slot_forward_evaluation.csv"
SUMMARY = DATA / "rank5_one_slot_forward_summary.json"
JST = ZoneInfo("Asia/Tokyo")

SHADOW_FIELDS = [
    "date", "stadium_number", "race_number", "generated_at", "closed_at",
    "captured_at", "lane_scores_json", "lane_ranking",
    "baseline_main", "baseline_backup", "candidate_backup",
    "baseline_six", "candidate_six", "replaced_backup_ticket",
    "rank5_lane", "rule_version",
]
EVAL_FIELDS = SHADOW_FIELDS + [
    "winning_combination", "payout_yen", "baseline_hit", "candidate_hit",
]


def read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def parse_dt(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def build_portfolios(prediction):
    details = json.loads(prediction.get("evaluation_details") or "{}")
    scores = {str(lane): 0.0 for lane in range(1, 7)}
    for metric in details.values():
        points = metric.get("points", {}) if isinstance(metric, dict) else {}
        for lane, value in points.items():
            if str(lane) in scores and value not in (None, ""):
                scores[str(lane)] += float(value)
    ranking = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))
    top4, top5 = ranking[:4], ranking[:5]

    def ordered(lanes):
        combos = list(itertools.permutations(lanes, 3))
        return sorted(combos, key=lambda t: (
            -(3 * scores[t[0]] + 2 * scores[t[1]] + scores[t[2]]),
            tuple(int(x) for x in t),
        ))

    ranked4 = ordered(top4)
    main = ["-".join(t) for t in ranked4[:3]]
    axis = {t.split("-")[0] for t in main}
    backups = []
    for t in ranked4[3:]:
        ticket = "-".join(t)
        if t[0] not in axis and ticket not in main and ticket not in backups:
            backups.append(ticket)
        if len(backups) == 3:
            break
    if len(main) != 3 or len(backups) != 3 or len(set(main + backups)) != 6:
        raise ValueError("Could not reproduce the frozen baseline six-ticket portfolio")

    fixed_five = main + backups[:2]
    rank5_lane = ranking[4]
    candidate_ticket = None
    for t in ordered(top5):
        ticket = "-".join(t)
        if rank5_lane in t and ticket not in fixed_five:
            candidate_ticket = ticket
            break
    if candidate_ticket is None:
        raise ValueError("No unused rank-5 ticket available")
    candidate_backup = backups[:2] + [candidate_ticket]
    candidate_six = main + candidate_backup
    if len(set(candidate_six)) != 6:
        raise ValueError("Candidate portfolio contains duplicate tickets")
    return {
        "scores": scores, "ranking": ranking, "main": main,
        "baseline_backup": backups, "candidate_backup": candidate_backup,
        "candidate_ticket": candidate_ticket, "rank5_lane": rank5_lane,
    }


def metrics(rows, field):
    n = len(rows)
    hits = sum(int(r[field]) for r in rows)
    returned = sum(int(r["payout_yen"]) for r in rows if int(r[field]))
    stake = n * 600
    return {
        "races": n, "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 3) if n else 0,
        "stake_yen": stake, "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 3) if n else 0,
    }


def main():
    now = datetime.now(JST)
    predictions, results = read_csv(PREDICTIONS), read_csv(RESULTS)
    existing = read_csv(SHADOW)
    existing_map = {key(r): r for r in existing}
    if len(existing_map) != len(existing):
        raise SystemExit("Duplicate race keys in append-only rank5 shadow")
    captured_at = now.isoformat(timespec="seconds")
    added, rejected = 0, 0

    for p in predictions:
        race_key = key(p)
        if not all(race_key) or race_key in existing_map:
            continue
        generated, close = parse_dt(p.get("generated_at")), parse_dt(p.get("closed_at"))
        if generated is None or close is None or not generated < close or not now < close:
            continue
        try:
            portfolio = build_portfolios(p)
        except (ValueError, TypeError, json.JSONDecodeError):
            rejected += 1
            continue
        row = {
            "date": race_key[0], "stadium_number": race_key[1],
            "race_number": race_key[2], "generated_at": p["generated_at"],
            "closed_at": p["closed_at"], "captured_at": captured_at,
            "lane_scores_json": json.dumps(portfolio["scores"], ensure_ascii=False, sort_keys=True),
            "lane_ranking": ";".join(portfolio["ranking"]),
            "baseline_main": ";".join(portfolio["main"]),
            "baseline_backup": ";".join(portfolio["baseline_backup"]),
            "candidate_backup": ";".join(portfolio["candidate_backup"]),
            "baseline_six": ";".join(portfolio["main"] + portfolio["baseline_backup"]),
            "candidate_six": ";".join(portfolio["main"] + portfolio["candidate_backup"]),
            "replaced_backup_ticket": portfolio["baseline_backup"][2],
            "rank5_lane": portfolio["rank5_lane"],
            "rule_version": "rank5_one_slot_v1_frozen_2026-12-27",
        }
        existing.append(row)
        existing_map[race_key] = row
        added += 1

    existing.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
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
        baseline, candidate = split(row["baseline_six"]), split(row["candidate_six"])
        if len(baseline) != 6 or len(set(baseline)) != 6 or len(candidate) != 6 or len(set(candidate)) != 6:
            raise SystemExit("Invalid frozen six-ticket portfolio in shadow history")
        evaluated.append({
            **row, "winning_combination": winning, "payout_yen": int(float(payout)),
            "baseline_hit": int(winning in set(baseline)),
            "candidate_hit": int(winning in set(candidate)),
        })
    evaluated.sort(key=lambda r: (r["date"], int(r["stadium_number"]), int(r["race_number"])))
    write_csv(EVALUATION, EVAL_FIELDS, evaluated)

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "append_only": True,
        "rule_version": "rank5_one_slot_v1_frozen_2026-12-27",
        "rule": "Keep baseline main 3 and first 2 backups; replace backup #3 with highest-scoring unused ordered triple from top 5 containing rank-5 lane. Triple score=3*first+2*second+third; ties by ascending lane tuple.",
        "captured_races": len(existing), "new_rows_added": added,
        "rejected_new_predictions": rejected, "evaluated_races": len(evaluated),
        "baseline": metrics(evaluated, "baseline_hit"),
        "candidate": metrics(evaluated, "candidate_hit"),
        "paired": {
            "candidate_only_hits": sum(int(r["candidate_hit"] and not r["baseline_hit"]) for r in evaluated),
            "baseline_only_hits": sum(int(r["baseline_hit"] and not r["candidate_hit"]) for r in evaluated),
            "both_hits": sum(int(r["candidate_hit"] and r["baseline_hit"]) for r in evaluated),
            "neither_hits": sum(int(not r["candidate_hit"] and not r["baseline_hit"]) for r in evaluated),
        },
        "refunds_accounted": False,
        "note": "Gross ROI; official refunds are not included. Compare only identical settled race keys. No live prediction or ticket changes.",
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "new_rows_added": added, "captured_races": len(existing),
        "evaluated_races": len(evaluated), "rejected_new_predictions": rejected,
        "baseline": summary["baseline"], "candidate": summary["candidate"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
