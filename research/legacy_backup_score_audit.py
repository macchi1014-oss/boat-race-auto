"""Prediction-time audit fields for the three legacy backup tickets (research only)."""
from __future__ import annotations

import json
import math

SCHEMA_VERSION = "legacy_backup_score_audit_v1"


def build_legacy_backup_score_audit(backup_candidates: str, candidate_ranking_json: str) -> str:
    backups = [item.strip() for item in str(backup_candidates or "").split(";") if item.strip()]
    try:
        ranking = json.loads(candidate_ranking_json)
    except (TypeError, ValueError):
        ranking = None
    if len(backups) != 3 or len(set(backups)) != 3 or not isinstance(ranking, list):
        return ""
    by_combo = {}
    for item in ranking:
        if not isinstance(item, dict):
            return ""
        combo = item.get("combination")
        rank = item.get("rank")
        score = item.get("score")
        if not isinstance(combo, str) or combo in by_combo:
            return ""
        try:
            rank = int(rank)
            score = float(score)
        except (TypeError, ValueError):
            return ""
        if not math.isfinite(score) or rank < 1 or rank > 24:
            return ""
        by_combo[combo] = {"rank": rank, "score": score}
    if len(by_combo) != 24 or any(combo not in by_combo for combo in backups):
        return ""
    tickets = [
        {"combination": combo, **by_combo[combo]}
        for combo in backups
    ]
    return json.dumps(
        {"schema_version": SCHEMA_VERSION, "source": "legacy_rank_points_full24_v1",
         "tickets": tickets},
        ensure_ascii=False, separators=(",", ":")
    )


def validate_legacy_backup_score_audit(prediction: dict) -> bool:
    try:
        audit = json.loads(prediction.get("legacy_backup_score_audit_json") or "")
        ranking = json.loads(prediction.get("candidate_ranking_json") or "")
    except (TypeError, ValueError):
        return False
    backups = [item.strip() for item in str(
        prediction.get("baseline_backup_candidates") or ""
    ).split(";") if item.strip()]
    if (not isinstance(audit, dict)
            or audit.get("schema_version") != SCHEMA_VERSION
            or audit.get("source") != "legacy_rank_points_full24_v1"
            or not isinstance(audit.get("tickets"), list)
            or len(backups) != 3 or len(set(backups)) != 3
            or len(audit["tickets"]) != 3 or not isinstance(ranking, list)
            or len(ranking) != 24):
        return False
    by_combo = {item.get("combination"): item for item in ranking
                if isinstance(item, dict)}
    if len(by_combo) != 24:
        return False
    seen = []
    for ticket in audit["tickets"]:
        if not isinstance(ticket, dict):
            return False
        combo = ticket.get("combination")
        if combo not in by_combo:
            return False
        source = by_combo[combo]
        try:
            rank = int(ticket.get("rank"))
            score = float(ticket.get("score"))
            source_rank = int(source.get("rank"))
            source_score = float(source.get("score"))
        except (TypeError, ValueError):
            return False
        if (rank != source_rank or not math.isfinite(score)
                or not math.isclose(score, source_score, rel_tol=0, abs_tol=1e-9)):
            return False
        seen.append(combo)
    return seen == backups
