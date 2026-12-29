import json
import tempfile
from pathlib import Path
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

from research import dual_model_pair_logger as logger


class DualPairLoggerTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 29, 10, 0, tzinfo=ZoneInfo("Asia/Tokyo"))
        self.race = {
            "closed_at": (self.now + timedelta(minutes=20)).isoformat(),
            "racers": {str(i): {
                "national_win_rate": 5.0,
                "local_win_rate": 5.0,
                "motor_top_2_percent": 35.0,
                "average_start_timing": 0.17,
            } for i in range(1, 7)},
            "preview": {"racers": {}},
        }
        self.item = {
            "date": "2026-12-29",
            "stadium_number": "1",
            "race_number": "1",
            "race": self.race,
        }
        self.pl = {
            "model_version": "test_pl",
            "main_candidates": "1-2-3;1-3-2;1-2-4",
            "backup_candidates": "2-1-3;2-3-1;3-1-2",
            "top1_lane": "1",
            "top1_probability": 0.4,
            "six_ticket_probability": 0.2,
            "course_known_mask": "000000",
            "course_known_count": 0,
            "feature_schema_version": "test_schema",
            "feature_payload_sha256": "featurehash",
            "model_parameters_sha256": "modelhash",
        }
        self.rank_tuple = (
            "1-2-3;1-3-2;1-2-4",
            "2-1-3;2-3-1;3-1-2",
        ) + (None,) * 6 + ("legacy_rank_points_full24_v1", None, None)

    def test_pair_uses_one_frozen_input_and_keeps_models_separate(self):
        with patch.object(logger.live_logic, "predict_race", return_value=self.rank_tuple), \
             patch.object(logger.live_logic, "race_with_official_beforeinfo", return_value=self.race), \
             patch.object(logger, "predict_probability_race", return_value=self.pl):
            row = logger.build_pair_record(self.item, {}, generated_at=self.now)
        self.assertEqual(row["schema_version"], "dual_prediction_pair_v1")
        self.assertEqual(row["rank_model_version"], "legacy_rank_points_full24_v1")
        self.assertEqual(row["rank_main_candidates"], row["pl_main_candidates"])
        self.assertEqual(row["rank_backup_candidates"], row["pl_backup_candidates"])
        self.assertEqual(row["course_known_count"], 0)
        self.assertEqual(row["course_known_mask"], "000000")
        self.assertEqual(len(row["input_sha256"]), 64)
        self.assertTrue(row["same_frozen_input_for_both_models"])
        self.assertTrue(row["rank_six_unique"] and row["pl_six_unique"])

    def test_both_predictors_receive_identical_enriched_object(self):
        seen = []
        def rank(payload):
            seen.append(("rank", id(payload)))
            return self.rank_tuple
        def pl(payload, model=None):
            seen.append(("pl", id(payload)))
            return self.pl
        with patch.object(logger.live_logic, "predict_race", side_effect=rank), \
             patch.object(logger.live_logic, "race_with_official_beforeinfo", return_value=self.race), \
             patch.object(logger, "predict_probability_race", side_effect=pl):
            logger.build_pair_record(self.item, {}, generated_at=self.now)
        self.assertEqual(seen[0][1], seen[1][1])

    def test_rejects_wrapper_payload_race_identity_mismatch(self):
        self.item["race"]["stadium_number"] = "2"
        with self.assertRaisesRegex(ValueError, "identity mismatch: stadium_number"):
            logger.build_pair_record(self.item, {}, generated_at=self.now)

    def test_rejects_post_outcome_payload(self):
        self.item["race"]["result"] = {"winner": "1-2-3"}
        with self.assertRaisesRegex(ValueError, "post-outcome"):
            logger.build_pair_record(self.item, {}, generated_at=self.now)

    def test_accepts_null_result_placeholders_before_settlement(self):
        self.item["race"]["result"] = {
            "racers": {str(i): {"place_number": None} for i in range(1, 7)}
        }
        with patch.object(logger.live_logic, "predict_race", return_value=self.rank_tuple), \
             patch.object(logger.live_logic, "race_with_official_beforeinfo", return_value=self.race), \
             patch.object(logger, "predict_probability_race", return_value=self.pl):
            row = logger.build_pair_record(self.item, {}, generated_at=self.now)
        self.assertTrue(row["same_frozen_input_for_both_models"])

    def test_rejects_duplicate_tickets(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            logger.validate_tickets(
                "1-2-3;1-3-2;1-2-4",
                "1-2-3;2-3-1;3-1-2",
                "duplicate-fixture",
            )

    def test_rejects_passed_deadline(self):
        self.item["race"]["closed_at"] = (self.now - timedelta(minutes=1)).isoformat()
        with self.assertRaisesRegex(ValueError, "already passed"):
            logger.build_pair_record(self.item, {}, generated_at=self.now)


    def test_cli_writes_jsonl_once_and_preserves_record(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.json"
            output_path = Path(directory) / "pairs.jsonl"
            input_path.write_text(json.dumps({"races": [self.item]}), encoding="utf-8")
            expected = {"schema_version": "dual_prediction_pair_v1", "date": "2026-12-29"}
            with patch("sys.argv", ["dual_model_pair_logger", "--input", str(input_path),
                                    "--output", str(output_path)]), \
                 patch.object(logger, "load_model", return_value={}), \
                 patch.object(logger, "build_pair_record", return_value=expected):
                logger.main()
            self.assertEqual(json.loads(output_path.read_text(encoding="utf-8")), expected)

    def test_cli_refuses_to_overwrite_existing_frozen_output(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.json"
            output_path = Path(directory) / "pairs.jsonl"
            input_path.write_text(json.dumps({"races": [self.item]}), encoding="utf-8")
            output_path.write_text("immutable\n", encoding="utf-8")
            with patch("sys.argv", ["dual_model_pair_logger", "--input", str(input_path),
                                    "--output", str(output_path)]):
                with self.assertRaises(SystemExit):
                    logger.main()
            self.assertEqual(output_path.read_text(encoding="utf-8"), "immutable\n")

if __name__ == "__main__":
    unittest.main()
