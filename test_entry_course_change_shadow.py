import unittest
from entry_course_change_shadow import build_observations, predict_date, metrics


class EntryCourseChangeShadowTests(unittest.TestCase):
    def test_observation_requires_valid_entry_and_course(self):
        rows = [
            {"date":"2026-01-01","racer_number":"1234","entry_number":"2","course_number":"4"},
            {"date":"2026-01-01","racer_number":"1235","entry_number":"7","course_number":"1"},
        ]
        got = build_observations(rows)
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["changed"], 1)

    def test_prediction_uses_prior_history_only(self):
        history = [
            {"date":"2026-01-01","racer_number":"1234","entry":2,"changed":1,"actual_course":4},
            {"date":"2026-01-02","racer_number":"1234","entry":2,"changed":1,"actual_course":3},
        ]
        today = [{"date":"2026-01-03","racer_number":"1234","entry":2,"changed":0,"actual_course":2}]
        pred = predict_date(history, today)[0]
        self.assertEqual(pred["prior_racer_entry_samples"], 2)
        self.assertEqual(pred["prior_entry_samples"], 2)
        self.assertGreater(pred["racer_shrunk_probability"], pred["entry_baseline_probability"])

    def test_metrics_brier_and_logloss(self):
        rows = [{"changed":1,"p":0.8},{"changed":0,"p":0.2}]
        result = metrics(rows, "p")
        self.assertEqual(result["n"], 2)
        self.assertAlmostEqual(result["brier"], 0.04, places=6)


if __name__ == "__main__":
    unittest.main()
