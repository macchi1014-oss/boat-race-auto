# Regression coverage for the time-safe frozen-baseline selector.
import unittest
from datetime import datetime, timedelta, timezone

from official_beforeinfo_late_shadow import baseline_model_race, latest_rows_by_source, select_time_safe_baseline_pair

JST = timezone(timedelta(hours=9))


def stamp(hour, minute):
    return datetime(2027, 1, 1, hour, minute, tzinfo=JST)


def official_snapshot(minutes_left=10, flag="NORMAL", exhibition_time=6.95):
    return {
        "minutes_left": minutes_left,
        "boats": {
            str(lane): {
                "start_timing_flag": flag,
                "start_timing_value": 0.12,
                "course_number": lane,
                "exhibition_time": exhibition_time,
            }
            for lane in range(1, 7)
        },
    }


class TimeSafeBaselineSelectionTests(unittest.TestCase):
    def test_legacy_rows_do_not_replace_current_policy_headline(self):
        current = {
            "date": "2027-01-01", "stadium_number": "1", "race_number": "1",
            "baseline_source": "race_snapshot", "snapshot_at": "2027-01-01T08:05:00+09:00",
        }
        legacy = {
            "date": "2027-01-01", "stadium_number": "1", "race_number": "1",
            "baseline_source": "", "snapshot_at": "2027-01-01T08:10:00+09:00",
        }

        cohorts = latest_rows_by_source([current, legacy])

        self.assertEqual(cohorts["current_policy"], [current])
        self.assertEqual(cohorts["legacy_unclassified"], [legacy])

    def test_frozen_snapshot_inputs_keep_their_preview(self):
        racers = {str(lane): {"national_win_rate": 5.0} for lane in range(1, 7)}
        source = {"racers": racers, "preview": {"course_known": "as-of-baseline"}}

        model_race = baseline_model_race(source, {}, ("2027-01-01", "1", "1"))

        self.assertEqual(model_race["racers"], racers)
        self.assertEqual(model_race["preview"], {"course_known": "as-of-baseline"})

    def test_csv_fallback_does_not_use_current_preview(self):
        racers = {str(lane): {"national_win_rate": 5.0} for lane in range(1, 7)}
        current_race = {"racers": racers, "preview": {"course_known": "later-preview"}}

        model_race = baseline_model_race(None, {("2027-01-01", "1", "1"): current_race},
                                         ("2027-01-01", "1", "1"))

        self.assertEqual(model_race["racers"], racers)
        self.assertEqual(model_race["preview"], {})

    def test_uses_latest_frozen_baseline_with_a_later_complete_snapshot(self):
        baseline_1 = {"main_candidates": "1-2-3;1-3-2;2-1-3"}
        baseline_2 = {"main_candidates": "2-1-3;2-3-1;1-2-3"}
        rows = [
            (stamp(8, 0), baseline_1, {"id": "early"}),
            (stamp(8, 2), baseline_2, {"id": "latest"}),
        ]
        official = [
            (stamp(8, 1), {**official_snapshot(), "id": "before-latest"}),
            (stamp(8, 3), {**official_snapshot(), "id": "after-latest"}),
        ]

        selected = select_time_safe_baseline_pair(rows, official, stamp(8, 30))

        self.assertIsNotNone(selected)
        self.assertEqual(selected[0], stamp(8, 2))
        self.assertEqual(selected[2]["id"], "latest")
        self.assertEqual(selected[3], stamp(8, 3))
        self.assertEqual(selected[4]["id"], "after-latest")

    def test_uses_each_frozen_rows_own_deadline(self):
        early = {"main_candidates": "1-2-3;1-3-2;2-1-3"}
        late = {"main_candidates": "2-1-3;2-3-1;1-2-3"}
        rows = [
            (stamp(8, 0), early, {"id": "early", "closed_at": "2027-01-01T08:10:00+09:00"}),
            (stamp(8, 5), late, {"id": "late", "closed_at": "2027-01-01T08:30:00+09:00"}),
        ]
        official = [(stamp(8, 15), {**official_snapshot(), "id": "after-early-deadline"})]

        selected = select_time_safe_baseline_pair(rows, official, None)

        self.assertIsNotNone(selected)
        self.assertEqual(selected[0], stamp(8, 5))
        self.assertEqual(selected[2]["id"], "late")
        self.assertEqual(selected[3], stamp(8, 15))

    def test_skips_incomplete_official_snapshot_and_uses_first_complete_after_baseline(self):
        baseline = {"main_candidates": "1-2-3;1-3-2;2-1-3"}
        rows = [(stamp(8, 0), baseline, {"id": "baseline"})]
        official = [
            (stamp(8, 1), {**official_snapshot(flag="F"), "id": "incomplete"}),
            (stamp(8, 2), {**official_snapshot(), "id": "complete"}),
            (stamp(8, 3), {**official_snapshot(), "id": "later"}),
        ]

        selected = select_time_safe_baseline_pair(rows, official, stamp(8, 30))

        self.assertEqual(selected[3], stamp(8, 2))
        self.assertEqual(selected[4]["id"], "complete")

    def test_rejects_snapshot_with_missing_course_even_if_st_and_exhibition_exist(self):
        baseline = {"main_candidates": "1-2-3;1-3-2;2-1-3"}
        rows = [(stamp(8, 0), baseline, {"id": "baseline"})]
        incomplete = official_snapshot()
        incomplete["boats"]["4"]["course_number"] = None
        official = [(stamp(8, 2), incomplete)]

        selected = select_time_safe_baseline_pair(rows, official, stamp(8, 30))

        self.assertIsNone(selected)

    def test_rejects_pre_prediction_post_deadline_and_too_late_snapshots(self):
        baseline = {"main_candidates": "1-2-3;1-3-2;2-1-3"}
        rows = [(stamp(8, 10), baseline, {"id": "baseline"})]
        official = [
            (stamp(8, 9), {**official_snapshot(), "id": "pre-prediction"}),
            (stamp(8, 20), {**official_snapshot(minutes_left=1.5), "id": "under-two-minutes"}),
            (stamp(8, 30), {**official_snapshot(), "id": "at-deadline"}),
        ]

        selected = select_time_safe_baseline_pair(rows, official, stamp(8, 30))

        self.assertIsNone(selected)


if __name__ == "__main__":
    unittest.main()
