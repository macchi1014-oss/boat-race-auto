#!/usr/bin/env python3
"""Research-only exact-input replay of live Plackett-Luce predictions.

Pairs the main-branch probability shadow row with the race snapshot captured
immediately after that prediction pass, and the exact official snapshot timestamp
recorded on that row. Rows without a defensible timestamp pair are excluded.
"""
import csv
import hashlib
import itertools
import json
import math
from datetime import datetime, timezone, timedelta
from pathlib import Path

from snapshot_storage import iter_snapshot_rows
from trifecta_live_model import LANES, build_live_vectors, load_model

OUT = Path("data/second_third_ordering_live_shadow.csv")
MODEL_PATH = Path("data/trifecta_probability_model.json")
SOURCE = Path("data/predictions_probability_shadow.csv")
JST = timezone(timedelta(hours=9))
MAX_RACE_SNAPSHOT_LAG_SECONDS = 300
FIELDS = [
    "date", "stadium_number", "race_number", "closed_at", "generated_at",
    "race_snapshot_captured_at", "race_snapshot_lag_seconds",
    "official_snapshot_captured_at", "official_snapshot_joined",
    "model_version", "model_sha256", "utilities_json", "probabilities_json",
    "axis_lane", "source_main_candidates", "source_backup_candidates",
    "replayed_main_candidates", "replayed_backup_candidates",
    "main_pick_parity", "backup_pick_parity", "axis_parity", "top1_probability_parity", "six_ticket_probability_parity", "course_known_count_parity", "probability_mass",
    "course_known_count", "captured_by"
]


