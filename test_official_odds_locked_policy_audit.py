import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from official_odds_locked_policy_audit import has_six_unique_tickets, verify_run_status


class RunStatusGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.predictions = self.root / "predictions.csv"
        self.predictions.write_text("date,generated_at\\n2027-01-02,2027-01-02T08:00:00+09:00\\n", encoding="utf-8")
        self.status_path = self.root / "status.json"
        self.status = {
            "research_only": True,
            "github_run_id": "12345",
            "capture_pipeline_success": True,
            "pipeline_status": {
                "compile_exit_code": 0,
                "snapshot_import_exit_code": 0,
                "prediction_pipeline_exit_code": 0,
            },
            "prediction_file_changed_this_run": True,
            "predictions_path": "research-engine/data/predictions.csv",
            "predictions_sha256": hashlib.sha256(self.predictions.read_bytes()).hexdigest(),
            "predictions_size_bytes": self.predictions.stat().st_size,
        }
        self.write_status()

    def tearDown(self):
        self.temp.cleanup()

    def write_status(self):
        self.status_path.write_text(json.dumps(self.status), encoding="utf-8")

    def test_accepts_fresh_matching_run(self):
        result = verify_run_status("12345", self.status_path, self.predictions)
        self.assertEqual(result["github_run_id"], "12345")

    def test_no_expected_run_id_keeps_local_mode(self):
        self.assertIsNone(verify_run_status(None, self.status_path, self.predictions))

    def test_rejects_missing_status(self):
        self.status_path.unlink()
        with self.assertRaises(SystemExit):
            verify_run_status("12345", self.status_path, self.predictions)

    def test_rejects_wrong_run_id(self):
        with self.assertRaises(SystemExit):
            verify_run_status("99999", self.status_path, self.predictions)

    def test_rejects_failed_pipeline_flag(self):
        self.status["capture_pipeline_success"] = False
        self.write_status()
        with self.assertRaises(SystemExit):
            verify_run_status("12345", self.status_path, self.predictions)

    def test_rejects_nonzero_pipeline_stage_even_if_flag_is_true(self):
        self.status["pipeline_status"]["prediction_pipeline_exit_code"] = 1
        self.write_status()
        with self.assertRaises(SystemExit):
            verify_run_status("12345", self.status_path, self.predictions)

    def test_rejects_stale_prediction_hash(self):
        self.predictions.write_text("changed", encoding="utf-8")
        with self.assertRaises(SystemExit):
            verify_run_status("12345", self.status_path, self.predictions)

    def test_rejects_wrong_prediction_path(self):
        self.status["predictions_path"] = "data/predictions.csv"
        self.write_status()
        with self.assertRaises(SystemExit):
            verify_run_status("12345", self.status_path, self.predictions)

    def test_rejects_unconfirmed_freshness(self):
        self.status["prediction_file_changed_this_run"] = False
        self.write_status()
        with self.assertRaises(SystemExit):
            verify_run_status("12345", self.status_path, self.predictions)

    def test_rejects_malformed_status_json(self):
        self.status_path.write_text("{", encoding="utf-8")
        with self.assertRaises(SystemExit):
            verify_run_status("12345", self.status_path, self.predictions)


class TicketSetTests(unittest.TestCase):
    def test_accepts_six_distinct_tickets(self):
        self.assertTrue(has_six_unique_tickets(["1-2-3", "1-2-4", "1-3-2", "2-1-3", "2-1-4", "3-1-2"]))

    def test_rejects_duplicate_ticket(self):
        self.assertFalse(has_six_unique_tickets(["1-2-3", "1-2-4", "1-3-2", "2-1-3", "2-1-4", "1-2-3"]))

    def test_rejects_wrong_ticket_count(self):
        self.assertFalse(has_six_unique_tickets(["1-2-3", "1-2-4"]))


if __name__ == "__main__":
    unittest.main()
