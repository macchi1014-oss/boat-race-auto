import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "audit_local_zero_k_text.py"


class LocalZeroKTextAuditTests(unittest.TestCase):
    def test_status_counts_and_venue_date_filters(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            input_dir = base / "input"
            input_dir.mkdir()
            candidates = base / "candidates.csv"
            windows = base / "windows.csv"
            output = base / "output.csv"

            candidates.write_text(
                "venue_code,registration_number,racer_name\n"
                "5,3788,Test Racer\n",
                encoding="utf-8",
            )
            windows.write_text(
                "venue_code,start_date,end_date,window_status,evidence_url\n"
                "05,2024-01-01,2026-12-14,official_page_confirmed,https://example.test/official\n",
                encoding="utf-8",
            )

            # Synthetic decompressed daily K report. Only the rows in venue 05
            # and within the configured window should be included.
            report = """多　摩　川［成績］      12/14
   01  1 3788 Test
   02  2 3788 Test
   03  3 3788 Test
   S1  2 3788 Test
   S2  3 3788 Test
   F   4 3788 Test
   L1  5 3788 Test
   K1  6 3788 Test
   S0  1 3788 Test
   L0  2 3788 Test
   K0  3 3788 Test
   Z9  4 3788 Test
三　国［成績］      12/14
   01  1 3788 Test
"""
            (input_dir / "k261214.txt").write_text(report, encoding="cp932")

            result = subprocess.run(
                [
                    sys.executable, str(SCRIPT),
                    "--input-dir", str(input_dir),
                    "--candidates", str(candidates),
                    "--windows", str(windows),
                    "--output", str(output),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("decoded_files=1", result.stdout)
            self.assertIn("matched_entry_rows=12", result.stdout)

            with output.open(encoding="utf-8-sig", newline="") as f:
                row = next(csv.DictReader(f))
            self.assertEqual(row["window_status"], "official_page_confirmed")
            self.assertEqual(row["window_evidence_url"], "https://example.test/official")
            self.assertEqual(row["official_result_rows"], "12")
            self.assertEqual(row["counted_starts"], "8")
            self.assertEqual(row["starts_with_finish_1_3"], "3")
            self.assertEqual(row["top3_finish_statuses"], "01:1;02:1;03:1")
            self.assertEqual(row["counted_statuses"], "01:1;02:1;03:1;F:1;K1:1;L1:1;S1:1;S2:1")
            self.assertEqual(row["excluded_statuses"], "K0:1;L0:1;S0:1")
            self.assertEqual(row["unknown_statuses"], "Z9:1")
            self.assertEqual(row["review_status"], "manual_review_required")


    def test_provisional_window_is_not_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            input_dir = base / "input"
            input_dir.mkdir()
            candidates = base / "candidates.csv"
            windows = base / "windows.csv"
            output = base / "output.csv"
            candidates.write_text(
                "venue_code,registration_number,racer_name\n05,3788,Test Racer\n",
                encoding="utf-8",
            )
            windows.write_text(
                "venue_code,start_date,end_date,window_status,evidence_url\n"
                "05,2024-01-01,2026-12-14,provisional,\n",
                encoding="utf-8",
            )
            (input_dir / "k261214.txt").write_text(
                "多　摩　川［成績］ 12/14\n   01  1 3788 Test\n",
                encoding="cp932",
            )
            subprocess.run(
                [
                    sys.executable, str(SCRIPT),
                    "--input-dir", str(input_dir),
                    "--candidates", str(candidates),
                    "--windows", str(windows),
                    "--output", str(output),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            with output.open(encoding="utf-8-sig", newline="") as f:
                row = next(csv.DictReader(f))
            self.assertEqual(row["official_result_rows"], "0")
            self.assertEqual(row["counted_starts"], "0")
            self.assertEqual(row["review_status"], "window_unverified")


if __name__ == "__main__":
    unittest.main()
