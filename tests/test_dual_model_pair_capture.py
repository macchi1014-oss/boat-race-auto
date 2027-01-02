import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo
from research import capture_dual_model_pairs as capture


class DualPairCaptureTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 29, 10, 0, tzinfo=ZoneInfo("Asia/Tokyo"))
        self.race = {
            "closed_at": (self.now + timedelta(minutes=5)).isoformat(),
            "racers": {str(i): {"national_win_rate": 5.0} for i in range(1, 7)},
        }
        self.payload = {"programs": {"stadiums": {"1": {"races": {"1": self.race}}}}}
        self.snapshot = {
            "date": "2026-12-29", "stadium_number": "1", "race_number": "1",
            "captured_at": (self.now - timedelta(minutes=2)).isoformat(),
            "boats": {},
        }

    def test_captures_only_fixed_window_races_and_writes_jsonl_once(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "today.json"
            input_path.write_text(json.dumps(self.payload), encoding="utf-8")
            expected = {"date": "2026-12-29", "stadium_number": "1", "race_number": "1"}
            with patch.object(capture, "load_model", return_value={}):
                with patch.object(capture, "load_official_beforeinfo_map_as_of",
                                  return_value={("2026-12-29", "1", "1"): self.snapshot}):
                    with patch.object(capture, "build_pair_record", return_value=expected):
                        result = capture.capture(input_path, directory, now=self.now)
            self.assertEqual(result["records_written"], 1)
            output = Path(result["output"])
            rows = [json.loads(x) for x in output.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(rows[0]["capture_minutes_before_deadline"], 5.0)
            self.assertEqual(rows[0]["race_number"], "1")

    def test_asof_loader_excludes_future_snapshots(self):
        earlier = dict(self.snapshot)
        later = dict(self.snapshot)
        earlier["captured_at"] = (self.now - timedelta(minutes=3)).isoformat()
        later["captured_at"] = (self.now + timedelta(minutes=1)).isoformat()
        with patch.object(capture.live_logic, "iter_snapshot_rows",
                          return_value=[earlier, later]):
            result = capture.load_official_beforeinfo_map_as_of("20261229", self.now)
        self.assertEqual(result[("2026-12-29", "1", "1")]["captured_at"],
                         earlier["captured_at"])

    def test_skips_race_when_official_snapshot_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            records, skipped = capture.collect_items(self.payload, self.now, directory, {}, {})
        self.assertEqual(records, [])
        self.assertEqual(skipped["missing_or_future_official_snapshot"], 1)

    def test_skips_future_official_snapshot_even_if_passed_in_map(self):
        future = dict(self.snapshot)
        future["captured_at"] = (self.now + timedelta(seconds=1)).isoformat()
        with tempfile.TemporaryDirectory() as directory:
            records, skipped = capture.collect_items(
                self.payload, self.now, directory, {},
                {("2026-12-29", "1", "1"): future},
            )
        self.assertEqual(records, [])
        self.assertEqual(skipped["missing_or_future_official_snapshot"], 1)

    def test_skips_race_outside_fixed_window(self):
        race = dict(self.race)
        race["closed_at"] = (self.now + timedelta(minutes=15)).isoformat()
        payload = {"programs": {"stadiums": {"1": {"races": {"1": race}}}}}
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(capture, "build_pair_record") as builder:
                records, skipped = capture.collect_items(payload, self.now, directory, {}, {})
            self.assertEqual(records, [])
            self.assertEqual(skipped["outside_window"], 1)
            builder.assert_not_called()

    def test_skips_race_too_close_to_deadline(self):
        race = dict(self.race)
        race["closed_at"] = (self.now + timedelta(seconds=30)).isoformat()
        payload = {"programs": {"stadiums": {"1": {"races": {"1": race}}}}}
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(capture, "build_pair_record") as builder:
                records, skipped = capture.collect_items(payload, self.now, directory, {}, {})
            self.assertEqual(records, [])
            self.assertEqual(skipped["outside_window"], 1)
            builder.assert_not_called()

    def test_skips_race_already_present_in_prior_pair_file(self):
        with tempfile.TemporaryDirectory() as directory:
            old = Path(directory) / "dual_prediction_pairs_20261229_095000.jsonl"
            old.write_text(json.dumps({"date": "2026-12-29", "stadium_number": "1",
                                       "race_number": "1"}) + chr(10), encoding="utf-8")
            with patch.object(capture, "build_pair_record") as builder:
                records, skipped = capture.collect_items(self.payload, self.now, directory, {}, {})
            self.assertEqual(records, [])
            self.assertEqual(skipped["already_captured"], 1)
            builder.assert_not_called()

    def test_accepts_null_result_placeholders_before_settlement(self):
        race = dict(self.race)
        race["result"] = {"racers": {str(i): {"place_number": None} for i in range(1, 7)}}
        payload = {"programs": {"stadiums": {"1": {"races": {"1": race}}}}}
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(capture, "build_pair_record", return_value={"race_number": "1"}):
                records, skipped = capture.collect_items(
                    payload, self.now, directory, {},
                    {("2026-12-29", "1", "1"): self.snapshot},
                )
        self.assertEqual(len(records), 1)
        self.assertEqual(skipped["settled"], 0)

    def test_skips_settled_or_incomplete_races(self):
        race = dict(self.race)
        race["result"] = {"racers": {"1": {"place_number": 1}}}
        payload = {"programs": {"stadiums": {"1": {"races": {"1": race}}}}}
        with tempfile.TemporaryDirectory() as directory:
            records, skipped = capture.collect_items(payload, self.now, directory, {}, {})
        self.assertEqual(records, [])
        self.assertEqual(skipped["settled"], 1)


if __name__ == "__main__":
    unittest.main()
