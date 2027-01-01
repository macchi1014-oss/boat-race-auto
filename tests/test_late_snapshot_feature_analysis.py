import unittest

from late_snapshot_feature_analysis import extract_features, ticket_coverage, quantile, summarize_candidate_hypothesis


class LateSnapshotFeatureTests(unittest.TestCase):
    def test_extracts_course_mismatch_st_and_exhibition_spreads(self):
        baseline = {
            "preview": {
                "racers": {
                    str(lane): {"course_number": None, "start_timing": None, "exhibition_time": None}
                    for lane in range(1, 7)
                }
            }
        }
        official = {
            "boats": {
                "1": {"entry_number": 1, "course_number": 1, "start_timing_value": 0.10, "exhibition_time": 6.80},
                "2": {"entry_number": 2, "course_number": 3, "start_timing_value": 0.20, "exhibition_time": 6.70},
                "3": {"entry_number": 3, "course_number": 2, "start_timing_value": 0.15, "exhibition_time": 6.75},
                "4": {"entry_number": 4, "course_number": 4, "start_timing_value": 0.30, "exhibition_time": 6.90},
                "5": {"entry_number": 5, "course_number": 5, "start_timing_value": 0.25, "exhibition_time": 6.85},
                "6": {"entry_number": 6, "course_number": 6, "start_timing_value": 0.35, "exhibition_time": 6.95},
            }
        }
        features = extract_features(baseline, official)
        self.assertEqual(features["baseline_course_known_count"], 0)
        self.assertEqual(features["entry_course_mismatch_count"], 2)
        self.assertEqual(features["entry_course_shift_abs_sum"], 2)
        self.assertAlmostEqual(features["st_spread"], 0.25)
        self.assertAlmostEqual(features["exhibition_spread"], 0.25)
        self.assertEqual(features["st_best_lane"], "1")
        self.assertEqual(features["exhibition_best_lane"], "2")
        self.assertEqual(features["st_best_inside"], 1)

    def test_ticket_coverage_respects_position(self):
        picks = ["1-2-3", "4-5-6"]
        self.assertEqual(ticket_coverage(picks, "4"), 1)
        self.assertEqual(ticket_coverage(picks, "4", 0), 1)
        self.assertEqual(ticket_coverage(picks, "4", 1), 0)
        self.assertIsNone(ticket_coverage(picks, None))

    def test_candidate_hypothesis_uses_course_shift_and_exhibition_conflict_gate(self):
        rows = [{
            "date": "2026-12-04",
            "entry_course_mismatch_count": 2,
            "exhibition_best_lane": "5",
            "baseline_picks": "1-2-3;2-1-3;3-1-2;1-3-2;2-3-1;3-2-1",
            "baseline_hit": 0,
            "baseline_return": 0,
            "limited1_hit": 1,
            "limited1_return": 1200,
        }]
        result = summarize_candidate_hypothesis(rows)
        self.assertEqual(result["all"]["races"], 1)
        self.assertEqual(result["all"]["new_only_hits"], 1)
        self.assertEqual(result["all"]["return_delta_yen"], 1200)
        self.assertEqual(result["earlier_dates_through_2026_12_21"]["races"], 1)

    def test_quantile_interpolates(self):
        self.assertEqual(quantile([1, 2, 3, 4], 0.5), 2.5)


if __name__ == "__main__":
    unittest.main()
