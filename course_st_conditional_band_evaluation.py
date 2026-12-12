#!/usr/bin/env python3
"""Research-only evaluation of a fixed 0.04-0.06 course-ST variability gate.

Replays the frozen course-ST shadow candidates. The feature is the mean of
per-racer, same-course population standard deviations (pstdev), requiring at
least two prior starts for a racer and at least three eligible racers.
All history is restricted to earlier calendar dates than the target race.
No production prediction or settlement logic is changed.
"""
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

import adaptive_profile_shadow as model

DATA = Path("data")
HISTORY = DATA / "racer_history.csv"
EVALUATION = DATA / "course_st_live_shadow_evaluation.csv"
OUT_CSV = DATA / "course_st_conditional_band_evaluation.csv"
OUT_JSON = DATA / "course_st_conditional_band_evaluation.json"
LOWER_SD = 0.04
UPPER_SD = 0.06
MIN_OWN_ST = 2
MIN_ELIGIBLE_BOATS = 3

VARIANTS = {
    "baseline": "baseline_hit",
    "course_st": "course_st_hit",
    "profile_course_st": "profile_course_st_hit",
    "course_st_shrunk": "course_st_shrunk_hit",
    "profile_shrunk_course_st": "profile_shrunk_course_st_hit",
}
GATED_VARIANTS = {
    "course_st": "course_st_conditional_hit",
    "profile_course_st": "profile_course_st_conditional_hit",
    "course_st_shrunk": "course_st_shrunk_conditional_hit",
    "profile_shrunk_course_st": "profile_shrunk_course_st_conditional_hit",
}


def read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def race_feature(race, target_date, history_by_racer):
    sds = []
    counts = {}
    for lane in range(1, 7):
        boat = (race.get("racers") or {}).get(str(lane)) or {}
        preview = ((race.get("preview") or {}).get("racers") or {}).get(str(lane)) or {}
        racer = str(boat.get("number", boat.get("racer_number", ""))).strip()
        course = str(preview.get("course_number", "")).strip()
        if course not in {"1", "2", "3", "4", "5", "6"}:
            course = str(lane)
        if not racer:
            counts[str(lane)] = 0
            continue
        prior_st = [
            model.num(row.get("result_start_timing"))
            for row in history_by_racer.get(racer, [])
            if str(row.get("date", "")) < target_date
            and str(row.get("course_number", "")).strip() == course
        ]
        prior_st = [value for value in prior_st if value is not None and 0 < value <= 1]
        counts[str(lane)] = len(prior_st)
        if len(prior_st) >= MIN_OWN_ST:
            sds.append(statistics.pstdev(prior_st))
    if len(sds) < MIN_ELIGIBLE_BOATS:
        return None, len(sds), counts
    return sum(sds) / len(sds), len(sds), counts


def summarize(rows, hit_field):
    n = len(rows)
    hits = sum(int(row[hit_field]) for row in rows)
    returned = sum(int(row["payout_yen"]) for row in rows if int(row[hit_field]))
    returned_without_10k = sum(
        int(row["payout_yen"]) for row in rows
        if int(row[hit_field]) and int(row["payout_yen"]) < 10000
    )
    stake = n * 600
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(100 * hits / n, 2) if n else 0,
        "stake_yen": stake,
        "return_yen": returned,
        "profit_yen": returned - stake,
        "roi_percent": round(100 * returned / stake, 2) if n else 0,
        "roi_excluding_10000_yen_payouts_percent": (
            round(100 * returned_without_10k / stake, 2) if n else 0
        ),
    }


