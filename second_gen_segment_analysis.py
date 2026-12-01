#!/usr/bin/env python3
"""Research-only segmented analysis of second-generation feature ablation."""
import csv
import json
from collections import defaultdict
from pathlib import Path

INPUT = Path("data/second_gen_ablation.csv")
OUTPUT = Path("data/second_gen_ablation_segments.json")
VARIANTS = [
    "baseline", "snapshot_start_only", "course_top2_only", "recent_finish_only",
    "course_avg_st_only", "course_st_consistency_only",
    "st_consistency_fallback_only", "historical_features_only",
    "course_avg_st_plus_course_top2", "course_avg_st_plus_recent_finish",
    "course_avg_st_plus_course_top2_recent_finish",
    "course_avg_st_plus_snapshot_start", "course_avg_st_plus_st_consistency",
    "full_second_gen",
]


def summarize(rows):
    total = len(rows)
    settled = [r for r in rows if r.get("payout_yen", "") != ""]
    hits = [r for r in settled if r.get("combo_hit") == "1"]
    returned = sum(int(float(r["payout_yen"])) for r in hits)
    stake = len(settled) * 600
    top1 = sum(r.get("winner_top1") == "1" for r in rows)
    top4 = sum(r.get("winner_in_top4") == "1" for r in rows)
    combo_hits = sum(r.get("combo_hit") == "1" for r in rows)
    return {
        "races": total,
        "payout_matched_races": len(settled),
        "winner_top1_rate_percent": round(top1 / total * 100, 2) if total else 0,
        "winner_in_top4_rate_percent": round(top4 / total * 100, 2) if total else 0,
        "six_ticket_hit_rate_percent": round(combo_hits / total * 100, 2) if total else 0,
        "assumed_stake_yen": stake,
        "assumed_return_yen": returned,
        "assumed_profit_yen": returned - stake,
        "assumed_roi_percent": round(returned / stake * 100, 2) if stake else 0,
    }


def compare_subset(base_rows, test_rows):
    """Compare both variants on exactly the same race identities."""
    base_keys = {
        (r["date"], r["stadium_number"], r["race_number"]) for r in base_rows
    }
    test_keys = {
        (r["date"], r["stadium_number"], r["race_number"]) for r in test_rows
    }
    if base_keys != test_keys:
        raise SystemExit("Baseline and ST fallback subset race identities differ")
    baseline = summarize(base_rows)
    fallback = summarize(test_rows)
    delta_fields = [
        "winner_top1_rate_percent",
        "winner_in_top4_rate_percent",
        "six_ticket_hit_rate_percent",
        "assumed_roi_percent",
        "assumed_profit_yen",
    ]
    delta = {
        field: round(fallback[field] - baseline[field], 2)
        for field in delta_fields
    }
    return {
        "paired_races": len(base_keys),
        "baseline": baseline,
        "st_consistency_fallback_only": fallback,
        "delta_fallback_minus_baseline": delta,
    }


