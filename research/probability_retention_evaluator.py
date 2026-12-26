"""Research-only evaluator for probability-retention gated backup replacement.

Selection uses pre-race probabilities and the legacy full-24 ranking only.
Settled outcomes are consulted only after each six-ticket policy is frozen.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

KEY_FIELDS = ("date", "stadium_number", "race_number")
DEFAULT_CAP_YEN = 5000
STAKE_PER_RACE_YEN = 600


def _key(row):
    # Be tolerant of UTF-8 BOMs in CSV headers when rows are supplied directly.
    normalized = {
        str(name).lstrip("\\ufeff"): value
        for name, value in row.items()
    }
    return tuple(str(normalized.get(field, "")).strip() for field in KEY_FIELDS)


def _split_tickets(value):
    return [item.strip() for item in str(value or "").split(";") if item.strip()]


def _parse_probabilities(value):
    try:
        parsed = json.loads(value or "")
    except (TypeError, ValueError):
        return None
    if not isinstance(parsed, dict) or len(parsed) != 120:
        return None
    try:
        probabilities = {str(k): float(v) for k, v in parsed.items()}
    except (TypeError, ValueError):
        return None
    if any(not (0.0 <= p <= 1.0) for p in probabilities.values()):
        return None
    if abs(sum(probabilities.values()) - 1.0) > 1e-8:
        return None
    if any(len(combo.split("-")) != 3 or len(set(combo.split("-"))) != 3
           or any(lane not in "123456" for lane in combo.split("-"))
           for combo in probabilities):
        return None
    return probabilities


def _legacy_candidates(value):
    try:
        parsed = json.loads(value or "")
    except (TypeError, ValueError):
        return []
    if not isinstance(parsed, list):
        return []
    ranked = []
    for item in parsed:
        if not isinstance(item, dict):
            continue
        combo = str(item.get("combination", "")).strip()
        try:
            rank = int(item.get("rank"))
        except (TypeError, ValueError):
            continue
        if len(combo.split("-")) == 3 and len(set(combo.split("-"))) == 3:
            ranked.append((rank, combo))
    return [combo for _, combo in sorted(ranked)]


def _valid_result(row):
    winning = str(row.get("winning_combination", "")).strip()
    try:
        payout = int(float(row.get("payout_yen", 0) or 0))
    except (TypeError, ValueError):
        return None
    if len(winning.split("-")) != 3 or payout < 0:
        return None
    return winning, payout


def evaluate_probability_retention(
    probability_rows,
    legacy_rows,
    result_rows,
    thresholds=(0.25, 0.50, 0.75, 1.00),
    payout_cap_yen=DEFAULT_CAP_YEN,
):
    """Evaluate a frozen PL-six baseline and one-slot legacy backup replacements."""
    legacy_by_key = {}
    for row in legacy_rows:
        key = _key(row)
        if all(key):
            legacy_by_key[key] = row
    results_by_key = {}
    for row in result_rows:
        key = _key(row)
        result = _valid_result(row)
        if all(key) and result is not None:
            results_by_key[key] = result

    prepared = []
    rejected = defaultdict(int)
    seen = set()
    for row in probability_rows:
        key = _key(row)
        if not all(key):
            rejected["missing_race_key"] += 1
            continue
        if key in seen:
            rejected["duplicate_probability_race"] += 1
            continue
        seen.add(key)
        result = results_by_key.get(key)
        if result is None:
            rejected["not_settled_yet"] += 1
            continue
        legacy = legacy_by_key.get(key)
        if legacy is None:
            rejected["missing_legacy_ranking"] += 1
            continue
        probabilities = _parse_probabilities(row.get("pl_candidate_probabilities_json"))
        if probabilities is None:
            rejected["invalid_probability_payload"] += 1
            continue
        main = _split_tickets(row.get("main_candidates"))
        backup = _split_tickets(row.get("backup_candidates"))
        if len(main) != 3 or len(backup) != 3 or len(set(main + backup)) != 6:
            rejected["invalid_six_ticket_baseline"] += 1
            continue
        if any(ticket not in probabilities for ticket in main + backup):
            rejected["baseline_ticket_missing_probability"] += 1
            continue
        ranked_legacy = _legacy_candidates(legacy.get("candidate_ranking_json"))
        if not ranked_legacy:
            rejected["invalid_legacy_ranking"] += 1
            continue
        winning, payout = result
        prepared.append({
            "key": key,
            "date": key[0],
            "venue": key[1],
            "baseline": main + backup,
            "backup": backup,
            "probabilities": probabilities,
            "legacy": ranked_legacy,
            "winning": winning,
            "payout": payout,
        })

    def summarize(rows, tickets_by_key, cap):
        stake = len(rows) * STAKE_PER_RACE_YEN
        hits = 0
        gross = 0
        capped_gross = 0
        for row in rows:
            tickets = tickets_by_key[row["key"]]
            if row["winning"] in tickets:
                hits += 1
                gross += row["payout"]
                capped_gross += min(row["payout"], cap)
        return {
            "races": len(rows),
            "hits": hits,
            "hit_rate_pct": round(100 * hits / len(rows), 4) if rows else None,
            "stake_yen": stake,
            "return_yen": gross,
            "profit_yen": gross - stake,
            "roi_pct": round(100 * gross / stake, 4) if stake else None,
            "capped_return_yen": capped_gross,
            "capped_roi_pct": round(100 * capped_gross / stake, 4) if stake else None,
        }

    def grouped_summary(rows, tickets_by_key, group_field):
        groups = defaultdict(list)
        for row in rows:
            groups[row[group_field]].append(row)
        return {
            group: summarize(group_rows, tickets_by_key, payout_cap_yen)
            for group, group_rows in sorted(groups.items())
        }

    baseline_tickets = {row["key"]: row["baseline"] for row in prepared}
    output = {
        "method": "PL main3 + PL backup2 + probability-gated legacy candidate replacing lowest-probability PL backup",
        "candidate_gate": "candidate introduces a new ordered first-two pair relative to current six",
        "payout_cap_yen": payout_cap_yen,
        "eligible_races": len(prepared),
        "rejected_rows": dict(rejected),
        "date_range": [min((r["date"] for r in prepared), default=None),
                       max((r["date"] for r in prepared), default=None)],
        "baseline": summarize(prepared, baseline_tickets, payout_cap_yen),
        "thresholds": {},
    }

    for threshold in thresholds:
        if not 0 <= float(threshold) <= 2:
            raise ValueError("threshold must be between 0 and 2")
        policy_tickets = {}
        swaps = 0
        for row in prepared:
            tickets = list(row["baseline"])
            replaceable = min(row["backup"], key=lambda combo: (row["probabilities"][combo], combo))
            replaced_probability = row["probabilities"][replaceable]
            existing_pairs = {tuple(ticket.split("-")[:2]) for ticket in tickets}
            chosen = None
            for candidate in row["legacy"]:
                if candidate in tickets:
                    continue
                pair = tuple(candidate.split("-")[:2])
                if pair in existing_pairs:
                    continue
                candidate_probability = row["probabilities"].get(candidate)
                if candidate_probability is None:
                    continue
                if candidate_probability + 1e-15 >= float(threshold) * replaced_probability:
                    chosen = candidate
                    break
            if chosen is not None:
                tickets[tickets.index(replaceable)] = chosen
                swaps += 1
            policy_tickets[row["key"]] = tickets
        summary = summarize(prepared, policy_tickets, payout_cap_yen)
        summary["swaps"] = swaps
        summary["paired"] = {
            "both_hit": 0, "baseline_only": 0, "policy_only": 0, "neither": 0
        }
        for row in prepared:
            base_hit = row["winning"] in row["baseline"]
            policy_hit = row["winning"] in policy_tickets[row["key"]]
            if base_hit and policy_hit:
                summary["paired"]["both_hit"] += 1
            elif base_hit:
                summary["paired"]["baseline_only"] += 1
            elif policy_hit:
                summary["paired"]["policy_only"] += 1
            else:
                summary["paired"]["neither"] += 1
        summary["by_day"] = grouped_summary(prepared, policy_tickets, "date")
        summary["by_venue"] = grouped_summary(prepared, policy_tickets, "venue")
        output["thresholds"][str(float(threshold))] = summary

    output["baseline_by_day"] = grouped_summary(prepared, baseline_tickets, "date")
    output["baseline_by_venue"] = grouped_summary(prepared, baseline_tickets, "venue")
    return output


def evaluate_files(
    probability_path="data/predictions_probability_shadow.csv",
    legacy_path="data/predictions.csv",
    results_path="data/race_results.csv",
):
    def read(path):
        with Path(path).open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream))
    return evaluate_probability_retention(read(probability_path), read(legacy_path), read(results_path))


if __name__ == "__main__":
    report = evaluate_files()
    print(json.dumps(report, ensure_ascii=False, indent=2))
