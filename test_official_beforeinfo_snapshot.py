import unittest

from official_beforeinfo_snapshot import parse_st_fields
from official_beforeinfo_st_audit import parse_st, summarize


class StartTimingParsingTests(unittest.TestCase):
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

    def test_summary_reports_variability_when_multiple_pairs_exist(self):
        rows = [
            {"actual_st": 0.12, "exhibition_st": 0.10, "actual_flag": "NORMAL", "flag": "NORMAL", "finish": 1},
            {"actual_st": 0.20, "exhibition_st": 0.10, "actual_flag": "NORMAL", "flag": "NORMAL", "finish": 2},
        ]
        result = summarize(rows)
        self.assertIsNotNone(result["paired_normal_st_delta_stddev"])


if __name__ == "__main__":
    unittest.main()