def main():
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit("Ablation CSV is empty")

    dates = sorted({r["date"] for r in rows})
    midpoint = max(1, len(dates) // 2)
    early_dates = set(dates[:midpoint])
    late_dates = set(dates[midpoint:])

    groups = defaultdict(list)
    for row in rows:
        date = row["date"]
        race_no = int(row["race_number"])
        groups[("venue", row["stadium_number"])].append(row)
        groups[("period", "early" if date in early_dates else "late")].append(row)
        band = "R1-R4" if race_no <= 4 else "R5-R8" if race_no <= 8 else "R9-R12"
        groups[("race_band", band)].append(row)

    output = {
        "research_only": True,
        "does_not_change_live_predictions": True,
        "method": "same paired race identities; chronological no-same-day-leakage source data",
        "date_ranges": {
            "early": [min(early_dates), max(early_dates)] if early_dates else None,
            "late": [min(late_dates), max(late_dates)] if late_dates else None,
        },
        "minimum_races_for_venue_interpretation": 30,
        "groups": {},
        "caveat": "会場・期間・レース番号別の探索的集計。少数サンプルの順位は採用判断に使わず、期間延長後に再検証する。",
    }

    for (kind, key), group_rows in sorted(groups.items()):
        by_variant = defaultdict(list)
        race_sets = defaultdict(set)
        for row in group_rows:
            variant = row["variant"]
            by_variant[variant].append(row)
            race_sets[variant].add((row["date"], row["stadium_number"], row["race_number"]))
        if any(race_sets[v] != race_sets[VARIANTS[0]] for v in VARIANTS):
            raise SystemExit(f"Unpaired race identities in {kind}:{key}")
        metrics = {v: summarize(by_variant[v]) for v in VARIANTS}
        baseline_metric_counts = {
            (r["date"], r["stadium_number"], r["race_number"]): int(r.get("metrics_used") or 0)
            for r in by_variant["baseline"]
        }
        for variant in VARIANTS:
            active = sum(
                int(r.get("metrics_used") or 0) > baseline_metric_counts.get(
                    (r["date"], r["stadium_number"], r["race_number"]), 0
                )
                for r in by_variant[variant]
            )
            metrics[variant]["added_feature_active_races"] = active
            metrics[variant]["added_feature_active_rate_percent"] = (
                round(active / len(by_variant[variant]) * 100, 2)
                if by_variant[variant] else 0
            )
        # Separate races where the fallback feature was available and where it
        # actually changed the six-ticket set. This distinguishes data coverage
        # from a real prediction effect.
        baseline_by_key = {
            (r["date"], r["stadium_number"], r["race_number"]): r
            for r in by_variant["baseline"]
        }
        fallback_rows = by_variant["st_consistency_fallback_only"]
        active_rows, inactive_rows, changed_rows, unchanged_rows = [], [], [], []
        for row in fallback_rows:
            race_key = (row["date"], row["stadium_number"], row["race_number"])
            base_row = baseline_by_key[race_key]
            is_active = int(row.get("metrics_used") or 0) > int(base_row.get("metrics_used") or 0)
            if is_active:
                active_rows.append(row)
            else:
                inactive_rows.append(row)
            picks_changed = (
                row.get("main_candidates") != base_row.get("main_candidates")
                or row.get("backup_candidates") != base_row.get("backup_candidates")
            )
            if picks_changed:
                changed_rows.append(row)
            else:
                unchanged_rows.append(row)

        # Paired comparisons answer the causal diagnostic question more directly:
        # compare baseline and fallback on the exact same subset of races.
        base_active, base_inactive, base_changed, base_unchanged = [], [], [], []
        for row in by_variant["baseline"]:
            race_key = (row["date"], row["stadium_number"], row["race_number"])
            fallback_row = next(
                item for item in fallback_rows
                if (item["date"], item["stadium_number"], item["race_number"]) == race_key
            )
            is_active = int(fallback_row.get("metrics_used") or 0) > int(row.get("metrics_used") or 0)
            picks_changed = (
                fallback_row.get("main_candidates") != row.get("main_candidates")
                or fallback_row.get("backup_candidates") != row.get("backup_candidates")
            )
            (base_active if is_active else base_inactive).append(row)
            (base_changed if picks_changed else base_unchanged).append(row)

        activation_analysis = {
            "feature_active": summarize(active_rows),
            "feature_inactive": summarize(inactive_rows),
            "ticket_set_changed": summarize(changed_rows),
            "ticket_set_unchanged": summarize(unchanged_rows),
            "paired_comparison": {
                "feature_active": compare_subset(base_active, active_rows),
                "feature_inactive": compare_subset(base_inactive, inactive_rows),
                "ticket_set_changed": compare_subset(base_changed, changed_rows),
                "ticket_set_unchanged": compare_subset(base_unchanged, unchanged_rows),
            },
            "counts": {
                "active": len(active_rows),
                "inactive": len(inactive_rows),
                "changed": len(changed_rows),
                "unchanged": len(unchanged_rows),
            },
        }

        base_roi = metrics["baseline"]["assumed_roi_percent"]
        full_roi = metrics["full_second_gen"]["assumed_roi_percent"]
        best_single = max(
            ["snapshot_start_only", "course_top2_only", "recent_finish_only",
             "course_avg_st_only", "course_st_consistency_only",
             "st_consistency_fallback_only"],
            key=lambda v: metrics[v]["assumed_roi_percent"],
        )
        venue_diagnostic = None
        if kind == "venue":
            changed_comparison = activation_analysis["paired_comparison"]["ticket_set_changed"]
            changed_delta = changed_comparison["delta_fallback_minus_baseline"]
            changed_n = changed_comparison["paired_races"]
            settled_n = changed_comparison["baseline"]["payout_matched_races"]
            if changed_n < 30 or settled_n < 30:
                assessment = "sample_insufficient"
            elif changed_delta["assumed_roi_percent"] >= 5 and changed_delta["six_ticket_hit_rate_percent"] >= 0:
                assessment = "provisional_positive"
            elif changed_delta["assumed_roi_percent"] <= -5 or changed_delta["six_ticket_hit_rate_percent"] < 0:
                assessment = "provisional_negative"
            else:
                assessment = "mixed_or_small_effect"
            venue_diagnostic = {
                "changed_ticket_races": changed_n,
                "payout_matched_changed_races": settled_n,
                "roi_delta_points": changed_delta["assumed_roi_percent"],
                "hit_rate_delta_points": changed_delta["six_ticket_hit_rate_percent"],
                "assumed_profit_delta_yen": changed_delta["assumed_profit_yen"],
                "assessment": assessment,
                "rule": "exploratory only: >=30 changed races and >=30 settled; positive requires ROI delta >=5 points and hit-rate delta >=0; negative if ROI delta <=-5 points or hit-rate delta <0",
            }

        output["groups"][f"{kind}:{key}"] = {
            "group_type": kind,
            "group_key": key,
            "paired_races": len(race_sets[VARIANTS[0]]),
            "interpretation_eligible": (
                kind != "venue" or len(race_sets[VARIANTS[0]]) >= 30
            ),
            "best_single_feature_by_roi": best_single,
            "full_vs_baseline_roi_delta_points": round(full_roi - base_roi, 2),
            "variants": metrics,
            "st_consistency_fallback_activation_analysis": activation_analysis,
            **({"st_fallback_venue_diagnostic": venue_diagnostic} if venue_diagnostic is not None else {}),
        }

    venue_diagnostics = [
        {"stadium_number": group["group_key"], **group["st_fallback_venue_diagnostic"]}
        for group in output["groups"].values()
        if group["group_type"] == "venue"
    ]
    output["st_fallback_venue_diagnostics"] = {
        "method": "paired comparison on races where the six-ticket set changed",
        "assessment_counts": {
            label: sum(item["assessment"] == label for item in venue_diagnostics)
            for label in ["provisional_positive", "provisional_negative", "mixed_or_small_effect", "sample_insufficient"]
        },
        "venues": sorted(
            venue_diagnostics,
            key=lambda item: (item["assessment"] != "provisional_positive", -item["roi_delta_points"], item["stadium_number"]),
        ),
        "caveat": "会場別の探索的診断。20レース以上でも少数期間の結果であり、本番採用や会場別設定の固定には使わない。",
    }

    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Segment analysis complete: {len(output['groups'])} groups")


if __name__ == "__main__":
    main()
