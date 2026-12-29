import unittest
from entry_course_trifecta_shadow import (infer_course_distribution, infer_course_distributions_from_index, empty_history_index, add_history_row, norm_changed, vector_from_snapshot, snapshot_match_delta_minutes)

class EntryCourseTrifectaShadowTests(unittest.TestCase):
    def test_snapshot_match_accepts_only_pre_prediction_snapshot_within_window(self):
        self.assertEqual(snapshot_match_delta_minutes("2026-12-30T09:58:00", "2026-12-30T10:00:00"), 2.0)
        self.assertIsNone(snapshot_match_delta_minutes("2026-12-30T10:01:00", "2026-12-30T10:00:00"))
        self.assertIsNone(snapshot_match_delta_minutes("2026-12-30T09:54:59", "2026-12-30T10:00:00"))

    def test_conditional_distribution_excludes_entry(self):
        p = norm_changed([10, 0, 2, 0, 0, 0], 1)
        self.assertEqual(p[0], 0.0)
        self.assertAlmostEqual(sum(p), 1.0)

    def test_full_course_distribution_is_normalized(self):
        hist = [
            {"date":"2026-01-01","racer":"1000","venue":"1","entry":4,"course":3,"changed":1},
            {"date":"2026-01-02","racer":"1000","venue":"2","entry":4,"course":2,"changed":1},
            {"date":"2026-01-03","racer":"2000","venue":"1","entry":4,"course":4,"changed":0},
        ]
        p, change, n = infer_course_distribution(hist, "1000", "1", 4)
        self.assertAlmostEqual(sum(p), 1.0)
        self.assertTrue(0 <= change <= 1)
        self.assertEqual(p[3] > 0, True)
        self.assertEqual(n, 2)

    def test_ablation_distributions_are_normalized(self):
        index = empty_history_index()
        add_history_row(index, {"racer":"1000","venue":"1","entry":4,"course":3,"changed":1})
        add_history_row(index, {"racer":"1000","venue":"2","entry":4,"course":2,"changed":1})
        variants, _, _ = infer_course_distributions_from_index(index, "1000", "1", 4)
        self.assertEqual(set(variants), {"venue_only", "racer_change_only", "racer_destination_only", "candidate"})
        for probs in variants.values():
            self.assertAlmostEqual(sum(probs), 1.0)
            self.assertEqual(probs[3] > 0, True)

    def test_expected_course_vector(self):
        row = {"entry_number":"3","national_win_rate":"6","local_win_rate":"5",
               "motor_top_2_percent":"40","average_start_timing":"0.15",
               "exhibition_time":"6.8","age":"35"}
        p = [0, 0.25, 0.5, 0.25, 0, 0]
        v = vector_from_snapshot(row, p, True)
        self.assertEqual(len(v), 26)
        self.assertAlmostEqual(v[13], 0.25)
        self.assertAlmostEqual(v[14], 0.5)
        self.assertAlmostEqual(v[24], 0.0)

    def test_imputed_course_keeps_missing_indicator(self):
        row = {"entry_number":"3","national_win_rate":"6","local_win_rate":"5",
               "motor_top_2_percent":"40","average_start_timing":"0.15",
               "exhibition_time":"6.8","age":"35"}
        p = [0, 0.25, 0.5, 0.25, 0, 0]
        v = vector_from_snapshot(row, p, False)
        self.assertEqual(len(v), 26)
        self.assertAlmostEqual(sum(v[12:18]), 1.0)
        self.assertAlmostEqual(v[24], 0.0)
        self.assertAlmostEqual(v[25], 1.0)

def test_placeholder():
    return
