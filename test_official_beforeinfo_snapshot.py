import unittest

from official_beforeinfo_snapshot import parse_st_fields
from official_beforeinfo_st_audit import parse_st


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


if __name__ == "__main__":
    unittest.main()
