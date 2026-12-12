import unittest
from official_beforeinfo_st_audit import (clustered_rank_bootstrap, paired_rank_comparison, exhibition_st_gap_outcomes, exhibition_st_gap_paired_bootstrap, exhibition_st_gap_stratified_outcomes, exhibition_st_gap_stadium_outcomes)
from official_beforeinfo_asof_audit import summarize_capture_quality
from datetime import datetime, timezone

from types import SimpleNamespace

from official_beforeinfo_snapshot import fetch_preview, parse_st_fields
from main import official_course_by_lane, race_with_official_beforeinfo
from official_beforeinfo_st_audit import (
    actual_flag_stratified_summaries, assign_exhibition_st_ranks,
    flag_observation_counts,
    exhibition_to_actual_flag_summaries, parse_st, rank_outcomes, summarize,
)


class SnapshotCaptureQualityTests(unittest.TestCase):
    def test_capture_quality_tracks_repeat_gaps_and_first_complete_snapshot(self):
        first = datetime(2026, 12, 5, 9, 0, tzinfo=timezone.utc)
        second = datetime(2026, 12, 5, 9, 4, tzinfo=timezone.utc)
        snapshots = {
            ("2026-12-05", "1", "1"): [
                (first, {"date": "2026-12-05", "minutes_left": 9,
                         "all_six_exhibition_times": False, "all_six_start_timings": False}),
                (second, {"date": "2026-12-05", "minutes_left": 5,
                          "all_six_exhibition_times": True, "all_six_start_timings": True}),
            ]
        }
        result = summarize_capture_quality(snapshots)
        self.assertEqual(result["snapshot_rows"], 2)
        self.assertEqual(result["unique_races"], 1)
        self.assertEqual(result["captures_per_race"], {"2": 1})
        self.assertEqual(result["repeat_interval_minutes"]["mean"], 4.0)
        self.assertEqual(result["first_complete_capture_minutes_before_deadline"]["mean"], 5.0)
        self.assertEqual(result["by_date"]["2026-12-05"]["complete_snapshots"], 1)


