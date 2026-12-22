import json
import unittest
from pathlib import Path

import entrylane_shadow_capture as shadow


class EntryLaneShadowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = json.loads(
            Path("research_models/hp_entrylane_ridge_v1_frozen_20261222.json").read_text(encoding="utf-8")
        )

    def test_feature_schema_matches_frozen_model(self):
        self.assertEqual(shadow.FEATURES, self.model["features"])

    def test_entry_one_is_selected_by_entry_number_not_dict_position(self):
        racers = {
            "6": {"entry_number": 6, "national_win_rate": 6.0},
            "1": {"entry_number": 1, "national_win_rate": 5.0},
            "2": {"entry_number": 2, "national_win_rate": 4.0},
            "3": {"entry_number": 3, "national_win_rate": 3.0},
            "4": {"entry_number": 4, "national_win_rate": 2.0},
            "5": {"entry_number": 5, "national_win_rate": 1.0},
        }
        features = shadow.extract_features(racers)
        self.assertEqual(features["entry_1_national_win_rate"], 5.0)
        self.assertAlmostEqual(features["field_mean_national_win_rate"], 3.5)
        self.assertEqual(features["field_range_national_win_rate"], 5.0)

    def test_missing_features_use_frozen_training_medians(self):
        probability = shadow.score({}, self.model)
        self.assertGreater(probability, 0.0)
        self.assertLess(probability, 1.0)

    def test_frozen_model_vector_dimensions_are_validated(self):
        shadow.validate_model(self.model)
        broken = dict(self.model)
        broken["coefficients"] = broken["coefficients"][:-1]
        with self.assertRaises(RuntimeError):
            shadow.validate_model(broken)

    def test_jsonl_reader_fails_closed_on_malformed_records(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "records.jsonl"
            path.write_text('{"ok": true}\nnot-json\n', encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "line 2"):
                shadow.read_jsonl(path)
            path.write_text('{"ok": true}\n[]\n', encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "line 2"):
                shadow.read_jsonl(path)

    def test_history_rejects_settlement_without_prior_forecast(self):
        settlement = {
            "record_type": "settlement",
            "model_id": "hp_entrylane_ridge_v1_frozen_20261222",
            "date": "2026-12-22", "stadium_number": "1", "race_number": "1",
            "closed_at": "2026-12-22T10:00:00+09:00",
            "settled_at": "2026-12-22T10:01:00+09:00",
            "result_observed_after_deadline": True,
        }
        with self.assertRaisesRegex(RuntimeError, "no matching prior forecast"):
            shadow.validate_history([], [settlement])

    def test_history_allows_missing_features_for_frozen_median_imputation(self):
        forecast = {
            "record_type": "frozen_forecast",
            "model_id": "hp_entrylane_ridge_v1_frozen_20261222",
            "date": "2026-12-22", "stadium_number": "1", "race_number": "1",
            "closed_at": "2026-12-22T10:00:00+09:00",
            "captured_at": "2026-12-22T09:50:00+09:00",
            "prediction_created_before_deadline": True,
            "result_fields_excluded_from_forecast": True,
            "features": {name: 0.0 for name in shadow.FEATURES},
            "score": 0.5,
            "score_is_calibrated_probability": False,
        }
        forecast["features"][shadow.FEATURES[0]] = None
        prediction_keys, settled_keys = shadow.validate_history([forecast], [])
        self.assertEqual(prediction_keys, {("2026-12-22", "1", "1")})
        self.assertEqual(settled_keys, set())

    def test_history_rejects_invalid_forecast_score_and_feature_schema(self):
        forecast = {
            "record_type": "frozen_forecast",
            "model_id": "hp_entrylane_ridge_v1_frozen_20261222",
            "date": "2026-12-22", "stadium_number": "1", "race_number": "1",
            "closed_at": "2026-12-22T10:00:00+09:00",
            "captured_at": "2026-12-22T09:50:00+09:00",
            "prediction_created_before_deadline": True,
            "result_fields_excluded_from_forecast": True,
            "features": {name: 0.0 for name in shadow.FEATURES},
            "score": 1.5,
            "score_is_calibrated_probability": False,
        }
        with self.assertRaisesRegex(RuntimeError, "score is outside"):
            shadow.validate_history([forecast], [])
        forecast["score"] = 0.5
        forecast["features"] = {"unexpected": 0.0}
        with self.assertRaisesRegex(RuntimeError, "feature schema"):
            shadow.validate_history([forecast], [])

    def test_history_rejects_forecast_after_deadline(self):
        forecast = {
            "record_type": "frozen_forecast",
            "model_id": "hp_entrylane_ridge_v1_frozen_20261222",
            "date": "2026-12-22", "stadium_number": "1", "race_number": "1",
            "closed_at": "2026-12-22T10:00:00+09:00",
            "captured_at": "2026-12-22T10:01:00+09:00",
            "prediction_created_before_deadline": True,
            "result_fields_excluded_from_forecast": True,
        }
        with self.assertRaisesRegex(RuntimeError, "timestamp ordering"):
            shadow.validate_history([forecast], [])

    def test_capture_window_covers_observed_15_88_minute_max_gap(self):
        self.assertEqual(shadow.MINUTES_MIN, 8.0)
        self.assertEqual(shadow.MINUTES_MAX, 35.0)
        self.assertGreater(shadow.MINUTES_MAX - shadow.MINUTES_MIN, 15.88)
        self.assertEqual([shadow.MINUTES_MIN, shadow.MINUTES_MAX], [8.0, 35.0])

    def test_deadline_parser_handles_naive_jst_and_utc(self):
        naive = shadow.parse_dt("2026-12-22 14:15:00")
        utc = shadow.parse_dt("2026-12-22T05:15:00Z")
        self.assertEqual(naive, utc)

    def test_result_extraction_requires_all_three_places_and_trifecta_payout(self):
        race = {"result": {
            "racers": {
                "1": {"place_number": 1}, "2": {"place_number": 2},
                "3": {"place_number": 3}, "4": {"place_number": 4},
            },
            "payouts": {"trifecta": [{"combination": "1-2-3", "amount": 1230}]}
        }}
        self.assertEqual(shadow.winning_result(race), ("1-2-3", 1230))
        race["result"]["payouts"]["trifecta"] = []
        self.assertIsNone(shadow.winning_result(race))

    def test_result_extraction_rejects_duplicate_or_missing_places(self):
        race = {"result": {
            "racers": {
                "1": {"place_number": 1}, "2": {"place_number": 1},
                "3": {"place_number": 3}, "4": {"place_number": 4},
            },
            "payouts": {"trifecta": [{"combination": "1-2-3", "amount": 1230}]}
        }}
        self.assertIsNone(shadow.winning_result(race))

    def test_result_extraction_rejects_non_integer_or_non_positive_payout(self):
        race = {"result": {
            "racers": {
                "1": {"place_number": 1}, "2": {"place_number": 2},
                "3": {"place_number": 3},
            },
            "payouts": {"trifecta": [{"combination": "1-2-3", "amount": 0}]}
        }}
        self.assertIsNone(shadow.winning_result(race))
        race["result"]["payouts"]["trifecta"][0]["amount"] = 1230.5
        self.assertIsNone(shadow.winning_result(race))

    def test_result_extraction_rejects_malformed_payout_container(self):
        race = {"result": {
            "racers": {
                "1": {"place_number": 1}, "2": {"place_number": 2},
                "3": {"place_number": 3},
            },
            "payouts": ["unexpected"]
        }}
        self.assertIsNone(shadow.winning_result(race))

    def test_result_extraction_rejects_malformed_payout_rows(self):
        race = {"result": {
            "racers": {
                "1": {"place_number": 1}, "2": {"place_number": 2},
                "3": {"place_number": 3},
            },
            "payouts": {"trifecta": [None, "bad-row"]}
        }}
        self.assertIsNone(shadow.winning_result(race))

    def test_result_extraction_rejects_invalid_lane_identifier(self):
        race = {"result": {
            "racers": {
                "7": {"place_number": 1}, "2": {"place_number": 2},
                "3": {"place_number": 3},
            },
            "payouts": {"trifecta": [{"combination": "7-2-3", "amount": 1230}]}
        }}
        self.assertIsNone(shadow.winning_result(race))


if __name__ == "__main__":
    unittest.main()
