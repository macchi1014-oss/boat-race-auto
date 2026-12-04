#!/usr/bin/env python3
"""Research-only shadow evaluation of exhibition/ST trends.

Uses only observations captured before each race deadline. It never changes
main.py predictions. Compares snapshot-trend racer rankings with the existing
main/backup candidate ranking on races with recorded results.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

DATA = Path("data")
HISTORY = DATA / "racer_snapshot_history.csv"
ANALYSIS = DATA / "race_analysis.csv"
OUT_CSV = DATA / "snapshot_trend_shadow.csv"
OUT_JSON = DATA / "snapshot_trend_shadow_report.json"


def num(value):
    try:
        if value is None or str(value).strip() == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def read(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def rank_points(values, higher=False):
    valid = [(lane, value) for lane, value in values.items() if value is not None]
    valid.sort(key=lambda x: x[1], reverse=higher)
    return {lane: len(valid) - index for index, (lane, _) in enumerate(valid)}


def combos(value):
    return [item.strip() for item in (value or "").split(";") if item.strip()]


def baseline_scores(row):
    scores = {str(i): 0.0 for i in range(1, 7)}
    for field, weights in (("main_candidates", (3.0, 2.0, 1.0)),
                           ("backup_candidates", (1.5, 1.0, 0.5))):
        for combo in combos(row.get(field)):
            parts = combo.split("-")
            if len(parts) == 3:
                for lane, weight in zip(parts, weights):
                    if lane in scores:
                        scores[lane] += weight
    return scores


def main():
    history = read(HISTORY)
    analyses = read(ANALYSIS)
    if not history or not analyses:
        raise SystemExit("History or race analysis is missing")

    snapshots = defaultdict(lambda: defaultdict(list))
    for row in history:
        minutes = num(row.get("minutes_before_deadline"))
        racer = str(row.get("racer_number", "")).strip()
        if minutes is None or minutes <= 0 or not racer:
            continue
        key = (row.get("date", ""), str(row.get("stadium_number", "")),
               str(row.get("race_number", "")))
        snapshots[key][racer].append(row)

    output, race_metrics = [], []
    for race in analyses:
        key = (race.get("date", ""), str(race.get("stadium_number", "")),
               str(race.get("race_number", "")))
        try:
            actual = json.loads(race.get("actual_racers") or "{}")
        except json.JSONDecodeError:
            continue

        finish_by_lane = {}
        for lane, item in actual.items():
            if isinstance(item, dict):
                finish = num(item.get("place_number"))
                if finish is not None:
                    finish_by_lane[str(lane)] = int(finish)
        if len(finish_by_lane) != 6:
            continue

        by_lane = {}
        for racer, observations in snapshots.get(key, {}).items():
            ordered = sorted(observations, key=lambda x: x.get("captured_at", ""))
            latest = ordered[-1]
            previous = ordered[-2] if len(ordered) >= 2 else None
            lane = str(latest.get("entry_number", "")).strip()
            if lane not in {"1", "2", "3", "4", "5", "6"}:
                continue
            ex_now = num(latest.get("exhibition_time"))
            st_now = num(latest.get("start_timing"))
            ex_prev = num(previous.get("exhibition_time")) if previous else None
            st_prev = num(previous.get("start_timing")) if previous else None
            by_lane[lane] = {
                "ex": ex_now, "st": st_now,
                "ex_delta": ex_now - ex_prev if ex_now is not None and ex_prev is not None else None,
                "st_delta": st_now - st_prev if st_now is not None and st_prev is not None else None,
                "samples": len(ordered), "racer_number": racer,
            }

        if len(by_lane) != 6:
            continue

        ex = rank_points({lane: x["ex"] for lane, x in by_lane.items()})
        st = rank_points({lane: x["st"] for lane, x in by_lane.items()})
        ex_trend = rank_points({lane: x["ex_delta"] for lane, x in by_lane.items()})
        st_trend = rank_points({lane: x["st_delta"] for lane, x in by_lane.items()})
        ex_stability = rank_points({
            lane: abs(x["ex_delta"]) if x["ex_delta"] is not None else None
            for lane, x in by_lane.items()
        })
        st_stability = rank_points({
            lane: abs(x["st_delta"]) if x["st_delta"] is not None else None
            for lane, x in by_lane.items()
        })

        # Fixed research weights; no fitting against the result being evaluated.
        shadow = {
            lane: 3 * ex.get(lane, 0) + 2 * st.get(lane, 0)
                  + ex_trend.get(lane, 0) + st_trend.get(lane, 0)
                  + ex_stability.get(lane, 0) + st_stability.get(lane, 0)
            for lane in by_lane
        }
        baseline = baseline_scores(race)
        actual_first = next((lane for lane, place in finish_by_lane.items() if place == 1), None)
        actual_top3 = {lane for lane, place in finish_by_lane.items() if place <= 3}
        if actual_first is None or len(actual_top3) != 3:
            continue

        shadow_order = sorted(shadow, key=lambda lane: (-shadow[lane], int(lane)))
        base_order = sorted(baseline, key=lambda lane: (-baseline[lane], int(lane)))
        shadow_top3, base_top3 = set(shadow_order[:3]), set(base_order[:3])
        race_metrics.append({
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "shadow_winner_rank": shadow_order.index(actual_first) + 1,
            "baseline_winner_rank": base_order.index(actual_first) + 1,
            "shadow_top3_hits": len(shadow_top3 & actual_top3),
            "baseline_top3_hits": len(base_top3 & actual_top3),
            "lanes_with_two_or_more_snapshots": sum(x["samples"] >= 2 for x in by_lane.values()),
        })
        for lane, feature in by_lane.items():
            output.append({
                "date": key[0], "stadium_number": key[1], "race_number": key[2],
                "lane": lane, "racer_number": feature["racer_number"],
                "snapshot_count": feature["samples"],
                "latest_exhibition_time": feature["ex"],
                "latest_start_timing": feature["st"],
                "exhibition_time_delta": feature["ex_delta"],
                "start_timing_delta": feature["st_delta"],
                "shadow_score": round(shadow[lane], 3),
                "shadow_rank": shadow_order.index(lane) + 1,
                "baseline_score": round(baseline[lane], 3),
                "baseline_rank": base_order.index(lane) + 1,
                "actual_finish": finish_by_lane.get(lane, ""),
            })

    if not race_metrics:
        raise SystemExit("No settled races with six complete snapshot lanes found")

    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)

    n = len(race_metrics)
    report = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "method": "latest pre-deadline exhibition/ST plus two-snapshot trend and absolute-change consistency; fixed heuristic weights, no outcome fitting",
        "races_evaluated": n,
        "shadow_winner_rank_1_percent": round(100 * sum(x["shadow_winner_rank"] == 1 for x in race_metrics) / n, 2),
        "baseline_winner_rank_1_percent": round(100 * sum(x["baseline_winner_rank"] == 1 for x in race_metrics) / n, 2),
        "shadow_mean_winner_rank": round(sum(x["shadow_winner_rank"] for x in race_metrics) / n, 3),
        "baseline_mean_winner_rank": round(sum(x["baseline_winner_rank"] for x in race_metrics) / n, 3),
        "shadow_mean_top3_hits": round(sum(x["shadow_top3_hits"] for x in race_metrics) / n, 3),
        "baseline_mean_top3_hits": round(sum(x["baseline_top3_hits"] for x in race_metrics) / n, 3),
        "races_with_two_or_more_snapshots_for_all_six": sum(x["lanes_with_two_or_more_snapshots"] == 6 for x in race_metrics),
        "paired_races": race_metrics,
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "paired_races"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