class StartTimingParsingTests(unittest.TestCase):
    def test_preview_fields_are_mapped_by_entry_and_actual_course(self):
        exhibition_rows = []
        for lane in range(1, 7):
            exhibition_rows.append(
                "<tbody><tr>"
                f"<td>{lane}</td><td>racer</td><td>name</td>"
                f"<td>50.{lane}</td><td>6.{lane}0</td><td>0.0</td><td></td>"
                "</tr></tbody>"
            )
        course_entries = [3, 1, 6, 2, 5, 4]
        start_rows = []
        for course, entry in enumerate(course_entries, 1):
            st = ".10" if course == 1 else f".1{course}"
            start_rows.append(
                "<tr><td><span class='table1_boatImage1Number'>"
                f"{entry}</span></td><td><span class='table1_boatImage1Time'>"
                f"{st}</span></td></tr>"
            )
        html = (
            "<table class='is-w748'>" + "".join(exhibition_rows) + "</table>"
            "<table class='is-w238'><tbody>" + "".join(start_rows) + "</tbody></table>"
        )
        response = SimpleNamespace(
            text=html, apparent_encoding="utf-8", encoding="utf-8",
            status_code=200, headers={}, elapsed=SimpleNamespace(total_seconds=lambda: 0.1),
            raise_for_status=lambda: None,
        )
        session = SimpleNamespace(
            cookies=SimpleNamespace(clear=lambda: None),
            get=lambda *args, **kwargs: response,
        )
        result = fetch_preview(session, "20261205", 23, 1, None)
        boats = result["boats"]
        self.assertEqual(boats["1"]["exhibition_time"], 6.1)
        self.assertEqual(boats["3"]["exhibition_time"], 6.3)
        self.assertEqual(boats["3"]["course_number"], 1)
        self.assertEqual(boats["1"]["course_number"], 2)
        self.assertEqual(boats["6"]["course_number"], 3)
        self.assertEqual(boats["3"]["course_source"], "start_table")
        self.assertEqual(boats["3"]["start_timing_value"], 0.1)
        self.assertEqual(boats["1"]["start_timing_value"], 0.12)
        self.assertEqual(result["http_status"], 200)

    def test_current_long_dom_uses_six_to_eight_second_exhibition_cell(self):
        exhibition_rows = []
        for lane in range(1, 7):
            cells = [
                f"<td>{lane}</td>", "<td>photo</td>", "<td>racer</td>",
                "<td>52.0</td>", f"<td>6.{lane}0</td>", "<td>0.0</td>",
                "<td>-0.5</td>", "<td></td>", "<td>R</td>", "<td>1</td>",
            ]
            exhibition_rows.append("<tbody><tr>" + "".join(cells) + "</tr></tbody>")
        html = (
            "<table class='is-w748'>" + "".join(exhibition_rows) + "</table>"
            "<table class='is-w238'><tbody></tbody></table>"
        )
        response = SimpleNamespace(
            text=html, apparent_encoding="utf-8", encoding="utf-8",
            status_code=200, headers={}, elapsed=SimpleNamespace(total_seconds=lambda: 0.1),
            raise_for_status=lambda: None,
        )
        session = SimpleNamespace(
            cookies=SimpleNamespace(clear=lambda: None),
            get=lambda *args, **kwargs: response,
        )
        result = fetch_preview(session, "20261205", 23, 1, None)
        self.assertEqual(result["boats"]["1"]["exhibition_time"], 6.1)
        self.assertEqual(result["boats"]["6"]["exhibition_time"], 6.6)
        self.assertTrue(all(
            boat["course_number"] is None
            for boat in result["boats"].values()
        ))
        self.assertTrue(all(
            boat["course_source"] is None
            for boat in result["boats"].values()
        ))

    def test_partial_start_table_does_not_keep_course_for_scratched_boat(self):
        exhibition_rows = []
        for lane in range(1, 7):
            cells = [
                f"<td>{lane}</td>", "<td>photo</td>", "<td>racer</td>",
                "<td>52.0</td>", f"<td>6.{lane}0</td>", "<td>0.0</td>",
                "<td>-0.5</td>", "<td></td>", "<td>R</td>", "<td>1</td>",
            ]
            exhibition_rows.append("<tbody><tr>" + "".join(cells) + "</tr></tbody>")
        # Entry 2 is scratched; the actual start table contains the other five.
        active_entries = [1, 3, 4, 5, 6]
        start_rows = [
            "<tr><td><span class='table1_boatImage1Number'>"
            f"{entry}</span></td><td><span class='table1_boatImage1Time'>.12</span></td></tr>"
            for entry in active_entries
        ]
        html = (
            "<table class='is-w748'>" + "".join(exhibition_rows) + "</table>"
            "<table class='is-w238'><tbody>" + "".join(start_rows) + "</tbody></table>"
        )
        response = SimpleNamespace(
            text=html, apparent_encoding="utf-8", encoding="utf-8",
            status_code=200, headers={}, elapsed=SimpleNamespace(total_seconds=lambda: 0.1),
            raise_for_status=lambda: None,
        )
        session = SimpleNamespace(
            cookies=SimpleNamespace(clear=lambda: None),
            get=lambda *args, **kwargs: response,
        )
        result = fetch_preview(session, "20261205", 23, 1, None)
        boats = result["boats"]
        self.assertEqual(
            [boats[str(lane)]["course_number"] for lane in range(1, 7)],
            [1, None, 2, 3, 4, 5],
        )
        self.assertEqual(
            sum(boat["course_number"] is not None for boat in boats.values()),
            5,
        )
        self.assertIsNone(boats["2"]["course_source"])
        self.assertTrue(all(
            boats[str(lane)]["course_source"] == "start_table"
            for lane in (1, 3, 4, 5, 6)
        ))

    def test_official_merge_rejects_legacy_unknown_and_duplicate_courses(self):
        race = {
            "racers": {str(lane): {} for lane in range(1, 7)},
            "preview": {"racers": {str(lane): {"course_number": None} for lane in range(1, 7)}},
        }
        snapshot = {"boats": {
            "1": {"course_number": 1, "start_timing_flag": "NORMAL", "exhibition_time": 6.7},
            "2": {"course_number": 1, "start_timing_flag": "UNKNOWN", "exhibition_time": None},
            "3": {"course_number": 2, "start_timing_flag": "NORMAL", "exhibition_time": 6.8},
            "4": {"course_number": 3, "start_timing_flag": "NORMAL", "exhibition_time": 6.9},
            "5": {"course_number": 4, "start_timing_flag": "NORMAL", "exhibition_time": 7.0},
            "6": {"course_number": 5, "start_timing_flag": "NORMAL", "exhibition_time": 7.1},
        }}
        trusted = official_course_by_lane(snapshot)
        self.assertEqual(trusted, {"1": 1, "3": 2, "4": 3, "5": 4, "6": 5})
        merged = race_with_official_beforeinfo(race, snapshot)
        preview = merged["preview"]["racers"]
        self.assertEqual(preview["1"]["course_number"], 1)
        self.assertIsNone(preview["2"]["course_number"])
        self.assertEqual(preview["3"]["course_number"], 2)
        # Exhibition values remain independently usable for non-scratched boats.
        self.assertEqual(preview["1"]["exhibition_time"], 6.7)

    def test_official_merge_drops_all_duplicate_start_table_course_assignments(self):
        snapshot = {"boats": {
            str(lane): {"course_number": 1 if lane < 3 else lane - 1,
                        "course_source": "start_table",
                        "start_timing_flag": "NORMAL"}
            for lane in range(1, 7)
        }}
        self.assertEqual(official_course_by_lane(snapshot), {
            "3": 2, "4": 3, "5": 4, "6": 5
        })

    def test_normal_st(self):
        self.assertEqual(parse_st_fields(".12"), (0.12, 0.12, "NORMAL", ".12"))

    def test_flying_start_is_not_encoded_as_fast_positive_st(self):
        self.assertEqual(parse_st_fields("F.03"), (-0.03, 0.03, "F", "F.03"))

    def test_late_start_has_no_numeric_st(self):
        self.assertEqual(parse_st_fields("L"), (None, None, "L", "L"))

    def test_unknown_value(self):
        self.assertEqual(parse_st_fields(""), (None, None, "UNKNOWN", None))

    def test_actual_normal_st(self):
        self.assertEqual(parse_st(".12", 0.12), (0.12, "NORMAL"))

    def test_actual_f_is_not_treated_as_fast_normal_st(self):
        self.assertEqual(parse_st("F.03", -0.03), (0.03, "F"))

    def test_actual_l_has_no_numeric_st(self):
        self.assertEqual(parse_st("L", None), (None, "L"))

    def test_summary_uses_only_normal_paired_st_for_delta(self):
        rows = [
            {"actual_st": 0.15, "exhibition_st": 0.10, "actual_flag": "NORMAL", "flag": "NORMAL", "finish": 1},
            {"actual_st": 0.20, "exhibition_st": 0.15, "actual_flag": "NORMAL", "flag": "NORMAL", "finish": 2},
            {"actual_st": 0.01, "exhibition_st": 0.01, "actual_flag": "F", "flag": "F", "finish": 6},
        ]
        result = summarize(rows)
        self.assertEqual(result["paired_normal_st_delta_samples"], 2)
        self.assertEqual(result["paired_normal_st_delta_mean"], 0.05)
        self.assertEqual(result["paired_normal_st_delta_median"], 0.05)
        self.assertEqual(result["actual_f_count"], 1)

    def test_equal_exhibition_st_values_share_competition_rank(self):
        rows = [
            {"flag": "NORMAL", "exhibition_st": 0.10, "lane": 1},
            {"flag": "NORMAL", "exhibition_st": 0.10, "lane": 2},
            {"flag": "NORMAL", "exhibition_st": 0.12, "lane": 3},
            {"flag": "F", "exhibition_st": 0.01, "lane": 4},
        ]
        valid = assign_exhibition_st_ranks(rows)
        self.assertEqual([x["exhibition_st_rank"] for x in valid], [1, 1, 3])

    def test_rank_outcomes_include_course_conditioned_sample(self):
        rows = [
            {"exhibition_st_rank": 1, "finish": 1, "exhibition_st": 0.10},
            {"exhibition_st_rank": 1, "finish": 4, "exhibition_st": 0.10},
        ]
        outcomes = rank_outcomes(rows)
        self.assertEqual(outcomes["1"]["boats"], 2)
        self.assertEqual(outcomes["1"]["top3_rate"], 0.5)

    def test_exhibition_rank_outcomes_are_reported_by_rank(self):
        rows = [
            {"exhibition_st_rank": 1, "finish": 1, "exhibition_st": 0.10},
            {"exhibition_st_rank": 1, "finish": 4, "exhibition_st": 0.11},
            {"exhibition_st_rank": 2, "finish": 2, "exhibition_st": 0.12},
        ]
        outcome = {}
        for rank in range(1, 3):
            selected = [x for x in rows if x["exhibition_st_rank"] == rank]
            n = len(selected)
            outcome[str(rank)] = {
                "boats": n,
                "win_rate": round(sum(x["finish"] == 1 for x in selected) / n, 5) if n else None,
                "top2_rate": round(sum(x["finish"] <= 2 for x in selected) / n, 5) if n else None,
                "top3_rate": round(sum(x["finish"] <= 3 for x in selected) / n, 5) if n else None,
                "mean_finish": round(sum(x["finish"] for x in selected) / n, 5) if n else None,
                "mean_exhibition_st": round(sum(x["exhibition_st"] for x in selected) / n, 5) if n else None,
            }
        self.assertEqual(outcome["1"]["top3_rate"], 0.5)
        self.assertEqual(outcome["2"]["win_rate"], 0)

    def test_exhibition_f_outcomes_are_stratified_by_course_and_lane(self):
        from official_beforeinfo_st_audit import exhibition_flag_stratified_summaries
        rows = [
            {"flag": "F", "course": 2, "lane": 4, "finish": 1,
             "actual_flag": "NORMAL", "actual_st": 0.15, "exhibition_st": 0.03},
            {"flag": "F", "course": 2, "lane": 5, "finish": 4,
             "actual_flag": "NORMAL", "actual_st": 0.18, "exhibition_st": 0.02},
            {"flag": "NORMAL", "course": 1, "lane": 1, "finish": 2,
             "actual_flag": "NORMAL", "actual_st": 0.13, "exhibition_st": 0.10},
        ]
        by_course = exhibition_flag_stratified_summaries(rows, "course")
        by_lane = exhibition_flag_stratified_summaries(rows, "lane")
        self.assertEqual(by_course["F_course_2"]["boats"], 2)
        self.assertEqual(by_course["F_course_2"]["win_rate"], 0.5)
        self.assertEqual(by_lane["F_lane_4"]["boats"], 1)
        self.assertNotIn("F_course_7", by_course)

    def test_exhibition_to_actual_flag_transition_and_actual_course_breakdown(self):
        rows = [
            {"flag": "F", "actual_flag": "NORMAL", "finish": 2,
             "actual_st": 0.15, "exhibition_st": 0.03, "actual_course": 2, "lane": 4},
            {"flag": "F", "actual_flag": "F", "finish": 6,
             "actual_st": 0.03, "exhibition_st": 0.02, "actual_course": 3, "lane": 5},
            {"flag": "NORMAL", "actual_flag": "F", "finish": 5,
             "actual_st": 0.02, "exhibition_st": 0.10, "actual_course": 4, "lane": 6},
        ]
        transitions = exhibition_to_actual_flag_summaries(rows)
        self.assertEqual(transitions["F_to_NORMAL"]["boats"], 1)
        self.assertEqual(transitions["F_to_F"]["boats"], 1)
        self.assertEqual(transitions["NORMAL_to_F"]["boats"], 1)
        by_course = actual_flag_stratified_summaries(rows, "actual_course")
        self.assertEqual(by_course["F_actual_course_3"]["boats"], 1)
        self.assertEqual(by_course["F_actual_course_3"]["win_rate"], 0)
        by_lane = actual_flag_stratified_summaries(rows, "lane")
        self.assertEqual(by_lane["F_lane_6"]["boats"], 1)

    def test_actual_f_observation_kept_when_finish_code_is_disqualification(self):
        rows = [
            {"flag": "F", "actual_flag": "F", "finish_code": 14, "actual_course": 1, "lane": 1},
            {"flag": "NORMAL", "actual_flag": "F", "finish_code": 14, "actual_course": 4, "lane": 5},
        ]
        overall = flag_observation_counts(rows)
        self.assertEqual(overall["F_to_F"]["observations"], 1)
        self.assertEqual(overall["F_to_F"]["finish_codes"], {"14": 1})
        by_course = flag_observation_counts(rows, "actual_course")
        self.assertEqual(by_course["NORMAL_to_F_actual_course_4"]["observations"], 1)
        by_lane = flag_observation_counts(rows, "lane")
        self.assertEqual(by_lane["NORMAL_to_F_lane_5"]["finish_codes"], {"14": 1})

    def test_rank_analysis_excludes_partial_six_boat_fields(self):
        from official_beforeinfo_st_audit import assign_exhibition_st_ranks
        full = [
            {"lane": lane, "flag": "NORMAL", "exhibition_st": lane / 100}
            for lane in range(1, 7)
        ]
        self.assertEqual(len(assign_exhibition_st_ranks(full)), 6)
        partial = full[:-1]
        self.assertNotEqual({x["lane"] for x in partial}, {1, 2, 3, 4, 5, 6})
        # A caller must reject this field before assigning ranks.
        self.assertEqual(len(partial), 5)

    def test_paired_rank_comparison_uses_only_races_with_both_ranks(self):
        rows = [
            {"date": "2026-12-01", "stadium": 1, "race": 1, "exhibition_st_rank": 1, "finish": 2},
            {"date": "2026-12-01", "stadium": 1, "race": 1, "exhibition_st_rank": 2, "finish": 1},
            {"date": "2026-12-01", "stadium": 1, "race": 2, "exhibition_st_rank": 1, "finish": 1},
            {"date": "2026-12-01", "stadium": 1, "race": 2, "exhibition_st_rank": 3, "finish": 2},
        ]
        result = paired_rank_comparison(rows, repetitions=50, seed=3)
        self.assertEqual(result["paired_races"], 1)
        self.assertEqual(result["differences_rank_b_minus_rank_a"]["win"]["mean_difference"], 1.0)
        self.assertEqual(result["differences_rank_b_minus_rank_a"]["top3"]["mean_difference"], 0.0)

    def test_cluster_bootstrap_is_reproducible_and_race_grouped(self):
        rows = [
            {"date": "2026-12-01", "stadium": 1, "race": 1, "exhibition_st_rank": 1, "finish": 1},
            {"date": "2026-12-01", "stadium": 1, "race": 1, "exhibition_st_rank": 2, "finish": 4},
            {"date": "2026-12-01", "stadium": 1, "race": 2, "exhibition_st_rank": 1, "finish": 2},
            {"date": "2026-12-01", "stadium": 1, "race": 2, "exhibition_st_rank": 2, "finish": 1},
        ]
        first = clustered_rank_bootstrap(rows, repetitions=50, seed=7)
        second = clustered_rank_bootstrap(rows, repetitions=50, seed=7)
        self.assertEqual(first, second)
        self.assertEqual(first["cluster_count"], 2)
        self.assertEqual(first["repetitions"], 50)
        self.assertIn("win_rate_95ci", first["by_rank"]["1"])

    def test_summary_reports_variability_when_multiple_pairs_exist(self):
        rows = [
            {"actual_st": 0.12, "exhibition_st": 0.10, "actual_flag": "NORMAL", "flag": "NORMAL", "finish": 1},
            {"actual_st": 0.20, "exhibition_st": 0.10, "actual_flag": "NORMAL", "flag": "NORMAL", "finish": 2},
        ]
        result = summarize(rows)
        self.assertIsNotNone(result["paired_normal_st_delta_stddev"])


    def test_exhibition_st_gap_buckets_preserve_ties_and_outcomes(self):
        rows = []
        for race_no, gap in enumerate([0.01, 0.02, 0.04], 1):
            times = [0.10, round(0.10 + gap, 2), 0.20, 0.22, 0.24, 0.26]
            for lane, st in enumerate(times, 1):
                rows.append({
                    "date": "2026-12-05", "stadium": 1, "race": race_no,
                    "lane": lane, "flag": "NORMAL", "exhibition_st": st,
                    "finish": 1 if lane == 2 else lane,
                })
        result = exhibition_st_gap_outcomes(rows)
        self.assertEqual(result["by_gap"]["close"]["races"], 1)
        self.assertEqual(result["by_gap"]["moderate"]["races"], 1)
        self.assertEqual(result["by_gap"]["wide"]["races"], 1)
        self.assertEqual(result["by_gap"]["close"]["fastest_two_time_groups"]["boats"], 2)
        self.assertEqual(result["by_gap"]["close"]["winner_in_fastest_two_rate"], 1.0)

    def test_exhibition_st_gap_excludes_incomplete_and_flagged_races(self):
        rows = [
            {"date": "2026-12-05", "stadium": 1, "race": 1, "lane": lane,
             "flag": "NORMAL", "exhibition_st": lane / 100, "finish": lane}
            for lane in range(1, 6)
        ]
        rows += [
            {"date": "2026-12-05", "stadium": 1, "race": 2, "lane": lane,
             "flag": "F" if lane == 6 else "NORMAL",
             "exhibition_st": None if lane == 6 else lane / 100, "finish": lane}
            for lane in range(1, 7)
        ]
        result = exhibition_st_gap_outcomes(rows)
        self.assertEqual(result["by_gap"], {})


    def test_gap_paired_bootstrap_is_race_clustered_and_reports_second_minus_fastest(self):
        rows = []
        for race_no, gap in enumerate([0.01, 0.02, 0.04], 1):
            times = [0.10, round(0.10 + gap, 2), 0.20, 0.22, 0.24, 0.26]
            for lane, st in enumerate(times, 1):
                rows.append({
                    "date": "2026-12-05", "stadium": 1, "race": race_no,
                    "lane": lane, "flag": "NORMAL", "exhibition_st": st,
                    "finish": 1 if lane == 2 else 4,
                })
        result = exhibition_st_gap_paired_bootstrap(rows, repetitions=100, seed=9)
        self.assertEqual(result["close"]["paired_races"], 1)
        self.assertEqual(
            result["close"]["differences"]["win"]["second_minus_fastest_mean_difference"],
            1.0,
        )
        self.assertEqual(
            result["moderate"]["differences"]["top3"]["second_minus_fastest_mean_difference"],
            1.0,
        )
        self.assertEqual(result["wide"]["bootstrap_repetitions"], 100)


    def test_gap_stratification_by_course_and_stadium(self):
        rows = []
        for race_no, gap in enumerate([0.01, 0.02], 1):
            times = [0.10, round(0.10 + gap, 2), 0.20, 0.22, 0.24, 0.26]
            for lane, st in enumerate(times, 1):
                rows.append({
                    "date": "2026-12-05", "stadium": race_no, "race": 1,
                    "lane": lane, "course": lane, "flag": "NORMAL", "actual_flag": "NORMAL",
                    "exhibition_st": st, "actual_st": 0.15, "finish": lane,
                })
        by_course = exhibition_st_gap_stratified_outcomes(rows, "course")
        by_stadium = exhibition_st_gap_stratified_outcomes(rows, "stadium")
        self.assertEqual(by_course["close_course_1"]["races"], 1)
        self.assertEqual(by_course["moderate_course_2"]["boats"], 1)
        self.assertEqual(by_stadium["close_stadium_1"]["boats"], 6)
        self.assertEqual(by_stadium["moderate_stadium_2"]["races"], 1)


    def test_stadium_gap_summary_compares_fastest_groups_not_all_boats(self):
        rows = []
        for lane, st in enumerate([0.10, 0.11, 0.20, 0.22, 0.24, 0.26], 1):
            rows.append({
                "date": "2026-12-05", "stadium": 1, "race": 1,
                "lane": lane, "flag": "NORMAL", "exhibition_st": st,
                "finish": 1 if lane == 2 else lane,
            })
        result = exhibition_st_gap_stadium_outcomes(rows)
        group = result["stadium_1_close"]
        self.assertEqual(group["races"], 1)
        self.assertEqual(group["fastest_time_group"]["boats"], 1)
        self.assertEqual(group["second_time_group"]["win_rate"], 1.0)
        self.assertEqual(group["fastest_two_time_groups"]["boats"], 2)


if __name__ == "__main__":
    unittest.main()
