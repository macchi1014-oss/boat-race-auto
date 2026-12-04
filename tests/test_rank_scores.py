import unittest

from main import rank_scores


class RankScoresTests(unittest.TestCase):
    def test_equal_values_receive_equal_points(self):
        boats = {
            "1": {"metric": 10},
            "2": {"metric": 10},
            "3": {"metric": 8},
            "4": {"metric": 6},
        }
        scores = rank_scores(boats, "metric", True, 1)
        self.assertEqual(scores["1"], scores["2"])
        self.assertEqual(scores["1"], 3.5)
        self.assertEqual(scores["3"], 2)
        self.assertEqual(scores["4"], 1)

    def test_lower_is_better_keeps_equal_values_tied(self):
        boats = {
            "1": {"metric": 0.15},
            "2": {"metric": 0.18},
            "3": {"metric": 0.15},
            "4": {"metric": 0.20},
        }
        scores = rank_scores(boats, "metric", False, 2)
        self.assertEqual(scores["1"], scores["3"])
        self.assertEqual(scores["1"], 7)
        self.assertEqual(scores["2"], 4)
        self.assertEqual(scores["4"], 2)

    def test_missing_values_are_not_scored(self):
        boats = {
            "1": {"metric": 10},
            "2": {"metric": None},
            "3": {"metric": 8},
        }
        scores = rank_scores(boats, "metric", True, 1)
        self.assertNotIn("2", scores)
        self.assertEqual(scores, {"1": 2, "3": 1})


if __name__ == "__main__":
    unittest.main()
