import json
import unittest

from trifecta_live_model import (
    feature_payload_fingerprint,
    model_parameter_fingerprint,
    predict_probability_from_vectors,
    predict_probability_race,
)


class CourseAvailabilityDiagnosticsTests(unittest.TestCase):
    def test_course_mask_and_lane_values_are_recorded_without_changing_ticket_shape(self):
        racers = {
            str(lane): {
                "national_win_rate": 5.5,
                "local_win_rate": 5.5,
                "motor_top_2_percent": 35.0,
                "average_start_timing": 0.17,
                "age": 40,
            }
            for lane in range(1, 7)
        }
        preview_racers = {
            "1": {"course_number": 1},
            "2": {},
            "3": {"course_number": 4},
            "4": {"course_number": 7},
            "5": {"course_number": 6},
            "6": {"course_number": None},
        }
        model = {
            "model_version": "test",
            "feature_count": 26,
            "scaler_mean": [0.0] * 26,
            "scaler_scale": [1.0] * 26,
            "coefficient": [0.0] * 26,
            "intercept": 0.0,
        }

        result = predict_probability_race(
            {"racers": racers, "preview": {"racers": preview_racers}},
            model=model,
        )

        self.assertIsNotNone(result)
        self.assertEqual(result["course_known_count"], 3)
        self.assertEqual(result["course_known_mask"], "101010")
        self.assertEqual(
            result["course_by_lane"],
            "1:1;2:unknown;3:4;4:unknown;5:6;6:unknown",
        )
        self.assertEqual(len(result["main_candidates"].split(";")), 3)
        self.assertEqual(len(result["backup_candidates"].split(";")), 3)
        self.assertAlmostEqual(result["probability_mass"], 1.0, places=10)
        candidate_probabilities = json.loads(result["pl_candidate_probabilities_json"])
        self.assertEqual(len(candidate_probabilities), 120)
        self.assertAlmostEqual(sum(candidate_probabilities.values()), 1.0, places=9)
        ranked_candidates = list(candidate_probabilities)
        self.assertEqual(
            ranked_candidates,
            sorted(ranked_candidates, key=lambda combo: (-candidate_probabilities[combo], combo)),
        )
        self.assertAlmostEqual(
            candidate_probabilities[result["main_candidates"].split(";")[0]],
            max(candidate_probabilities.values()),
            places=12,
        )
        vectors = json.loads(result["feature_vectors_json"])
        self.assertEqual(len(vectors), 6)
        self.assertTrue(all(len(v) == 26 for v in vectors.values()))
        self.assertEqual(result["feature_payload_sha256"], feature_payload_fingerprint(vectors))
        self.assertEqual(result["model_parameters_sha256"], model_parameter_fingerprint(model))
        self.assertEqual(result["feature_schema_version"], "pl_live_features_v1")
        replay = predict_probability_from_vectors(vectors, model)
        reversed_vectors = dict(reversed(list(vectors.items())))
        self.assertEqual(feature_payload_fingerprint(vectors), feature_payload_fingerprint(reversed_vectors))
        self.assertEqual(replay["top1_lane"], result["pl_inference_top1_lane"])
        self.assertAlmostEqual(replay["top1_probability"], result["pl_inference_top1_probability"], places=8)
        self.assertAlmostEqual(replay["six_ticket_probability"], result["pl_inference_six_ticket_probability"], places=8)
        self.assertAlmostEqual(replay["probability_mass"], result["pl_inference_probability_mass"], places=12)
        with self.assertRaises(ValueError):
            predict_probability_from_vectors({**vectors, "6": vectors["6"][:-1]}, model)
        self.assertEqual(result["pl_inference_main_candidates"], replay["main_candidates"])
        self.assertEqual(result["pl_inference_backup_candidates"], replay["backup_candidates"])
        self.assertEqual(result["pl_inference_model_version"], "test")
        for key in ("main_candidates", "backup_candidates", "top1_lane", "six_ticket_probability", "probability_mass"):
            self.assertEqual(result[key], replay[key])


if __name__ == "__main__":
    unittest.main()
