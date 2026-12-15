#!/usr/bin/env python3
"""Frozen forward shadow: add prediction-time-safe official exhibition ST as one metric.

Research only. Production main.py and live tickets are never modified.
The policy is fixed: add competition-rank points (6..1, tied ranks averaged)
for official exhibition ST, weight 1, to the saved evaluation_details scores.
Only the latest prediction per race and latest complete NORMAL snapshot captured
at or before that prediction timestamp are eligible. Outcomes are evaluation labels.
"""
import csv
import json
import os
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from itertools import permutations

DATA = "data"
PRED = os.path.join(DATA, "predictions.csv")
RESULT = os.path.join(DATA, "race_results.csv")
SNAP = os.path.join(DATA, "official_beforeinfo_snapshots.jsonl")
OUT = os.path.join(DATA, "official_exhibition_st_forward_audit.csv")
REPORT = os.path.join(DATA, "official_exhibition_st_forward_audit.json")
START_DATE = "2026-12-07"
STAKE = 600
WEIGHTS = (0.5, 1.0, 1.5, 2.0)
JST = timezone(timedelta(hours=9))


def parse_time(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt
    except (TypeError, ValueError):
        return None


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")), str(row.get("race_number", "")))


def tickets_from_ranked(ranked):
    if len(ranked) < 6:
        return []
    main = ranked[:3]
    axis = main[0][1]
    main_set = {f"{a}-{b}-{c}" for _, a, b, c in main}
    backup = []
    for item in ranked:
        _, first, second, third = item
        combo = f"{first}-{second}-{third}"
        if first == axis or combo in main_set:
            continue
        backup.append(item)
        if len(backup) == 3:
            break
    if len(main) != 3 or len(backup) != 3:
        return []
    return [f"{a}-{b}-{c}" for _, a, b, c in main + backup]


def rank_points(values, lower_is_better=True):
    ordered = sorted(values.items(), key=lambda x: (x[1] if lower_is_better else -x[1], int(x[0])))
    out = {}
    i = 0
    n = len(ordered)
    while i < n:
        j = i + 1
        while j < n and ordered[j][1] == ordered[i][1]:
            j += 1
        points = ((n - i) + (n - j + 1)) / 2
        for lane, _ in ordered[i:j]:
            out[lane] = points
        i = j
    return out


def ranked_combos(scores):
    pool = sorted(scores, key=lambda lane: (-scores[lane], int(lane)))[:4]
    combos = [(scores[a] * 3 + scores[b] * 2 + scores[c], a, b, c)
              for a, b, c in permutations(pool, 3)]
    return sorted(combos, key=lambda x: (-x[0], int(x[1]), int(x[2]), int(x[3])))


def valid_winner(value):
    parts = str(value or "").split("-")
    return len(parts) == 3 and len(set(parts)) == 3 and all(x in "123456" for x in parts)


def main():
    results = {key(r): r for r in read_csv(RESULT) if r.get("winning_combination")}
    predictions = {}
    for row in read_csv(PRED):
        k = key(row)
        generated = parse_time(row.get("generated_at"))
        closed = parse_time(row.get("closed_at"))
        if row.get("date", "") < START_DATE or not generated or not closed or generated >= closed:
            continue
        if k not in predictions or generated > predictions[k][0]:
            predictions[k] = (generated, row)

    snapshots = defaultdict(list)
    if os.path.exists(SNAP):
        with open(SNAP, encoding="utf-8") as f:
            for line in f:
                try:
                    item = json.loads(line)
                    captured = parse_time(item.get("captured_at"))
                    if captured:
                        snapshots[key(item)].append((captured, item))
                except (json.JSONDecodeError, TypeError):
                    continue
    for values in snapshots.values():
        values.sort(key=lambda x: x[0])

    audit = []
    skip = defaultdict(int)
    flag_patterns = defaultdict(int)
    complete_six_boat_snapshots = 0
    for k, (generated, pred) in sorted(predictions.items()):
        result = results.get(k)
        if not result:
            skip["waiting_for_result"] += 1
            continue
        try:
            details = json.loads(pred.get("evaluation_details") or "{}")
        except (TypeError, json.JSONDecodeError):
            skip["bad_evaluation_details"] += 1
            continue
        if not isinstance(details, dict) or not details:
            skip["bad_evaluation_details"] += 1
            continue

        snap = next((item for captured, item in reversed(snapshots.get(k, []))
                     if captured <= generated), None)
        if not snap:
            skip["no_asof_snapshot"] += 1
            continue
        boats = snap.get("boats") or {}
        if set(boats) != {str(i) for i in range(1, 7)}:
            skip["incomplete_six_boat_snapshot"] += 1
            continue
        complete_six_boat_snapshots += 1
        flags = [str(boats[str(i)].get("start_timing_flag") or "MISSING").upper()
                 for i in range(1, 7)]
        flag_patterns["/".join(flags)] += 1
        if any(flag != "NORMAL" for flag in flags):
            skip["non_normal_exhibition_st"] += 1
            continue
        try:
            st = {str(i): float(boats[str(i)]["start_timing_value"]) for i in range(1, 7)}
        except (KeyError, TypeError, ValueError):
            skip["missing_numeric_exhibition_st"] += 1
            continue

        base_scores = {str(i): 0.0 for i in range(1, 7)}
        for metric in details.values():
            if not isinstance(metric, dict):
                continue
            for lane, value in (metric.get("points") or {}).items():
                if str(lane) in base_scores:
                    try:
                        base_scores[str(lane)] += float(value or 0)
                    except (TypeError, ValueError):
                        pass
        base_ranked = ranked_combos(base_scores)
        base_tickets = tickets_from_ranked(base_ranked)
        saved = [x.strip() for x in ((pred.get("main_candidates") or "") + ";" +
                                      (pred.get("backup_candidates") or "")).split(";") if x.strip()]
        if len(base_tickets) != 6 or set(base_tickets) != set(saved):
            skip["baseline_reconstruction_mismatch"] += 1
            continue

        st_points = rank_points(st, lower_is_better=True)
        tickets_by_weight = {}
        for weight in WEIGHTS:
            scores = {lane: base_scores[lane] + weight * st_points[lane] for lane in base_scores}
            tickets = tickets_from_ranked(ranked_combos(scores))
            if len(tickets) != 6 or len(set(tickets)) != 6:
                tickets = []
            tickets_by_weight[weight] = tickets
        candidate_tickets = tickets_by_weight[1.0]
        if not candidate_tickets:
            skip["invalid_candidate"] += 1
            continue

        winner = result.get("winning_combination", "")
        if not valid_winner(winner):
            skip["invalid_result"] += 1
            continue
        payout = int(float(result.get("payout_yen") or 0))
        base_hit = int(winner in base_tickets)
        cand_hit = int(winner in candidate_tickets)
        captured = next(c for c, item in reversed(snapshots[k]) if c <= generated)
        item = {
            "date": k[0], "stadium_number": k[1], "race_number": k[2],
            "generated_at": generated.isoformat(), "snapshot_at": captured.isoformat(),
            "winning_combination": winner, "payout_yen": payout,
            "baseline_tickets": ";".join(base_tickets),
            "candidate_tickets": ";".join(candidate_tickets),
            "baseline_hit": base_hit, "candidate_hit": cand_hit,
            "baseline_return_yen": payout if base_hit else 0,
            "candidate_return_yen": payout if cand_hit else 0,
        }
        for weight, tickets in tickets_by_weight.items():
            tag = str(weight).replace(".", "_")
            hit = int(winner in tickets)
            item[f"weight_{tag}_tickets"] = ";".join(tickets)
            item[f"weight_{tag}_hit"] = hit
            item[f"weight_{tag}_return_yen"] = payout if hit else 0
        audit.append(item)

    fields = ["date","stadium_number","race_number","generated_at","snapshot_at","winning_combination",
              "payout_yen","baseline_tickets","candidate_tickets","baseline_hit","candidate_hit",
              "baseline_return_yen","candidate_return_yen"]
    for weight in WEIGHTS:
        tag = str(weight).replace(".", "_")
        fields.extend([f"weight_{tag}_tickets", f"weight_{tag}_hit", f"weight_{tag}_return_yen"])
    os.makedirs(DATA, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(audit)

    def summary(rows, prefix):
        n = len(rows)
        hits = sum(int(x[prefix + "_hit"]) for x in rows)
        returned = sum(int(x[prefix + "_return_yen"]) for x in rows)
        stake = n * STAKE
        return {"races": n, "hits": hits, "hit_rate_pct": round(hits/n*100, 2) if n else None,
                "return_yen": returned, "stake_yen": stake,
                "roi_pct": round(returned/stake*100, 2) if stake else None,
                "profit_yen": returned-stake}

    report = {
        "research_only": True,
        "production_model_changed": False,
        "policy": "Add official exhibition ST competition-rank points (6..1, ties averaged) to saved prediction-time metric scores; compare fixed weights on identical eligible races.",
        "weights_tested": list(WEIGHTS),
        "start_date": START_DATE,
        "prediction_races_with_results": sum(1 for k in predictions if k in results),
        "audited_races": len(audit),
        "audit_coverage_pct": round(100 * len(audit) / sum(1 for k in predictions if k in results), 2)
            if any(k in results for k in predictions) else None,
        "complete_six_boat_snapshots": complete_six_boat_snapshots,
        "exhibition_flag_patterns": dict(sorted(flag_patterns.items(), key=lambda x: (-x[1], x[0]))),
        "asof_rule": "latest complete six-boat NORMAL official snapshot captured at or before generated_at",
        "same_race_paired_comparison": True,
        "baseline": summary(audit, "baseline"),
        "candidate": summary(audit, "candidate"),
        "weight_sweep": {
            str(weight): {
                "races": len(audit),
                "hits": sum(int(x[f"weight_{str(weight).replace('.', '_')}_hit"]) for x in audit),
                "hit_rate_pct": round(100 * sum(int(x[f"weight_{str(weight).replace('.', '_')}_hit"]) for x in audit) / len(audit), 2) if audit else None,
                "return_yen": sum(int(x[f"weight_{str(weight).replace('.', '_')}_return_yen"]) for x in audit),
                "stake_yen": len(audit) * STAKE,
                "roi_pct": round(100 * sum(int(x[f"weight_{str(weight).replace('.', '_')}_return_yen"]) for x in audit) / (len(audit) * STAKE), 2) if audit else None,
                "profit_yen": sum(int(x[f"weight_{str(weight).replace('.', '_')}_return_yen"]) for x in audit) - len(audit) * STAKE,
                "changed_ticket_races": sum(1 for x in audit if x[f"weight_{str(weight).replace('.', '_')}_tickets"] != x["baseline_tickets"]),
            } for weight in WEIGHTS
        },
        "skip_counts": dict(skip),
        "daily": {},
    }
    by_date = defaultdict(list)
    for row in audit:
        by_date[row["date"]].append(row)
    for date, rows in sorted(by_date.items()):
        report["daily"][date] = {
            "baseline": summary(rows, "baseline"),
            "candidate": summary(rows, "candidate"),
            "weight_sweep": {
                str(weight): {
                    "races": len(rows),
                    "hits": sum(int(x[f"weight_{str(weight).replace('.', '_')}_hit"]) for x in rows),
                    "return_yen": sum(int(x[f"weight_{str(weight).replace('.', '_')}_return_yen"]) for x in rows),
                    "stake_yen": len(rows) * STAKE,
                    "roi_pct": round(100 * sum(int(x[f"weight_{str(weight).replace('.', '_')}_return_yen"]) for x in rows) / (len(rows) * STAKE), 2) if rows else None,
                } for weight in WEIGHTS
            }
        }
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
