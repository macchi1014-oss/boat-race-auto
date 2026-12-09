import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("collector", ROOT / "racer_history_collector.py")
collector = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(collector)

class RepairHistoryTests(unittest.TestCase):
    def test_backfills_only_empty_base_fields_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            data.mkdir()
            history = data / "racer_history.csv"
            snapshots = data / "race_snapshots.jsonl"
            archive = data / "20261208.json"
            fields = list(collector.FIELDS)
            existing = {f: "" for f in fields}
            existing.update({
                "date": "2026-12-08", "stadium_number": "3", "race_number": "1",
                "entry_number": "1", "racer_number": "3303", "name": "保持する名前",
                "national_win_rate": "", "local_win_rate": "6.01",
                "result_start_timing": "0.12", "place_number": "1",
                "snapshot_exhibition_time": "6.72"
            })
            with history.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                writer.writerow(existing)
            race = {
                "date": "2026-12-08", "closed_at": "2026-12-08 11:07:00",
                "racers": {"1": {
                    "number": 3303, "name": "日次JSON名", "rank_number": 3,
                    "branch_number": 13, "age": 59, "national_win_rate": 4.68,
                    "local_win_rate": 9.99, "motor_number": 57,
                    "motor_top_2_percent": 41.6, "average_start_timing": 0.20
                }},
                "result": {"racers": {"1": {
                    "number": 3303, "place_number": 1, "start_timing": 0.12,
                    "course_number": 1
                }}}
            }
            archive.write_text(json.dumps({"programs": {"stadiums": {
                "3": {"races": {"1": race}}
            }}}), encoding="utf-8")
            collector.DATA, collector.HISTORY, collector.SNAPSHOTS = data, history, snapshots
            collector.main()
            with history.open(newline="", encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual(row["national_win_rate"], "4.68")
            self.assertEqual(row["rank_number"], "3")
            self.assertEqual(row["branch_number"], "13")
            self.assertEqual(row["local_win_rate"], "6.01")
            self.assertEqual(row["name"], "保持する名前")
            self.assertEqual(row["result_start_timing"], "0.12")
            self.assertEqual(row["place_number"], "1")
            self.assertEqual(row["snapshot_exhibition_time"], "6.72")
            first_content = history.read_bytes()
            collector.main()
            self.assertEqual(history.read_bytes(), first_content)
            with history.open(newline="", encoding="utf-8-sig") as f:
                self.assertEqual(len(list(csv.DictReader(f))), 1)

if __name__ == "__main__":
    unittest.main()
