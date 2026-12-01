#!/usr/bin/env python3
"""Research-only race-flow pattern matrix from completed race labels.

Groups actual top-three course sequence by raw winner-technique code and winner
course. No undocumented technique labels are inferred. These are retrospective
descriptions only and are never used as pre-race features.
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

SOURCE = Path("data/second_gen_race_flow_tendencies.csv")
OUT = Path("data/second_gen_race_flow_pattern_matrix.csv")
SUMMARY = Path("data/second_gen_race_flow_pattern_matrix.json")


def clean(v):
    v = str(v or "").strip()
    return v if v in {"1", "2", "3", "4", "5", "6"} else "欠損"


def main():
    if not SOURCE.exists():
        raise SystemExit("Race-flow tendency source is missing")
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    groups = defaultdict(Counter)
    course_groups = defaultdict(Counter)
    technique_groups = defaultdict(Counter)
    entry_change_groups = defaultdict(Counter)
    valid = 0
    for r in rows:
        winner = clean(r.get("winner_course"))
        second = clean(r.get("second_course"))
        third = clean(r.get("third_course"))
        technique = str(r.get("technique_code", "")).strip() or "欠損"
        if winner == "欠損" or second == "欠損" or third == "欠損":
            continue
        seq = f"{winner}-{second}-{third}"
        valid += 1
        groups[(winner, technique)][seq] += 1
        course_groups[winner][seq] += 1
        technique_groups[technique][seq] += 1
        changed = str(r.get("winner_entry_to_course_change", "0")) == "1"
        entry_change_groups["進入変更あり" if changed else "進入変更なし"][seq] += 1

    output = []
    def emit(group_type, group, counter):
        total = sum(counter.values())
        for seq, count in counter.most_common():
            output.append({
                "group_type": group_type,
                "group": group,
                "top3_course_sequence": seq,
                "count": count,
                "group_total": total,
                "within_group_percent": round(100 * count / total, 2) if total else 0,
                "minimum_count_5_filter": count >= 5,
            })

    for (winner, technique), counter in sorted(groups.items()):
        emit("winner_course_x_raw_technique", f"winner_course={winner}|technique={technique}", counter)
    for winner, counter in sorted(course_groups.items()):
        emit("winner_course", winner, counter)
    for technique, counter in sorted(technique_groups.items()):
        emit("raw_technique", technique, counter)
    for change, counter in sorted(entry_change_groups.items()):
        emit("winner_entry_change", change, counter)

    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "group_type", "group", "top3_course_sequence", "count",
            "group_total", "within_group_percent", "minimum_count_5_filter"])
        writer.writeheader()
        writer.writerows(output)

    summary = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "retrospective_labels_only": True,
        "raw_technique_codes_unmapped": True,
        "source_races": len(rows),
        "valid_top_three_course_sequences": valid,
        "group_count": len(groups) + len(course_groups) + len(technique_groups) + len(entry_change_groups),
        "output_rows": len(output),
        "rows_with_minimum_count_5": sum(x["minimum_count_5_filter"] for x in output),
        "top_sequences_by_winner_course": {
            course: [{"sequence": seq, "count": n,
                      "within_group_percent": round(100*n/sum(counter.values()), 2)}
                     for seq, n in counter.most_common(8)]
            for course, counter in sorted(course_groups.items())
        },
        "top_sequences_by_raw_technique": {
            technique: [{"sequence": seq, "count": n,
                         "within_group_percent": round(100*n/sum(counter.values()), 2)}
                        for seq, n in counter.most_common(8)]
            for technique, counter in sorted(technique_groups.items())
        },
        "top_sequences_by_course_and_technique": {
            f"course={course}|technique={technique}": [
                {"sequence": seq, "count": n,
                 "within_group_percent": round(100*n/sum(counter.values()), 2)}
                for seq, n in counter.most_common(5)]
            for (course, technique), counter in sorted(groups.items())
            if sum(counter.values()) >= 5
        },
        "caveats": [
            "All course positions and technique codes are post-race outcomes, not pre-race predictors.",
            "Raw technique codes are intentionally not translated without a verified source mapping.",
            "Sequence frequencies are descriptive and may be confounded by venue, class, conditions and race selection.",
            "Groups below five observations are retained but explicitly flagged; do not infer stable tendencies from them."
        ]
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    if valid != sum(sum(c.values()) for c in course_groups.values()):
        raise SystemExit("Course-sequence reconciliation failed")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
