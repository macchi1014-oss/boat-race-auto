import unittest

from racer_term_features import (
    development_features,
    latest_available_development,
    term_effective_date,
)


class RacerTermFeatureTests(unittest.TestCase):
    def setUp(self):
        self.old = {
            "racer_number": "1234",
            "to_term": "2026後期",
            "enough_samples": "True",
            "from_starts": "50",
            "to_starts": "60",
            "national_win_rate": "0.4",
            "top2_rate": "2.0",
            "top3_rate": "3.0",
            "average_st": "-0.01",
            "ability_index": "2.0",
            "grade_change": "1",
        }
        self.new = dict(self.old, to_term="2027前期", national_win_rate="1.2")

    def test_term_effective_dates(self):
        self.assertEqual(str(term_effective_date(self.old)), "2026-07-01")
        self.assertEqual(str(term_effective_date(self.new)), "2027-01-01")

    def test_future_term_is_not_used_before_effective_date(self):
        selected = latest_available_development(
            [self.old, self.new], "1234", "2026-12-31"
        )
        self.assertIs(selected, self.old)

    def test_new_term_becomes_available_on_effective_date(self):
        selected = latest_available_development(
            [self.old, self.new], "1234", "2027-01-01"
        )
        self.assertIs(selected, self.new)

    def test_insufficient_sample_is_excluded(self):
        row = dict(self.old, enough_samples="False")
        self.assertIsNone(latest_available_development([row], "1234", "2026-12-04"))

    def test_features_shrink_small_samples_and_invert_st_delta(self):
        row = dict(self.old, from_starts="20", to_starts="30")
        features = development_features(row)
        self.assertAlmostEqual(features["term_win_rate_change"], 0.2)
        self.assertAlmostEqual(features["term_st_improvement"], 0.005)
        self.assertAlmostEqual(features["term_grade_change"], 0.5)

    def test_course_specific_features_are_kept_separate(self):
        row = dict(
            self.old,
            from_starts="40",
            to_starts="40",
            course1_top2_delta="12.5",
            course1_top3_delta="8.0",
            course1_avg_st_delta="-0.02",
            course2_top2_delta="-4.0",
            course2_avg_st_delta="0.01",
        )
        features = development_features(row)
        self.assertEqual(features["course1_top2_change"], 12.5)
        self.assertEqual(features["course1_top3_change"], 8.0)
        self.assertEqual(features["course1_st_improvement"], 0.02)
        self.assertEqual(features["course2_top2_change"], -4.0)
        self.assertEqual(features["course2_st_improvement"], -0.01)
        self.assertNotIn("course3_top2_change", features)

    def test_missing_row_produces_no_features(self):
        self.assertEqual(development_features(None), {})


if __name__ == "__main__":
    unittest.main()
