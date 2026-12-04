"""Leakage-safe lookup helpers for official half-year racer development data.

Research-only: these features are not wired into live predictions.
"""
from datetime import date
from typing import Dict, Iterable, Optional


def term_effective_date(row: dict) -> date:
    """Return conservative in-force date for the labelled BOAT RACE term.

    前期 is treated as effective Jan 1; 後期 as effective Jul 1.
    This deliberately avoids using a newly published term before it begins.
    """
    year = int(row["to_term"][:4])
    half = row["to_term"][4:]
    if half == "前期":
        return date(year, 1, 1)
    if half == "後期":
        return date(year, 7, 1)
    raise ValueError(f"Unknown term label: {half!r}")


def _float_or_none(value):
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def latest_available_development(
    rows: Iterable[dict], racer_number: str, race_date: str
) -> Optional[dict]:
    """Select only the latest sufficiently sampled change effective by race_date."""
    cutoff = date.fromisoformat(race_date)
    candidates = []
    for row in rows:
        if str(row.get("racer_number", "")).strip() != str(racer_number).strip():
            continue
        if str(row.get("enough_samples", "")).lower() not in ("true", "1"):
            continue
        effective = term_effective_date(row)
        if effective <= cutoff:
            candidates.append((effective, row))
    if not candidates:
        return None
    return max(candidates, key=lambda item: item[0])[1]


def development_features(row: Optional[dict]) -> Dict[str, float]:
    """Convert term deltas into signed, sample-shrunk research features."""
    if row is None:
        return {}
    starts = min(int(row.get("from_starts") or 0), int(row.get("to_starts") or 0))
    # 40 starts gives full weight; smaller samples are proportionally shrunk.
    reliability = min(1.0, max(0.0, starts / 40.0))
    raw = {
        "term_win_rate_change": _float_or_none(row.get("national_win_rate")),
        "term_top2_rate_change": _float_or_none(row.get("top2_rate")),
        "term_top3_rate_change": _float_or_none(row.get("top3_rate")),
        # Faster average ST is an improvement, hence invert the delta.
        "term_st_improvement": (
            -_float_or_none(row.get("average_st"))
            if _float_or_none(row.get("average_st")) is not None else None
        ),
        "term_ability_change": _float_or_none(row.get("ability_index")),
        "term_grade_change": _float_or_none(row.get("grade_change")),
    }

    # Course-specific trend is often more actionable than a single overall
    # average. Keep all six lanes separate so race-flow logic can use the
    # relevant course without leaking information across lanes.
    for course in range(1, 7):
        for metric, suffix, invert in (
            ("top2", "top2_change", False),
            ("top3", "top3_change", False),
            ("avg_st", "st_improvement", True),
        ):
            value = _float_or_none(row.get(f"course{course}_{metric}_delta"))
            if value is not None:
                raw[f"course{course}_{suffix}"] = -value if invert else value

    return {
        key: round(value * reliability, 6)
        for key, value in raw.items()
        if value is not None
    }
