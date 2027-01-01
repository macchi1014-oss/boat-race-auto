#!/usr/bin/env python3
"""Descriptive, research-only feature audit for time-safe late official snapshots.

Joins the frozen prediction-time race snapshot and the selected later official
snapshot. It does not feed race results or payouts into prediction logic.
"""
import csv
import json
import math
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from snapshot_storage import iter_snapshot_rows

DATA = Path("data")
HISTORY = DATA / "official_beforeinfo_late_shadow_history.csv"
LIMITED = DATA / "limited_slot_late_refresh_races.csv"
OUTPUT = DATA / "late_snapshot_feature_analysis.json"
OUTPUT_CSV = DATA / "late_snapshot_feature_races.csv"
JST = timezone(timedelta(hours=9))


def key(row):
    return (str(row.get("date", "")), str(row.get("stadium_number", "")), str(row.get("race_number", "")))


def parse_time(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt
    except ValueError:
        return None


def num(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def latest_current_history(rows):
    latest = {}
    for row in rows:
        if row.get("baseline_source", "").strip() not in ("race_snapshot", "predictions_csv"):
            continue
        k = key(row)
        if k not in latest or row.get("snapshot_at", "") > latest[k].get("snapshot_at", ""):
            latest[k] = row
    return latest


def snapshot_index(kind, timestamp_field):
    index = {}
    for item in iter_snapshot_rows(kind, include_legacy=False):
        captured = parse_time(item.get(timestamp_field))
        if captured:
            index[(key(item), captured)] = item
    return index


def rank_values(values, lower_is_better=True):
    valid = [(lane, value) for lane, value in values.items() if value is not None]
    return [lane for lane, value in sorted(valid, key=lambda pair: pair[1], reverse=not lower_is_better)]


def quantile(values, q):
    values = sorted(value for value in values if value is not None)
    if not values:
        return None
    pos = (len(values) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)


def ticket_coverage(tickets, lane, position=None):
    if lane is None:
        return None
    for ticket in tickets:
        parts = ticket.split("-")
        if len(parts) != 3:
            continue
        if lane in parts if position is None else parts[position] == lane:
            return 1
    return 0


def extract_features(baseline, official):
    preview_boats = (baseline.get("preview") or {}).get("racers") or {}
    official_boats = official.get("boats") or {}
    lanes = [str(i) for i in range(1, 7)]
    courses = {}
    entry = {}
    st = {}
    exhibition = {}
    baseline_course_known = 0
    baseline_st_known = 0
    baseline_exhibition_known = 0
    course_changes_from_preview = 0
    for lane in lanes:
        boat = official_boats.get(lane) or {}
        old = preview_boats.get(lane) or {}
        course = num(boat.get("course_number"))
        entry_no = num(boat.get("entry_number"))
        courses[lane] = int(course) if course is not None else None
        entry[lane] = int(entry_no) if entry_no is not None else int(lane)
        st[lane] = num(boat.get("start_timing_value"))
        exhibition[lane] = num(boat.get("exhibition_time"))
        old_course = num(old.get("course_number"))
        old_st = num(old.get("start_timing"))
        old_ex = num(old.get("exhibition_time"))
        baseline_course_known += old_course is not None
        baseline_st_known += old_st is not None
        baseline_exhibition_known += old_ex is not None
        if old_course is not None and course is not None and old_course != course:
            course_changes_from_preview += 1

    course_change_lanes = [lane for lane in lanes if courses[lane] is not None and entry[lane] is not None and courses[lane] != entry[lane]]
    course_shift = sum(abs(courses[lane] - entry[lane]) for lane in course_change_lanes)
    st_valid = [value for value in st.values() if value is not None]
    ex_valid = [value for value in exhibition.values() if value is not None]
    st_rank = rank_values(st, True)
    ex_rank = rank_values(exhibition, True)
    st_sorted = sorted(st_valid)
    ex_sorted = sorted(ex_valid)
    st_spread = max(st_valid) - min(st_valid) if len(st_valid) == 6 else None
    ex_spread = max(ex_valid) - min(ex_valid) if len(ex_valid) == 6 else None
    st_gap12 = st_sorted[1] - st_sorted[0] if len(st_sorted) == 6 else None
    ex_gap12 = ex_sorted[1] - ex_sorted[0] if len(ex_sorted) == 6 else None
    st_inside_best = int(st_rank[0] in ("1", "2", "3")) if st_rank else None
    ex_inside_best = int(ex_rank[0] in ("1", "2", "3")) if ex_rank else None
    return {
        "baseline_course_known_count": baseline_course_known,
        "baseline_st_known_count": baseline_st_known,
        "baseline_exhibition_known_count": baseline_exhibition_known,
        "course_changed_from_baseline_preview_count": course_changes_from_preview if baseline_course_known else None,
        "entry_course_mismatch_count": len(course_change_lanes),
        "entry_course_shift_abs_sum": course_shift,
        "course_mismatch_lanes": ";".join(course_change_lanes),
        "st_spread": st_spread,
        "st_best_second_gap": st_gap12,
        "st_best_lane": st_rank[0] if len(st_rank) == 6 else None,
        "st_best_inside": st_inside_best if len(st_rank) == 6 else None,
        "exhibition_spread": ex_spread,
        "exhibition_best_second_gap": ex_gap12,
        "exhibition_best_lane": ex_rank[0] if len(ex_rank) == 6 else None,
        "exhibition_best_inside": ex_inside_best if len(ex_rank) == 6 else None,
    }


def summarize(rows, hit_field, return_field):
    n = len(rows)
    hits = sum(int(row.get(hit_field, 0)) for row in rows)
    returned = sum(float(row.get(return_field, 0) or 0) for row in rows)
    stake = n * 600
    return {
        "races": n,
        "hits": hits,
        "hit_rate_percent": round(hits / n * 100, 2) if n else None,
        "return_yen": round(returned, 2),
        "roi_percent": round(returned / stake * 100, 2) if stake else None,
    }


def group_summary(rows, field, bins):
    result = {}
    for label, predicate in bins:
        group = [row for row in rows if predicate(row.get(field))]
        if len(group) < 15:
            continue
        one_deltas = [float(r.get("limited1_return", 0) or 0) - float(r.get("baseline_return", 0) or 0) for r in group]
        two_deltas = [float(r.get("limited2_return", 0) or 0) - float(r.get("baseline_return", 0) or 0) for r in group]
        daily_one = defaultdict(float)
        daily_two = defaultdict(float)
        for row, one_delta, two_delta in zip(group, one_deltas, two_deltas):
            daily_one[row.get("date", "")] += one_delta
            daily_two[row.get("date", "")] += two_delta
        top5_one = sum(sorted((value for value in one_deltas if value > 0), reverse=True)[:5])
        top5_two = sum(sorted((value for value in two_deltas if value > 0), reverse=True)[:5])
        result[label] = {
            "n": len(group),
            "baseline": summarize(group, "baseline_hit", "baseline_return"),
            "one_slot": summarize(group, "limited1_hit", "limited1_return"),
            "two_slots": summarize(group, "limited2_hit", "limited2_return"),
            "one_slot_return_delta_yen": round(sum(one_deltas), 2),
            "one_slot_delta_ex_top5_positive_races_yen": round(sum(one_deltas) - top5_one, 2),
            "one_slot_positive_negative_flat_days": [sum(v > 0 for v in daily_one.values()), sum(v < 0 for v in daily_one.values()), sum(v == 0 for v in daily_one.values())],
            "two_slot_return_delta_yen": round(sum(two_deltas), 2),
            "two_slot_delta_ex_top5_positive_races_yen": round(sum(two_deltas) - top5_two, 2),
            "two_slot_positive_negative_flat_days": [sum(v > 0 for v in daily_two.values()), sum(v < 0 for v in daily_two.values()), sum(v == 0 for v in daily_two.values())],
            "days": len(set(row.get("date", "") for row in group)),
        }
    return result


def summarize_candidate_hypothesis(rows):
    """Evaluate one exploratory gate, with an explicit chronological split."""
    def eligible(row):
        main_first_lanes = [ticket.split("-")[0] for ticket in row.get("baseline_picks", "").split(";")[:3]]
        return int(row.get("entry_course_mismatch_count", 0)) >= 2 and row.get("exhibition_best_lane") not in main_first_lanes

    def detail(group):
        one_deltas = [float(r.get("limited1_return", 0) or 0) - float(r.get("baseline_return", 0) or 0) for r in group]
        top5 = sum(sorted((value for value in one_deltas if value > 0), reverse=True)[:5])
        return {
            "races": len(group),
            "dates": len({row.get("date", "") for row in group}),
            "baseline": summarize(group, "baseline_hit", "baseline_return"),
            "one_slot": summarize(group, "limited1_hit", "limited1_return"),
            "return_delta_yen": round(sum(one_deltas), 2),
            "return_delta_ex_top5_positive_races_yen": round(sum(one_deltas) - top5, 2),
            "new_only_hits": sum(int(r.get("limited1_hit", 0)) == 1 and int(r.get("baseline_hit", 0)) == 0 for r in group),
            "baseline_only_hits": sum(int(r.get("limited1_hit", 0)) == 0 and int(r.get("baseline_hit", 0)) == 1 for r in group),
        }

    selected = [row for row in rows if eligible(row)]
    early = [row for row in selected if row.get("date", "") <= "2026-12-21"]
    later = [row for row in selected if row.get("date", "") >= "2026-12-27"]
    return {
        "definition": "At least two boats have official course_number different from entry_number AND the fastest-exhibition lane is absent from the first-place positions of all three frozen baseline main tickets. Test only the already-defined one-backup-slot replacement; this is an exploratory hypothesis, not a production rule.",
        "all": detail(selected),
        "earlier_dates_through_2026_12_21": detail(early),
        "later_dates_from_2026_12_27": detail(later),
        "interpretation": "Historical split is descriptive only. If the incremental return disappears after removing the five largest positive race deltas, do not treat it as robust.",
    }


def main():
    history = latest_current_history(read_csv(HISTORY))
    limited_rows = read_csv(LIMITED)
    race_index = snapshot_index("race", "captured_at")
    official_index = snapshot_index("official", "captured_at")
    joined = []
    missing_baseline = missing_official = incomplete_official = 0

    for row in limited_rows:
        k = key(row)
        history_row = history.get(k)
        if not history_row:
            continue
        baseline_at = parse_time(history_row.get("baseline_generated_at"))
        official_at = parse_time(history_row.get("snapshot_at"))
        baseline = race_index.get((k, baseline_at)) if baseline_at else None
        official = official_index.get((k, official_at)) if official_at else None
        if baseline is None:
            missing_baseline += 1
            continue
        if official is None:
            missing_official += 1
            continue
        boats = official.get("boats") or {}
        if set(boats) != {"1", "2", "3", "4", "5", "6"} or any(
            num((boats.get(lane) or {}).get("start_timing_value")) is None
            or num((boats.get(lane) or {}).get("exhibition_time")) is None
            or num((boats.get(lane) or {}).get("course_number")) is None
            for lane in ("1", "2", "3", "4", "5", "6")
        ):
            incomplete_official += 1
            continue
        features = extract_features(baseline, official)
        baseline_picks = (history_row.get("baseline_main_candidates", "") + ";" + history_row.get("baseline_backup_candidates", "")).split(";")
        joined.append({**row, **features, "baseline_picks": ";".join(x for x in baseline_picks if x), "baseline_main_first_lanes": ";".join(ticket.split("-")[0] for ticket in history_row.get("baseline_main_candidates", "").split(";")[:3] if len(ticket.split("-")) == 3)})

    for row in joined:
        for feature, lane_field in (("st_best_lane", "st_best_lane"), ("exhibition_best_lane", "exhibition_best_lane")):
            lane = row.get(lane_field)
            row[feature + "_in_baseline_any_ticket"] = ticket_coverage(row.get("baseline_picks", "").split(";"), lane)
        row["st_best_lane_in_baseline_first"] = ticket_coverage(row.get("baseline_picks", "").split(";"), row.get("st_best_lane"), 0)
        row["exhibition_best_lane_in_baseline_first"] = ticket_coverage(row.get("baseline_picks", "").split(";"), row.get("exhibition_best_lane"), 0)

    ex_spreads = [row["exhibition_spread"] for row in joined]
    st_spreads = [row["st_spread"] for row in joined]
    ex_q1, ex_q2, ex_q3 = [quantile(ex_spreads, q) for q in (0.25, 0.5, 0.75)]
    st_q1, st_q2, st_q3 = [quantile(st_spreads, q) for q in (0.25, 0.5, 0.75)]

    def band(value, a, b, c):
        if value is None:
            return "missing"
        if value <= a:
            return "Q1_low"
        if value <= b:
            return "Q2"
        if value <= c:
            return "Q3"
        return "Q4_high"

    for row in joined:
        row["exhibition_spread_quartile"] = band(row["exhibition_spread"], ex_q1, ex_q2, ex_q3)
        row["st_spread_quartile"] = band(row["st_spread"], st_q1, st_q2, st_q3)
        mismatch = row["entry_course_mismatch_count"]
        row["course_mismatch_band"] = "0" if mismatch == 0 else ("1" if mismatch == 1 else "2+")

    metrics = {}
    for field in ("course_mismatch_band", "exhibition_spread_quartile", "st_spread_quartile", "st_best_inside", "exhibition_best_inside", "st_best_lane_in_baseline_any_ticket", "exhibition_best_lane_in_baseline_any_ticket", "st_best_lane_in_baseline_first", "exhibition_best_lane_in_baseline_first"):
        metrics[field] = group_summary(joined, field, [
            ("0", lambda x: str(x) == "0"),
            ("1", lambda x: str(x) == "1"),
            ("2+", lambda x: str(x) == "2+"),
            ("Q1_low", lambda x: x == "Q1_low"),
            ("Q2", lambda x: x == "Q2"),
            ("Q3", lambda x: x == "Q3"),
            ("Q4_high", lambda x: x == "Q4_high"),
            ("inside", lambda x: str(x) == "1"),
            ("outside", lambda x: str(x) == "0"),
        ])

    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "live_prediction_model_changed": False,
        "method": "Join current-policy latest-per-race history to the exact frozen race snapshot timestamp and exact selected official snapshot timestamp. Compute descriptive snapshot features; result/payout are evaluation labels only, never prediction inputs.",
        "counts": {
            "current_policy_limited_rows": len(limited_rows),
            "joined_complete_rows": len(joined),
            "missing_frozen_baseline_snapshot": missing_baseline,
            "missing_selected_official_snapshot": missing_official,
            "incomplete_official_snapshot": incomplete_official,
            "unique_dates": len({row.get("date") for row in joined}),
        },
        "quartile_cutoffs": {
            "exhibition_spread_seconds": {"q1": ex_q1, "median": ex_q2, "q3": ex_q3},
            "st_spread_seconds": {"q1": st_q1, "median": st_q2, "q3": st_q3},
        },
        "overall": {
            "baseline": summarize(joined, "baseline_hit", "baseline_return"),
            "one_slot": summarize(joined, "limited1_hit", "limited1_return"),
            "two_slots": summarize(joined, "limited2_hit", "limited2_return"),
        },
        "stratified": metrics,
        "candidate_hypothesis": summarize_candidate_hypothesis(joined),
        "caveat": "Descriptive subgroup associations only; features are not randomized and multiple comparisons are exploratory. Do not infer causality or adopt rules from these tables alone.",
        "decision": "research_only_no_adoption",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    csv_fields = [
        "date", "stadium_number", "race_number", "baseline_source", "snapshot_at", "minutes_left",
        "baseline_main_first_lanes", "entry_course_mismatch_count", "entry_course_shift_abs_sum", "course_mismatch_lanes",
        "st_spread", "st_best_second_gap", "st_best_lane", "st_best_inside",
        "exhibition_spread", "exhibition_best_second_gap", "exhibition_best_lane", "exhibition_best_inside",
        "baseline_hit", "baseline_return", "limited1_hit", "limited1_return",
        "limited2_hit", "limited2_return",
    ]
    with OUTPUT_CSV.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=csv_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(joined)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
