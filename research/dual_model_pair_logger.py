#!/usr/bin/env python3
"""Research-only paired logger. Never imported by or called from the live prediction path.

Input JSON:
{
  "races": [
    {
      "date": "YYYY-MM-DD",
      "stadium_number": "1",
      "race_number": "1",
      "race": { ... frozen pre-race API race payload ... },
      "official_snapshot": { ... optional frozen official beforeinfo snapshot ... }
    }
  ]
}

The output is create-once JSONL. Existing output paths are rejected to preserve the
original pre-outcome freeze. Run manually against an explicitly prepared input file.
"""
import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import main as live_logic
from trifecta_live_model import load_model, predict_probability_race

JST = ZoneInfo("Asia/Tokyo")
SCHEMA = "dual_prediction_pair_v1"


def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def sha256(value):
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def split_tickets(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def validate_tickets(main_text, backup_text, label):
    main = split_tickets(main_text)
    backup = split_tickets(backup_text)
    if len(main) != 3 or len(backup) != 3:
        raise ValueError(f"{label}: expected exactly 3 main and 3 backup tickets")
    if len(set(main + backup)) != 6:
        raise ValueError(f"{label}: six tickets must be unique")
    return main, backup


def course_mask(pl_result):
    mask = str(pl_result.get("course_known_mask", ""))
    if len(mask) != 6 or set(mask) - {"0", "1"}:
        raise ValueError("PL result has invalid six-lane course_known_mask")
    count = int(pl_result.get("course_known_count", -1))
    if count != mask.count("1"):
        raise ValueError("course_known_count does not match course_known_mask")
    return mask, count


def has_settled_result(race):
    """Return True only when an actual outcome is populated.

    The official API may include a result object with null place_number
    placeholders before settlement. Do not reject those pre-race payloads.
    """
    result = race.get("result") or {}
    result_racers = result.get("racers") or {}
    if any(
        (racer or {}).get("place_number") not in (None, "")
        for racer in result_racers.values()
    ):
        return True
    # Also reject explicit outcome fields used by alternate/API-normalized payloads.
    return any(result.get(key) not in (None, "", [], {}) for key in (
        "winner", "winning_combination", "trifecta", "winning_ticket",
    ))


def build_pair_record(item, model, generated_at=None):
    required = ("date", "stadium_number", "race_number", "race")
    if any(key not in item for key in required):
        raise ValueError("Each item requires date, stadium_number, race_number, race")
    race = item["race"]
    # Cross-check wrapper identity against the payload whenever the source provides it.
    for key in ("date", "stadium_number", "race_number"):
        wrapper_value = str(item.get(key, "")).strip()
        if not wrapper_value:
            raise ValueError(f"Race wrapper has empty identity field: {key}")
        payload_value = race.get(key)
        if payload_value not in (None, "") and str(payload_value).strip() != wrapper_value:
            raise ValueError(f"Race wrapper/payload identity mismatch: {key}")
    if has_settled_result(race):
        raise ValueError("Refusing post-outcome race payload: race.result is populated")

    now = generated_at or datetime.now(JST)
    deadline = live_logic.parse_deadline(race.get("closed_at"))
    if deadline is None or deadline <= now:
        raise ValueError("Race deadline missing or already passed; cannot freeze pre-race")

    official_snapshot = item.get("official_snapshot")
    # Apply the identical frozen beforeinfo-enriched payload to BOTH models.
    model_race = live_logic.race_with_official_beforeinfo(race, official_snapshot)
    baseline = live_logic.predict_race(model_race)
    if baseline is None:
        raise ValueError("Rank baseline could not produce six tickets")
    baseline_main_text, baseline_backup_text = baseline[0], baseline[1]
    rank_schema_version = baseline[8] if len(baseline) > 8 else "unknown"
    baseline_main, baseline_backup = validate_tickets(
        baseline_main_text, baseline_backup_text, "rank"
    )

    challenger = predict_probability_race(model_race, model=model)
    if challenger is None:
        raise ValueError("PL challenger could not produce six tickets")
    pl_main, pl_backup = validate_tickets(
        challenger.get("main_candidates"), challenger.get("backup_candidates"), "PL"
    )
    mask, known_count = course_mask(challenger)

    race_key = {
        "date": str(item["date"]),
        "stadium_number": str(item["stadium_number"]),
        "race_number": str(item["race_number"]),
    }
    frozen_input = {
        "race": race,
        "official_snapshot": official_snapshot,
    }
    return {
        "schema_version": SCHEMA,
        **race_key,
        "generated_at": now.isoformat(),
        "closed_at": race.get("closed_at", ""),
        "input_sha256": sha256(frozen_input),
        "rank_model_version": rank_schema_version,
        "rank_main_candidates": ";".join(baseline_main),
        "rank_backup_candidates": ";".join(baseline_backup),
        "pl_model_version": challenger.get("model_version", "unknown"),
        "pl_main_candidates": ";".join(pl_main),
        "pl_backup_candidates": ";".join(pl_backup),
        "pl_top1_lane": challenger.get("top1_lane", ""),
        "pl_top1_probability": challenger.get("top1_probability", ""),
        "pl_six_ticket_probability": challenger.get("six_ticket_probability", ""),
        "pl_feature_schema_version": challenger.get("feature_schema_version", ""),
        "pl_feature_payload_sha256": challenger.get("feature_payload_sha256", ""),
        "pl_model_parameters_sha256": challenger.get("model_parameters_sha256", ""),
        # Preserve the full 120-combination distribution for research-only ticket construction audits.
        "pl_candidate_probabilities_json": challenger.get("pl_candidate_probabilities_json", ""),
        "pl_feature_vectors_json": challenger.get("feature_vectors_json", ""),
        "course_known_count": known_count,
        "course_known_mask": mask,
        "official_snapshot_sha256": sha256(official_snapshot) if official_snapshot else "",
        "rank_six_unique": True,
        "pl_six_unique": True,
        "same_frozen_input_for_both_models": True,
        "research_only": True,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Frozen pre-race JSON input")
    parser.add_argument("--output", required=True, help="New JSONL output path; must not exist")
    parser.add_argument("--model", default="data/trifecta_probability_model.json")
    args = parser.parse_args()

    input_path, output_path = Path(args.input), Path(args.output)
    if output_path.exists():
        raise SystemExit(f"Refusing to overwrite frozen output: {output_path}")
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    races = payload.get("races")
    if not isinstance(races, list) or not races:
        raise SystemExit("Input must contain a non-empty races array")

    keys = set()
    model = load_model(args.model)
    frozen_at = datetime.now(JST)
    records = []
    for item in races:
        key = (str(item.get("date")), str(item.get("stadium_number")),
               str(item.get("race_number")))
        if key in keys:
            raise SystemExit(f"Duplicate race key in input: {key}")
        keys.add(key)
        records.append(build_pair_record(item, model, generated_at=frozen_at))

    # Exclusive create: no replacement, append, or post-outcome rewrite.
    with output_path.open("x", encoding="utf-8") as handle:
        for record in records:
            handle.write(canonical_json(record) + "\n")
    print(json.dumps({
        "schema_version": SCHEMA,
        "records_written": len(records),
        "output": str(output_path),
        "frozen_at": frozen_at.isoformat(),
        "research_only": True,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
