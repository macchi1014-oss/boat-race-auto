#!/usr/bin/env python3
"""Research-only capture of all 120 Plackett-Luce trifecta probabilities from pre-close race snapshots."""
import csv
import hashlib
import itertools
import json
import math
from datetime import datetime
from pathlib import Path

from snapshot_storage import iter_snapshot_rows
from trifecta_live_model import LANES, build_live_vectors, load_model

OUT = Path("data/second_third_ordering_live_shadow.csv")
MODEL_PATH = Path("data/trifecta_probability_model.json")
FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "snapshot_captured_at",
    "snapshot_age_seconds", "model_version", "model_sha256", "utilities_json",
    "probabilities_json", "axis_lane", "main_candidates", "backup_candidates",
    "probability_mass", "course_known_count", "captured_by"
]


def parse_time(value):
    if not value:
        return None
    try:
        result = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if result.tzinfo is None:
            from datetime import timezone, timedelta
            result = result.replace(tzinfo=timezone(timedelta(hours=9)))
        return result
    except (TypeError, ValueError):
        return None


def score_snapshot(snapshot, model):
    race = {"racers": snapshot.get("racers") or {},
            "preview": snapshot.get("preview") or {}}
    vectors = build_live_vectors(race)
    if vectors is None:
        return None
    mean, scale = model["scaler_mean"], model["scaler_scale"]
    coef, intercept = model["coefficient"], float(model["intercept"])
    pair_logits = {}
    for i, a in enumerate(LANES):
        for b in LANES[i + 1:]:
            diff = [x - y for x, y in zip(vectors[a], vectors[b])]
            pair_logits[(a, b)] = intercept + sum(
                float(w) * ((float(x) - float(mu)) / float(sd))
                for x, mu, sd, w in zip(diff, mean, scale, coef)
            )
    utilities = {}
    for a in LANES:
        utilities[a] = sum(
            pair_logits[(a, b)] if (a, b) in pair_logits else -pair_logits[(b, a)]
            for b in LANES if b != a
        ) / 5.0
    weights = {lane: math.exp(max(-30.0, min(30.0, utilities[lane]))) for lane in LANES}
    total = sum(weights.values())
    probs = {}
    for a, b, c in itertools.permutations(LANES, 3):
        p1 = weights[a] / total
        rem = total - weights[a]
        p2 = weights[b] / rem
        p3 = weights[c] / (rem - weights[b])
        probs[f"{a}-{b}-{c}"] = p1 * p2 * p3
    axis = max(LANES, key=lambda lane: (utilities[lane], -int(lane)))
    ranked = sorted(probs, key=lambda combo: (-probs[combo], combo))
    main = [x for x in ranked if x[0] == axis][:3]
    backup = [x for x in ranked if x[0] != axis][:3]
    if len(main) != 3 or len(backup) != 3:
        return None
    return {
        "utilities": utilities, "probabilities": probs, "axis": axis,
        "main": main, "backup": backup,
        "probability_mass": sum(probs.values()),
        "course_known_count": sum(
            1 for v in vectors.values()
            if v[-1] == 0.0
        )
    }


def main():
    model = load_model(str(MODEL_PATH))
    model_sha = hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
    latest = {}
    seen = 0
    rejected_after_close = 0
    for row in iter_snapshot_rows("race"):
        seen += 1
        key = (str(row.get("date", "")), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        captured = parse_time(row.get("captured_at"))
        closed = parse_time(row.get("closed_at"))
        if not all(key) or captured is None or closed is None:
            continue
        if captured >= closed:
            rejected_after_close += 1
            continue
        previous = latest.get(key)
        if previous is None or captured > previous[0]:
            latest[key] = (captured, row, closed)

    old = {}
    if OUT.exists():
        with OUT.open(encoding="utf-8-sig", newline="") as handle:
            old = {(r["date"], r["stadium_number"], r["race_number"]): r
                   for r in csv.DictReader(handle)}
    added = 0
    for key, (captured, snapshot, closed) in sorted(latest.items()):
        result = score_snapshot(snapshot, model)
        if result is None:
            continue
        old[key] = {
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "closed_at": snapshot.get("closed_at", ""),
            "snapshot_captured_at": snapshot.get("captured_at", ""),
            "snapshot_age_seconds": round((closed - captured).total_seconds(), 1),
            "model_version": model.get("model_version", "unknown"),
            "model_sha256": model_sha,
            "utilities_json": json.dumps(result["utilities"], separators=(",", ":")),
            "probabilities_json": json.dumps(result["probabilities"], separators=(",", ":")),
            "axis_lane": result["axis"],
            "main_candidates": ";".join(result["main"]),
            "backup_candidates": ";".join(result["backup"]),
            "probability_mass": round(result["probability_mass"], 12),
            "course_known_count": result["course_known_count"],
            "captured_by": "research_snapshot_replay"
        }
        added += 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(sorted(old.values(), key=lambda r: (
            r["date"], r["stadium_number"], r["race_number"])))
    print(json.dumps({
        "research_only": True, "live_predictions_unchanged": True,
        "snapshot_rows_seen": seen, "races_with_preclose_snapshot": len(latest),
        "rows_written_or_refreshed": added, "total_shadow_rows": len(old),
        "post_close_snapshots_rejected": rejected_after_close,
        "model_version": model.get("model_version"), "model_sha256": model_sha,
        "probability_count_per_race": 120,
        "max_probability_mass_error": max(
            (abs(sum(json.loads(r["probabilities_json"]).values()) - 1.0)
             for r in old.values()), default=0.0)
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
