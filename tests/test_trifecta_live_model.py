import unittest

from trifecta_live_model import predict_probability_race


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


    def test_second_slot_reserves_highest_ranked_second_place_lanes_4_and_5(self):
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
        model = {
            "model_version": "test",
            "feature_count": 26,
            "scaler_mean": [0.0] * 26,
            "scaler_scale": [1.0] * 26,
            "coefficient": [0.0] * 26,
            "intercept": 0.0,
        }

        result = predict_probability_race(
            {"racers": racers, "preview": {"racers": {}}},
            model=model,
        )

        self.assertIsNotNone(result)
        production = (
            result["main_candidates"].split(";")
            + result["backup_candidates"].split(";")
        )
        shadow = result["second_slot_candidates"].split(";")
        self.assertEqual(shadow[:4], production[:4])
        self.assertEqual(len(shadow), 6)
        self.assertEqual(len(set(shadow)), 6)
        self.assertEqual({combo.split("-")[1] for combo in shadow[4:]}, {"4", "5"})
        self.assertNotIn("6", {combo.split("-")[1] for combo in shadow[4:]})


if __name__ == "__main__":
    unittest.main()
