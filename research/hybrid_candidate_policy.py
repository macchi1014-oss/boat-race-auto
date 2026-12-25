"""Research-only deterministic hybrid ticket construction and scoring.

Policy: retain the probability model's three main tickets; fill three backup
slots from the legacy full ranking, excluding the legacy main axis and any
ticket already present in the probability main set. Every race therefore has
six distinct tickets with one 100-yen stake each.
"""
from __future__ import annotations

POLICY_VERSION = "pl_main_legacy_backup_dedup_v1"


def _ticket(value):
    parts = str(value or "").split("-")
    if len(parts) != 3 or any(not part.isdigit() or not 1 <= int(part) <= 6 for part in parts):
        raise ValueError(f"Invalid trifecta ticket: {value!r}")
    if len(set(parts)) != 3:
        raise ValueError(f"Trifecta ticket repeats a lane: {value!r}")
    return "-".join(str(int(part)) for part in parts)


def build_hybrid_portfolio(pl_main_candidates, legacy_ranking, backup_count=3):
    """Build PL main + distinct next-ranked legacy backups; preserve source order."""
    if isinstance(pl_main_candidates, str):
        main = [_ticket(item) for item in pl_main_candidates.split(";") if item]
    else:
        main = [_ticket(item) for item in pl_main_candidates]
    if len(main) != 3 or len(set(main)) != 3:
        raise ValueError("Exactly three unique PL main tickets are required")
    if not isinstance(legacy_ranking, list) or not legacy_ranking:
        raise ValueError("A non-empty legacy full ranking is required")
    if not 1 <= int(backup_count) <= 3:
        raise ValueError("backup_count must be between 1 and 3")

    first = legacy_ranking[0]
    legacy_axis = str(first.get("first_lane") or _ticket(first.get("combination")).split("-")[0])
    if legacy_axis not in {"1", "2", "3", "4", "5", "6"}:
        raise ValueError("Invalid legacy main axis")

    main_set = set(main)
    seen_backup = set()
    backup = []
    skipped_main_overlap = 0
    skipped_legacy_axis = 0

    for item in legacy_ranking:
        combo = _ticket(item.get("combination"))
        axis = combo.split("-")[0]
        if axis == legacy_axis:
            skipped_legacy_axis += 1
            continue
        if combo in main_set:
            skipped_main_overlap += 1
            continue
        if combo in seen_backup:
            continue
        backup.append(combo)
        seen_backup.add(combo)
        if len(backup) == int(backup_count):
            break

    if len(backup) != int(backup_count):
        raise ValueError("Insufficient eligible legacy candidates to fill backup slots")

    return {
        "policy_version": POLICY_VERSION,
        "main_candidates": main,
        "backup_candidates": backup,
        "all_candidates": main + backup,
        "legacy_main_axis": legacy_axis,
        "skipped_main_overlap": skipped_main_overlap,
        "skipped_legacy_axis": skipped_legacy_axis,
    }


def score_six_ticket_portfolio(portfolio, winning_combination, payout_yen, stake_per_ticket=100):
    """Score six distinct tickets with one payout at most and explicit stake."""
    tickets = list(portfolio["all_candidates"])
    if len(tickets) != 6 or len(set(tickets)) != 6:
        raise ValueError("Portfolio must contain exactly six distinct tickets")
    winning = _ticket(winning_combination)
    payout = max(0, int(payout_yen or 0))
    stake_each = int(stake_per_ticket)
    if stake_each <= 0:
        raise ValueError("stake_per_ticket must be positive")
    hit = winning in set(tickets)
    stake = len(tickets) * stake_each
    returned = payout if hit else 0
    return {
        "hit": int(hit),
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(returned / stake * 100, 2),
    }
