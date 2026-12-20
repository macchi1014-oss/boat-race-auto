import json
import tempfile
import unittest
from pathlib import Path

import snapshot_storage


class SnapshotStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        self.data.mkdir()
        self.old_data = snapshot_storage.DATA_DIR
        self.old_root = snapshot_storage.SNAPSHOT_ROOT
        snapshot_storage.DATA_DIR = self.data
        snapshot_storage.SNAPSHOT_ROOT = self.data / "snapshots"

    def tearDown(self):
        snapshot_storage.DATA_DIR = self.old_data
        snapshot_storage.SNAPSHOT_ROOT = self.old_root
        self.temp.cleanup()

    def test_append_and_read_date_partitions(self):
        rows = [
            {"date": "20261221", "stadium_number": "1", "race_number": "1", "captured_at": "2026-12-21T10:00:00+09:00"},
            {"date": "20261220", "stadium_number": "2", "race_number": "3", "captured_at": "2026-12-20T10:00:00+09:00"},
        ]
        self.assertEqual(snapshot_storage.append_snapshot_rows("race", rows), 2)
        found = list(snapshot_storage.iter_snapshot_rows("race", include_legacy=False))
        self.assertEqual(len(found), 2)
        self.assertEqual({row["date"] for row in found}, {"20261220", "20261221"})

    def test_legacy_and_partitioned_rows_are_both_readable(self):
        legacy = self.data / "race_snapshots.jsonl"
        legacy.write_text(json.dumps({"date": "20261219", "value": "legacy"}) + "\n", encoding="utf-8")
        snapshot_storage.append_snapshot_rows("race", [{"date": "20261220", "value": "new"}])
        rows = list(snapshot_storage.iter_snapshot_rows("race"))
        self.assertEqual({row["value"] for row in rows}, {"legacy", "new"})

    def test_invalid_date_is_retained_in_undated_partition(self):
        snapshot_storage.append_snapshot_rows("official", [{"date": "not-a-date", "value": 1}])
        files = list((self.data / "snapshots" / "official").glob("*.jsonl"))
        self.assertEqual(len(files), 1)
        self.assertTrue(files[0].name.startswith("_undated."))


    def test_partition_rotation_keeps_each_part_below_limit(self):
        snapshot_storage.MAX_PART_BYTES = 300
        try:
            rows = [
                {"date": "20261221", "stadium_number": "1", "race_number": str(i),
                 "captured_at": f"2026-12-21T10:{i:02d}:00+09:00", "payload": "x" * 70}
                for i in range(4)
            ]
            self.assertEqual(snapshot_storage.append_snapshot_rows("race", rows), 4)
            files = sorted((self.data / "snapshots" / "race").glob("*.jsonl"))
            self.assertGreater(len(files), 1)
            self.assertTrue(all(path.stat().st_size <= 300 for path in files))
            self.assertEqual(len(list(snapshot_storage.iter_snapshot_rows("race", include_legacy=False))), 4)
        finally:
            snapshot_storage.MAX_PART_BYTES = 40 * 1024 * 1024

    def test_latest_by_race_uses_newest_capture(self):
        snapshot_storage.append_snapshot_rows("race", [
            {"date": "20261221", "stadium_number": "1", "race_number": "1",
             "captured_at": "2026-12-21T10:00:00+09:00", "value": "old"},
            {"date": "20261221", "stadium_number": "1", "race_number": "1",
             "captured_at": "2026-12-21T10:05:00+09:00", "value": "new"},
        ])
        latest = snapshot_storage.latest_by_race("race", include_legacy=False)
        self.assertEqual(latest[("20261221", "1", "1")]["value"], "new")


    def test_date_filter_reads_only_requested_day(self):
        snapshot_storage.append_snapshot_rows("race", [
            {"date": "20261220", "stadium_number": "1", "race_number": "1", "value": "yesterday"},
            {"date": "20261221", "stadium_number": "1", "race_number": "1", "value": "today"},
        ])
        rows = list(snapshot_storage.iter_snapshot_rows("race", date_filter="2026-12-21"))
        self.assertEqual([row["value"] for row in rows], ["today"])


if __name__ == "__main__":
    unittest.main()