def main():
    history = model.read_csv(HISTORY)
    evaluations = read_csv(EVALUATION)
    if not history or not evaluations:
        raise SystemExit("Required racer history or course-ST evaluation CSV is missing/empty.")

    history_by_racer = defaultdict(list)
    for row in history:
        racer = str(row.get("racer_number", "")).strip()
        if racer and row.get("date"):
            history_by_racer[racer].append(row)

    race_map = {}
    for path in sorted(DATA.glob("????????.json")):
        for date, venue, race_no, race in model.parse_races(path):
            race_map[model.key(date, venue, race_no)] = race

    output = []
    for source in evaluations:
        # Restrict the comparison to races where all five frozen candidates
        # were evaluated, so every reported variant uses the identical sample.
        if any(source.get(hit_field) in (None, "") for hit_field in VARIANTS.values()):
            continue
        race_key = model.key(
            source.get("date"), source.get("stadium_number"), source.get("race_number")
        )
        race = race_map.get(race_key)
        payout = model.num(source.get("payout_yen"))
        if not race or payout is None or not source.get("winning_combination"):
            continue

        avg_sd, eligible_boats, counts = race_feature(
            race, race_key[0], history_by_racer
        )
        in_band = avg_sd is not None and LOWER_SD <= avg_sd < UPPER_SD
        item = {
            "date": race_key[0],
            "stadium_number": race_key[1],
            "race_number": race_key[2],
            "closed_at": source.get("closed_at", ""),
            "generated_at": source.get("generated_at", ""),
            "winning_combination": source.get("winning_combination", ""),
            "payout_yen": int(payout),
            "average_course_st_pstdev": round(avg_sd, 6) if avg_sd is not None else "",
            "eligible_boats": eligible_boats,
            "course_st_counts": ";".join(
                f"{lane}:{counts.get(lane, 0)}" for lane in map(str, range(1, 7))
            ),
            "band_applied": int(in_band),
            "baseline_main": source.get("baseline_main", ""),
            "baseline_backup": source.get("baseline_backup", ""),
            "course_st_shrunk_main": source.get("course_st_shrunk_main", ""),
            "course_st_shrunk_backup": source.get("course_st_shrunk_backup", ""),
            "profile_shrunk_course_st_main": source.get("profile_shrunk_course_st_main", ""),
            "profile_shrunk_course_st_backup": source.get("profile_shrunk_course_st_backup", ""),
        }
        for variant, hit_field in VARIANTS.items():
            item[hit_field] = int(source[hit_field])
        baseline_hit = item[VARIANTS["baseline"]]
        for variant, gate_field in GATED_VARIANTS.items():
            item[gate_field] = (
                item[VARIANTS[variant]] if in_band else baseline_hit
            )
        output.append(item)

    output.sort(key=lambda row: (
        row["date"], int(row["stadium_number"]), int(row["race_number"])
    ))
    if not output:
        raise SystemExit("No complete paired course-ST shadow evaluations were available.")

    eligible = [row for row in output if row["average_course_st_pstdev"] != ""]
    band_rows = [row for row in eligible if int(row["band_applied"])]
    outside_rows = [row for row in output if not int(row["band_applied"])]
    bins = {
        "below_0.02": [row for row in eligible if float(row["average_course_st_pstdev"]) < 0.02],
        "0.02_to_below_0.04": [
            row for row in eligible
            if 0.02 <= float(row["average_course_st_pstdev"]) < 0.04
        ],
        "0.04_to_below_0.06": band_rows,
        "0.06_or_above": [
            row for row in eligible if float(row["average_course_st_pstdev"]) >= 0.06
        ],
    }

    summary = {
        "research_only": True,
        "production_predictions_changed": False,
        "source": "Frozen data/course_st_live_shadow_evaluation.csv",
        "same_complete_paired_race_sample_for_all_variants": True,
        "band_definition": (
            "0.04 <= mean(per-racer same-course population ST standard deviation) < 0.06"
        ),
        "standard_deviation": "statistics.pstdev",
        "minimum_prior_same_course_starts_per_racer": MIN_OWN_ST,
        "minimum_eligible_racers_per_race": MIN_ELIGIBLE_BOATS,
        "history_cutoff": "Strictly earlier calendar dates only; same-day history excluded",
        "complete_paired_races": len(output),
        "feature_eligible_races": len(eligible),
        "band_races": len(band_rows),
        "outside_band_or_insufficient_history_races": len(outside_rows),
        "band_distribution": {name: len(rows) for name, rows in bins.items()},
        "all_sample": {
            variant: summarize(output, hit_field)
            for variant, hit_field in VARIANTS.items()
        },
        "band_only": {
            variant: summarize(band_rows, hit_field)
            for variant, hit_field in VARIANTS.items()
        },
        "conditional_gate_all_sample": {
            variant: summarize(output, gate_field)
            for variant, gate_field in GATED_VARIANTS.items()
        },
        "by_date": {},
        "caveat": (
            "Retrospective feature reconstruction using only earlier calendar dates; "
            "not an exact timestamp-level reconstruction. All candidate tickets were "
            "frozen in the source shadow evaluation. The gate affects only research "
            "comparisons and does not change production predictions or betting."
        ),
    }

    for date in sorted({row["date"] for row in output}):
        subset = [row for row in output if row["date"] == date]
        summary["by_date"][date] = {
            "races": len(subset),
            "band_races": sum(int(row["band_applied"]) for row in subset),
            "baseline": summarize(subset, VARIANTS["baseline"]),
            "course_st_shrunk_conditional": summarize(
                subset, GATED_VARIANTS["course_st_shrunk"]
            ),
            "profile_shrunk_course_st_conditional": summarize(
                subset, GATED_VARIANTS["profile_shrunk_course_st"]
            ),
        }

    fields = list(output[0].keys())
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "complete_paired_races": len(output),
        "feature_eligible_races": len(eligible),
        "band_races": len(band_rows),
        "band_distribution": summary["band_distribution"],
        "baseline_all": summary["all_sample"]["baseline"],
        "course_st_shrunk_band": summary["band_only"]["course_st_shrunk"],
        "baseline_band": summary["band_only"]["baseline"],
        "course_st_shrunk_conditional_all": summary["conditional_gate_all_sample"]["course_st_shrunk"],
        "profile_shrunk_conditional_all": summary["conditional_gate_all_sample"]["profile_shrunk_course_st"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
