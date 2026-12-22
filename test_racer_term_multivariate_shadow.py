import unittest

import racer_term_multivariate_shadow as model


class TermMultivariateShadowTests(unittest.TestCase):
    def test_pairwise_examples_follow_finish_order(self):
        races = [{
            "boats": [
                {"finish": 1, "base": {"prior_overall_win_rate_shrunk": 2.0}, "term": {}},
                {"finish": 2, "base": {"prior_overall_win_rate_shrunk": 1.0}, "term": {}},
                {"finish": 3, "base": {"prior_overall_win_rate_shrunk": 0.0}, "term": {}},
                {"finish": 4, "base": {"prior_overall_win_rate_shrunk": -1.0}, "term": {}},
                {"finish": 5, "base": {"prior_overall_win_rate_shrunk": -2.0}, "term": {}},
                {"finish": 6, "base": {"prior_overall_win_rate_shrunk": -3.0}, "term": {}},
            ]
        }]
        feature = "prior_overall_win_rate_shrunk"
        scaler = {feature: (0.0, 0.0, 1.0, 6)}
        examples = model.pair_examples(races, (feature,), scaler)
        self.assertEqual(len(examples), 5)
        self.assertTrue(all(label == 1 for _, label in examples))
        self.assertTrue(all(diff[0] > 0 for diff, _ in examples))

    def test_date_split_is_chronological_and_keeps_holdout(self):
        races = [{"date": f"2026-01-{i:02d}"} for i in range(1, 21)]
        train, valid, test = model.split_dates(races)
        self.assertTrue(max(train) < min(valid))
        self.assertTrue(max(valid) < min(test))
        self.assertEqual(len(train) + len(valid) + len(test), 20)


if __name__ == "__main__":
    unittest.main()
