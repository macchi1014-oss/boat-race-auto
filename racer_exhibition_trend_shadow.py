#!/usr/bin/env python3
"""Research-only evaluation of pre-deadline exhibition and ST trends."""
import csv, json, math
from collections import defaultdict
from pathlib import Path
from statistics import mean, pstdev

DATA = Path("data")
HISTORY = DATA / "racer_snapshot_history.csv"
RESULTS = DATA / "race_results.csv"
OUT_CSV = DATA / "racer_exhibition_trend_shadow.csv"
OUT_JSON = DATA / "racer_exhibition_trend_shadow_evaluation.json"


def num(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def zscores(values):
    valid = [v for v in values.values() if v is not None]
    if len(valid) < 2 or pstdev(valid) <= 1e-12:
        return {k: 0.0 for k in values}
    avg, sd = mean(valid), pstdev(valid)
    return {k: ((v - avg) / sd if v is not None else 0.0)
            for k, v in values.items()}


def ranks(values):
    return {key: pos for pos, (key, _) in enumerate(
        sorted(values.items(), key=lambda item: (item[1], item[0])), 1)}


def main():
    if not HISTORY.exists() or not RESULTS.exists():
        raise SystemExit("Snapshot history or settled race results are missing")
    groups = defaultdict(list)
    with HISTORY.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            mins = num(row.get("minutes_before_deadline"))
            if mins is None or not 0 < mins <= 30:
                continue
            key = (row.get("date", ""), str(row.get("stadium_number", "")),
                   str(row.get("race_number", "")))
            lane, racer, captured = (str(row.get("entry_number", "")).strip(),
                                     str(row.get("racer_number", "")).strip(),
                                     row.get("captured_at", ""))
            if not all(key) or not lane or not racer or not captured:
                continue
            row["_exh"], row["_st"] = num(row.get("exhibition_time")), num(row.get("start_timing"))
            groups[(key, lane, racer)].append(row)

    outcomes = {}
    with RESULTS.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            lanes = str(row.get("winning_combination", "")).strip().split("-")
            if len(lanes) != 3 or not all(x.isdigit() for x in lanes):
                continue
            key = (row.get("date", ""), str(row.get("stadium_number", "")),
                   str(row.get("race_number", "")))
            outcomes[key] = {lane: pos for pos, lane in enumerate(lanes, 1)}

    by_race = defaultdict(list)
    for (key, lane, racer), obs in groups.items():
        obs.sort(key=lambda x: x["captured_at"])
        ex = [x for x in obs if x["_exh"] is not None]
        st = [x for x in obs if x["_st"] is not None]
        by_race[key].append({
            "date": key[0], "stadium_number": key[1], "race_number": key[2],
            "entry_number": lane, "racer_number": racer,
            "observations": len(obs), "exhibition_observations": len(ex),
            "latest_minutes_before_deadline": num(ex[-1].get("minutes_before_deadline")) if ex else None,
            "latest_exhibition_time": ex[-1]["_exh"] if ex else None,
            "exhibition_time_delta": ex[-1]["_exh"] - ex[0]["_exh"] if len(ex) >= 2 else None,
            "latest_start_timing": st[-1]["_st"] if st else None,
            "start_timing_delta": st[-1]["_st"] - st[0]["_st"] if len(st) >= 2 else None,
            "finish_position": outcomes.get(key, {}).get(lane),
        })

    output, metrics = [], []
    for key, boats in sorted(by_race.items()):
        if key not in outcomes:
            continue
        # Keep all six starters. The result feed contains only the
        # trifecta podium, so lanes finishing 4th-6th have unknown rank,
        # not missing starters; excluding them would corrupt six-boat ranks.
        if len(boats) != 6 or len({b["entry_number"] for b in boats}) != 6:
            continue
        lanes = [b["entry_number"] for b in boats]
        available_exh = [b["latest_exhibition_time"] for b in boats
                         if b["latest_exhibition_time"] is not None]
        if len(available_exh) < 3:
            continue
        # Median-impute missing exhibition values so every boat in the race
        # remains in the ranking; record coverage and never drop non-podium boats.
        median_exh = sorted(available_exh)[len(available_exh) // 2]
        exh = {b["entry_number"]: (
            b["latest_exhibition_time"] if b["latest_exhibition_time"] is not None
            else median_exh) for b in boats}
        de = {b["entry_number"]: b["exhibition_time_delta"] for b in boats}
        st = {b["entry_number"]: b["latest_start_timing"] for b in boats}
        ds = {b["entry_number"]: b["start_timing_delta"] for b in boats}
        ze, zs, zst = zscores(de), zscores(ds), zscores(st)
        base_rank = ranks(exh)
        # Conservative trend perturbation: a negative delta means improving.
        trend_score = {lane: exh[lane] + 0.20 * ze[lane] * 0.01 for lane in lanes}
        combined_score = {
            lane: exh[lane] + 0.20 * ze[lane] * 0.01
                  + (0.05 * zst[lane] * 0.01 if st[lane] is not None else 0)
                  + 0.05 * zs[lane] * 0.01
            for lane in lanes
        }
        tr_rank, co_rank = ranks(trend_score), ranks(combined_score)
        actual = {b["entry_number"]: b["finish_position"] for b in boats}
        actual_podium = {lane: pos for lane, pos in actual.items() if pos in (1, 2, 3)}
        def mae(pred):
            return mean(abs(pred[lane] - actual_podium[lane])
                        for lane in actual_podium)
        def podium_top3_recall(pred):
            return sum(pred[lane] <= 3 for lane in actual_podium) / 3
        def podium_mean_rank(pred):
            return mean(pred[lane] for lane in actual_podium)
        metrics.append({
            "boats": len(boats),
            "exhibition_coverage": len(available_exh) / 6,
            "delta_boats": sum(v is not None for v in de.values()),
            "baseline_mae": mae(base_rank), "trend_mae": mae(tr_rank),
            "combined_mae": mae(co_rank),
            "baseline_podium_top3_recall": podium_top3_recall(base_rank),
            "trend_podium_top3_recall": podium_top3_recall(tr_rank),
            "combined_podium_top3_recall": podium_top3_recall(co_rank),
            "baseline_podium_mean_rank": podium_mean_rank(base_rank),
            "trend_podium_mean_rank": podium_mean_rank(tr_rank),
            "combined_podium_mean_rank": podium_mean_rank(co_rank),
        })
        for b in boats:
            lane = b["entry_number"]
            b["baseline_exhibition_rank"] = base_rank[lane]
            b["trend_exhibition_rank"] = tr_rank[lane]
            b["combined_trend_rank"] = co_rank[lane]
            output.append(b)

    fields = ["date","stadium_number","race_number","entry_number","racer_number",
              "observations","exhibition_observations","latest_minutes_before_deadline",
              "latest_exhibition_time","exhibition_time_delta","latest_start_timing",
              "start_timing_delta","finish_position","baseline_exhibition_rank",
              "trend_exhibition_rank","combined_trend_rank"]
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(output)
    n = len(metrics)
    avg = lambda k: round(mean(x[k] for x in metrics), 4) if n else None
    report = {
        "research_only": True, "does_not_change_live_predictions": True,
        "uses_only_pre_deadline_observations": True, "uses_final_30_minute_window": True,
        "same_settled_race_and_boat_samples": True,
        "trend_adjustment_is_experimental_not_live_weight": True,
        "settled_races": n, "boat_rows": len(output),
        "boats_with_multiple_exhibition_observations": sum(
            x["exhibition_observations"] >= 2 for x in output),
        "mean_exhibition_coverage_per_race": round(
            mean(x["exhibition_coverage"] for x in metrics), 4) if n else 0,
        "races_with_any_exhibition_delta": sum(x["delta_boats"] > 0 for x in metrics),
        "mean_rank_absolute_error_on_full_six_boats": {
            "latest_exhibition_only": avg("baseline_mae"),
            "exhibition_level_plus_trend": avg("trend_mae"),
            "exhibition_plus_ST_trend": avg("combined_mae")},
        "actual_podium_predicted_top3_recall": {
            "latest_exhibition_only": avg("baseline_podium_top3_recall"),
            "exhibition_level_plus_trend": avg("trend_podium_top3_recall"),
            "exhibition_plus_ST_trend": avg("combined_podium_top3_recall")},
        "mean_predicted_rank_of_actual_podium": {
            "latest_exhibition_only": avg("baseline_podium_mean_rank"),
            "exhibition_level_plus_trend": avg("trend_podium_mean_rank"),
            "exhibition_plus_ST_trend": avg("combined_podium_mean_rank")},
        "mean_exhibition_delta_boats_per_race": round(
            mean(x["delta_boats"] for x in metrics), 2) if n else 0,
        "note": "Ranks are calculated across all six boats. Only actual podium finish positions are available from the trifecta result; missing exhibition values are median-imputed within race. These are ranking diagnostics, not betting ROI."
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
