#!/usr/bin/env python3
"""Research-only paired venue breakdown from the chronological backtest CSV."""
import csv
import json
from collections import defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_backtest.csv")
OUTPUT = Path("data/second_gen_venue_performance.json")
STAKE_PER_RACE = 600


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Missing input: {SOURCE}")
    groups = defaultdict(lambda: {
        "races": 0, "top1": 0, "top4": 0, "hits": 0,
        "stake": 0, "returned": 0, "high_payout_races": 0,
    })
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"date", "stadium_number", "race_number", "model",
                    "winner_top1", "winner_in_top4", "combo_hit", "payout_yen"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise SystemExit("Backtest CSV is missing required fields")
        seen = set()
        for row in reader:
            model = row["model"]
            if model not in {"baseline", "second_gen"}:
                continue
            key = (row["date"], row["stadium_number"], row["race_number"], model)
            if key in seen:
                raise SystemExit(f"Duplicate model/race row: {key}")
            seen.add(key)
            item = groups[(row["stadium_number"], model)]
            item["races"] += 1
            item["top1"] += row["winner_top1"] == "1"
            item["top4"] += row["winner_in_top4"] == "1"
            hit = row["combo_hit"] == "1"
            item["hits"] += hit
            item["stake"] += STAKE_PER_RACE
            payout = int(float(row["payout_yen"] or 0))
            item["high_payout_races"] += payout >= 10000
            if hit:
                item["returned"] += payout

    venues = sorted({venue for venue, _ in groups}, key=int)
    output_venues = []
    for venue in venues:
        entry = {"venue": venue}
        for model in ("baseline", "second_gen"):
            item = groups[(venue, model)]
            n = item["races"]
            if not n:
                continue
            entry[model] = {
                "races": n,
                "winner_top1_percent": round(item["top1"] / n * 100, 2),
                "winner_top4_percent": round(item["top4"] / n * 100, 2),
                "six_ticket_hit_percent": round(item["hits"] / n * 100, 2),
                "roi_percent": round(item["returned"] / item["stake"] * 100, 2),
                "profit_yen": item["returned"] - item["stake"],
                "high_payout_races": item["high_payout_races"],
            }
        if set(entry) != {"venue", "baseline", "second_gen"}:
            raise SystemExit(f"Venue {venue} is not paired across both models")
        if entry["baseline"]["races"] != entry["second_gen"]["races"]:
            raise SystemExit(f"Venue {venue} has unequal paired race counts")
        output_venues.append(entry)

    payload = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "hypothetical_only_not_actual_bets": True,
        "method": "Chronological paired backtest; 3 main + 3 backup tickets at 100 yen each; payout credited only when exact combination is among the six tickets.",
        "source": str(SOURCE),
        "stake_yen_per_race": STAKE_PER_RACE,
        "venues_present": len(output_venues),
        "venues": output_venues,
        "caveat": "Venue sample sizes vary and the evaluated window is short. Missing venues are not zero-performance venues; they had no paired races in this source window. No production rule is changed.",
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Venue performance breakdown complete: {len(output_venues)} venues.")


if __name__ == "__main__":
    main()