def parse_time(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except (TypeError, ValueError):
        return None


def key_of(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")),
            str(row.get("race_number", "")))


def race_with_official_beforeinfo(race, snapshot):
    if not snapshot:
        return race
    model_race = dict(race)
    preview = dict(race.get("preview") or {})
    preview_racers = {
        str(lane): dict(boat or {})
        for lane, boat in (preview.get("racers") or {}).items()
    }
    for lane, official_boat in (snapshot.get("boats") or {}).items():
        target = preview_racers.setdefault(str(lane), {})
        for field in ("course_number", "exhibition_time"):
            value = (official_boat or {}).get(field)
            if value is not None:
                target[field] = value
    preview["racers"] = preview_racers
    model_race["preview"] = preview
    return model_race


def score_race(race, model):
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
    utilities = {
        a: sum(pair_logits[(a, b)] if (a, b) in pair_logits else -pair_logits[(b, a)]
               for b in LANES if b != a) / 5.0
        for a in LANES
    }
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
    return {
        "utilities": utilities, "probabilities": probs, "axis": axis,
        "main": main, "backup": backup,
        "mass": sum(probs.values()),
        "course_known_count": sum(1 for v in vectors.values() if v[-1] == 0.0)
    }


def main():
    model = load_model(str(MODEL_PATH))
    model_sha = hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()

    race_snapshots = {}
    for row in iter_snapshot_rows("race"):
        k = key_of(row)
        captured = parse_time(row.get("captured_at"))
        if k[0] and k[1] and k[2] and captured:
            race_snapshots.setdefault(k, []).append((captured, row))

    official_snapshots = {}
    for row in iter_snapshot_rows("official"):
        k = key_of(row)
        stamp = str(row.get("captured_at", ""))
        if k[0] and k[1] and k[2] and stamp:
            official_snapshots[(k, stamp)] = row

    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        source_rows = list(csv.DictReader(handle))

    output = []
    skipped = {"no_generated_at": 0, "no_race_snapshot_after_prediction": 0,
               "race_snapshot_too_late": 0, "official_snapshot_missing": 0,
               "model_fallback_or_other": 0, "unscorable": 0}
    parity_failures = []
    for source in source_rows:
        if source.get("model_version") != model.get("model_version"):
            skipped["model_fallback_or_other"] += 1
            continue
        k = key_of(source)
        generated = parse_time(source.get("generated_at"))
        closed = parse_time(source.get("closed_at"))
        if not generated or not closed:
            skipped["no_generated_at"] += 1
            continue

        candidates = [
            (captured, row) for captured, row in race_snapshots.get(k, [])
            if generated <= captured < closed
        ]
        if not candidates:
            skipped["no_race_snapshot_after_prediction"] += 1
            continue
        captured, race_snapshot = min(candidates, key=lambda x: x[0])
        lag = (captured - generated).total_seconds()
        if lag > MAX_RACE_SNAPSHOT_LAG_SECONDS:
            skipped["race_snapshot_too_late"] += 1
            continue

        official_stamp = str(source.get("official_snapshot_captured_at", "") or "")
        official = None
        if official_stamp:
            official = official_snapshots.get((k, official_stamp))
            official_time = parse_time(official_stamp)
            if official is None or official_time is None or official_time > generated:
                skipped["official_snapshot_missing"] += 1
                continue

        race = {"racers": race_snapshot.get("racers") or {},
                "preview": race_snapshot.get("preview") or {}}
        race = race_with_official_beforeinfo(race, official)
        result = score_race(race, model)
        if result is None:
            skipped["unscorable"] += 1
            continue

        source_main = str(source.get("main_candidates", ""))
        source_backup = str(source.get("backup_candidates", ""))
        replay_main = ";".join(result["main"])
        replay_backup = ";".join(result["backup"])
        main_ok = source_main == replay_main
        backup_ok = source_backup == replay_backup
        axis_ok = str(source.get("top1_lane", "")) == result["axis"]
        source_top1 = float(source.get("top1_probability") or 0.0)
        replay_top1 = sum(
            result["probabilities"][f"{result['axis']}-{b}-{c}"]
            for b, c in itertools.permutations(
                [lane for lane in LANES if lane != result["axis"]], 2
            )
        )
        top1_probability_ok = abs(source_top1 - replay_top1) <= 5e-8
        source_six = float(source.get("six_ticket_probability") or 0.0)
        replay_six = sum(result["probabilities"][x] for x in result["main"] + result["backup"])
        six_probability_ok = abs(source_six - replay_six) <= 5e-8
        source_course_count = int(float(source.get("course_known_count") or 0))
        course_count_ok = source_course_count == result["course_known_count"]
        if not (main_ok and backup_ok and axis_ok and top1_probability_ok and
                six_probability_ok and course_count_ok):
            parity_failures.append({
                "key": k, "generated_at": source.get("generated_at"),
                "race_snapshot_captured_at": race_snapshot.get("captured_at"),
                "official_snapshot_captured_at": official_stamp,
                "source_main": source_main, "replay_main": replay_main,
                "source_backup": source_backup, "replay_backup": replay_backup,
                "axis_parity": axis_ok, "top1_probability_parity": top1_probability_ok,
                "six_ticket_probability_parity": six_probability_ok,
                "course_known_count_parity": course_count_ok
            })

        output.append({
            "date": k[0], "stadium_number": k[1], "race_number": k[2],
            "closed_at": source.get("closed_at", ""),
            "generated_at": source.get("generated_at", ""),
            "race_snapshot_captured_at": race_snapshot.get("captured_at", ""),
            "race_snapshot_lag_seconds": round(lag, 3),
            "official_snapshot_captured_at": official_stamp,
            "official_snapshot_joined": bool(official_stamp and official),
            "model_version": model.get("model_version", "unknown"),
            "model_sha256": model_sha,
            "utilities_json": json.dumps(result["utilities"], separators=(",", ":")),
            "probabilities_json": json.dumps(result["probabilities"], separators=(",", ":")),
            "axis_lane": result["axis"],
            "source_main_candidates": source_main,
            "source_backup_candidates": source_backup,
            "replayed_main_candidates": replay_main,
            "replayed_backup_candidates": replay_backup,
            "main_pick_parity": main_ok,
            "backup_pick_parity": backup_ok,
            "axis_parity": axis_ok,
            "top1_probability_parity": top1_probability_ok,
            "six_ticket_probability_parity": six_probability_ok,
            "course_known_count_parity": course_count_ok,
            "probability_mass": round(result["mass"], 12),
            "course_known_count": result["course_known_count"],
            "captured_by": "prediction_timestamp_exact_input_replay"
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(sorted(output, key=lambda r: (
            r["date"], r["stadium_number"], r["race_number"])))

    summary = {
        "research_only": True, "live_predictions_unchanged": True,
        "source_probability_rows": len(source_rows),
        "exact_input_replay_rows": len(output),
        "main_pick_parity_count": sum(r["main_pick_parity"] for r in output),
        "backup_pick_parity_count": sum(r["backup_pick_parity"] for r in output),
        "full_pick_parity_count": sum(
            r["main_pick_parity"] and r["backup_pick_parity"] and r["axis_parity"] and
            r["top1_probability_parity"] and r["six_ticket_probability_parity"] and
            r["course_known_count_parity"] for r in output),
        "parity_failure_count": len(parity_failures),
        "max_probability_mass_error": max(
            (abs(sum(json.loads(r["probabilities_json"]).values()) - 1.0)
             for r in output), default=0.0),
        "model_version": model.get("model_version"),
        "model_sha256": model_sha,
        "skip_counts": skipped,
        "parity_failure_examples": parity_failures[:5]
    }
    Path("data/second_third_ordering_provenance_audit.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    if not output:
        raise SystemExit("No exact-input replay rows; refusing to publish an empty shadow.")
    if parity_failures:
        raise SystemExit("Live probability-pick parity failed; inspect provenance audit.")
    

if __name__ == "__main__":
    main()
