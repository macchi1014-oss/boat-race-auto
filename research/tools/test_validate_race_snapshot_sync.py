import json
import tempfile
import unittest
from pathlib import Path

from validate_race_snapshot_sync import validate


def make_row(captured_at="2026-12-28 14:00:00"):
    return {
        "date": "2026-12-28",
        "stadium_number": "1",
        "race_number": "1",
        "captured_at": captured_at,
        "closed_at": "2026-12-28 15:00:00",
        "racers": {str(lane): {"number": 1000 + lane} for lane in range(1, 7)},
        "prediction": {
            "main_candidates": "1-2-3;1-3-2;1-2-4",
            "backup_candidates": "2-1-3;2-3-1;3-1-2",
        },
    }


class RaceSnapshotSyncValidatorTests(unittest.TestCase):
    def run_validation(self, rows):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source.jsonl"
            destination = root / "destination.jsonl"
            payload = "".join(json.dumps(row) + "\n" for row in rows)
            source.write_text(payload, encoding="utf-8")
            destination.write_text(payload, encoding="utf-8")
            return validate(source, destination, "2026-12-28")

    def test_multiple_capture_times_for_same_race_are_allowed(self):
        report = self.run_validation([
            make_row("2026-12-28 14:00:00"),
            make_row("2026-12-28 14:10:00"),
        ])
        self.assertTrue(report["eligible_for_shadow_import"])
        self.assertEqual(report["unique_race_keys"], 1)
        self.assertEqual(report["total_rows"], 2)
        self.assertEqual(report["duplicate_race_capture_events"], [])

    def test_exact_duplicate_race_capture_event_is_rejected(self):
        report = self.run_validation([
            make_row("2026-12-28 14:00:00"),
            make_row("2026-12-28 14:00:00"),
        ])
        self.assertFalse(report["eligible_for_shadow_import"])
        self.assertEqual(len(report["duplicate_race_capture_events"]), 1)

    def test_malformed_lane_map_is_rejected(self):
        row = make_row()
        row["racers"].pop("6")
        report = self.run_validation([row])
        self.assertFalse(report["eligible_for_shadow_import"])
        self.assertTrue(any("lane keys" in error for item in report["errors"] for error in item["errors"]))

    def test_post_deadline_capture_is_rejected(self):
        row = make_row("2026-12-28 15:01:00")
        report = self.run_validation([row])
        self.assertFalse(report["eligible_for_shadow_import"])
        self.assertTrue(any("not earlier" in error for item in report["errors"] for error in item["errors"]))

    def test_invalid_ticket_count_is_rejected(self):
        row = make_row()
        row["prediction"]["backup_candidates"] = "2-1-3;2-3-1"
        report = self.run_validation([row])
        self.assertFalse(report["eligible_for_shadow_import"])
        self.assertTrue(any("exactly 3 tickets" in error for item in report["errors"] for error in item["errors"]))

    def test_source_destination_hash_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source.jsonl"
            destination = root / "destination.jsonl"
            payload = json.dumps(make_row()) + "\\n"
            source.write_text(payload, encoding="utf-8")
            destination.write_text(payload + " ", encoding="utf-8")
            report = validate(source, destination, "2026-12-28")
            self.assertFalse(report["eligible_for_shadow_import"])
            self.assertFalse(report["byte_identical"])

    def test_wrong_partition_date_is_rejected(self):
        row = make_row()
        row["date"] = "2026-12-27"
        report = self.run_validation([row])
        self.assertFalse(report["eligible_for_shadow_import"])
        self.assertTrue(any("date mismatch" in error for item in report["errors"] for error in item["errors"]))

    def test_duplicate_racer_ids_are_rejected(self):
        row = make_row()
        row["racers"]["6"]["number"] = row["racers"]["5"]["number"]
        report = self.run_validation([row])
        self.assertFalse(report["eligible_for_shadow_import"])
        self.assertTrue(any("not unique" in error for item in report["errors"] for error in item["errors"]))

    def test_duplicate_ticket_within_group_is_rejected(self):
        row = make_row()
        row["prediction"]["main_candidates"] = "1-2-3;1-2-3;1-2-4"
        report = self.run_validation([row])
        self.assertFalse(report["eligible_for_shadow_import"])
        self.assertTrue(any("duplicate tickets" in error for item in report["errors"] for error in item["errors"]))


if __name__ == "__main__":
    unittest.main()
