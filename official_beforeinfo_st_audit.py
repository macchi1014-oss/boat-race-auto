#!/usr/bin/env python3
"""Research-only audit: compare official pre-race exhibition ST with actual race ST/results."""
import json
import os
from collections import defaultdict
from datetime import datetime

DATA_DIR = "data"
SNAPSHOT_FILE = os.path.join(DATA_DIR, "official_beforeinfo_snapshots.jsonl")
OUTPUT_FILE = os.path.join(DATA_DIR, "official_beforeinfo_st_audit.json")


def load_daily_program(date):
    path = os.path.join(DATA_DIR, date.replace("-", "") + ".json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as stream:
        payload = json.load(stream)
    return payload.get("programs", {}).get("stadiums", {})


def num(value):
    try:
        return float(value) if value is not None and value != "" else None
    except (TypeError, ValueError):
        return None


def mean(values):
    return round(sum(values) / len(values), 5) if values else None


def summarize(rows):
    n = len(rows)
    return {
        "boats": n,
        "top3_rate": round(sum(x["finish"] <= 3 for x in rows) / n, 5) if n else None,
        "win_rate": round(sum(x["finish"] == 1 for x in rows) / n, 5) if n else None,
        "mean_finish": mean([x["finish"] for x in rows]),
        "mean_exhibition_st": mean([x["exhibition_st"] for x in rows if x["exhibition_st"] is not None]),
        "mean_actual_st": mean([x["actual_st"] for x in rows if x["actual_st"] is not None]),
        "mean_st_delta_actual_minus_exhibition": mean([
            x["actual_st"] - x["exhibition_st"]
            for x in rows if x["actual_st"] is not None and x["exhibition_st"] is not None
        ]),
    }


def main():
    if not os.path.exists(SNAPSHOT_FILE):
        print("No official snapshots; skipping audit.")
        return
    latest = {}
    with open(SNAPSHOT_FILE, encoding="utf-8") as stream:
        for line in stream:
            try:
                item = json.loads(line)
                key = (item.get("date"), str(item.get("stadium_number")), str(item.get("race_number")))
                if all(key) and (key not in latest or item.get("captured_at", "") > latest[key].get("captured_at", "")):
                    latest[key] = item
            except (json.JSONDecodeError, TypeError):
                continue

    rows = []
    race_count = 0
    for (date, stadium, race_no), snapshot in latest.items():
        stadiums = load_daily_program(date)
        race = (stadiums.get(stadium, {}).get("races", {}) or {}).get(race_no)
        if not race:
            continue
        actual = (race.get("result") or {}).get("racers") or {}
        racers = race.get("racers") or {}
        preview = (race.get("preview") or {}).get("racers") or {}
        boats = snapshot.get("boats") or {}
        race_rows = []
        for lane, snap_boat in boats.items():
            result_boat = actual.get(str(lane)) or {}
            program_boat = racers.get(str(lane)) or {}
            preview_boat = preview.get(str(lane)) or {}
            finish = num(result_boat.get("place_number"))
            if finish is None:
                continue
            raw = str(snap_boat.get("start_timing_source") or "").strip().upper()
            flag = snap_boat.get("start_timing_flag") or ("F" if raw.startswith("F") else "L" if raw.startswith("L") else "NORMAL")
            exhibition_st = num(snap_boat.get("start_timing_value"))
            if exhibition_st is None and flag == "NORMAL":
                exhibition_st = num(snap_boat.get("start_timing"))
            actual_st = num(result_boat.get("start_timing"))
            item = {
                "date": date, "stadium": int(stadium), "race": int(race_no),
                "lane": int(lane), "racer_number": program_boat.get("number"),
                "flag": flag, "finish": int(finish),
                "exhibition_st": exhibition_st, "actual_st": actual_st,
                "exhibition_time": num(snap_boat.get("exhibition_time")),
                "course": num(snap_boat.get("course_number")),
                "preview_st": num(preview_boat.get("start_timing")),
            }
            rows.append(item)
            race_rows.append(item)
        if len(race_rows) >= 4:
            race_count += 1

    groups = defaultdict(list)
    lane_groups = defaultdict(list)
    racer_groups = defaultdict(list)
    for item in rows:
        groups[item["flag"]].append(item)
        lane_groups[str(item["lane"])].append(item)
        if item["racer_number"] is not None:
            racer_groups[str(item["racer_number"])].append(item)

    # Rank only valid NORMAL exhibition ST values; smaller ST is faster.
    rank_rows = []
    by_race = defaultdict(list)
    for item in rows:
        by_race[(item["date"], item["stadium"], item["race"])].append(item)
    for race_rows in by_race.values():
        valid = [x for x in race_rows if x["flag"] == "NORMAL" and x["exhibition_st"] is not None]
        valid.sort(key=lambda x: x["exhibition_st"])
        for rank, item in enumerate(valid, 1):
            item["exhibition_st_rank"] = rank
            if item["actual_st"] is not None:
                rank_rows.append(item)

    output = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "generated_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "matched_races": race_count,
        "matched_boats": len(rows),
        "flag_groups": {key: summarize(value) for key, value in sorted(groups.items())},
        "lane_groups": {key: summarize(value) for key, value in sorted(lane_groups.items())},
        "valid_exhibition_st_rank_samples": len(rank_rows),
        "exhibition_st_rank_winner_counts": {
            str(rank): sum(x["exhibition_st_rank"] == rank and x["finish"] == 1 for x in rank_rows)
            for rank in range(1, 7)
        },
        "racer_samples_min_3": {
            key: summarize(value) for key, value in sorted(racer_groups.items()) if len(value) >= 3
        },
        "limitations": [
            "Only latest official pre-deadline snapshot per race is used.",
            "F/L flags are exhibition display statuses, not actual-race disqualifications.",
            "Descriptive associations are not causal and are not used by live predictions.",
            "Racer-level summaries require at least three matched races and remain exploratory."
        ]
    }
    with open(OUTPUT_FILE, "w", encoding="utf-8") as stream:
        json.dump(output, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({
        "matched_races": race_count, "matched_boats": len(rows),
        "flag_groups": output["flag_groups"],
        "rank_samples": len(rank_rows)
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
