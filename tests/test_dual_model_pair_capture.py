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
            "closed_at": (self.now + timedelta(minutes=15)).isoformat(),
            "racers": {str(i): {"national_win_rate": 5.0} for i in range(1, 7)},
        }
        self.payload = {"programs": {"stadiums": {
            "1": {"races": {"1": self.race}}
        }}}

    def test_captures_only_fixed_window_races_and_writes_jsonl_once(self):
        with tempfile.TemporaryDirectory() as directory:
            expected = {"date": "2026-12-29", "stadium_number": "1", "race_number": "1"}
            with patch.object(capture, "load_model", return_value={}), \
                 patch.object(capture.live_logic, "load_official_beforeinfo_map", return_value={}), \
                 patch.object(capture, "build_pair_record", return_value=expected):
                result = capture.capture("unused.json", directory, now=self.now) if False else None
                # Exercise the collection and persistence path without an external input file.
                with patch("pathlib.Path.read_text", return_value=json.dumps(self.payload)):
                    result = capture.capture("unused.json", directory, now=self.now)
            self.assertEqual(result["records_written"], 1)
            output = Path(result["output"])
            rows = [json.loads(x) for x in output.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(rows[0]["capture_minutes_before_deadline"], 15.0)
            self.assertEqual(rows[0]["race_number"], "1")

    def test_skips_race_outside_fixed_window(self):
        race = dict(self.race)
        race["closed_at"] = (self.now + timedelta(minutes=25)).isoformat()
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
            old.write_text(json.dumps({
                "date": "2026-12-29", "stadium_number": "1", "race_number": "1"
            }) + "\n", encoding="utf-8")
            with patch.object(capture, "build_pair_record") as builder:
                records, skipped = capture.collect_items(self.payload, self.now, directory, {}, {})
            self.assertEqual(records, [])
            self.assertEqual(skipped["already_captured"], 1)
            builder.assert_not_called()

    def test_skips_settled_or_incomplete_races(self):
        race = dict(self.race)
        race["result"] = {"winning_combination": "1-2-3"}
        payload = {"programs": {"stadiums": {"1": {"races": {"1": race}}}}}
        with tempfile.TemporaryDirectory() as directory:
            records, skipped = capture.collect_items(payload, self.now, directory, {}, {})
        self.assertEqual(records, [])
        self.assertEqual(skipped["invalid_or_settled"], 1)


if __name__ == "__main__":
    unittest.main()
