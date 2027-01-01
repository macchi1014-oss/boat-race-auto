import unittest

from limited_slot_late_refresh_analysis import (
    build_evaluation_rows,
    limited_slot_candidates,
    evaluate,
)


class LimitedSlotCandidateTests(unittest.TestCase):
    def setUp(self):
        self.main = "1-2-3;1-3-2;2-1-3"
        self.backup = "2-3-1;3-1-2;3-2-1"
        self.shadow = "4-1-2;5-1-2;6-1-2"

    def test_one_slot_preserves_main_three_and_first_two_backups(self):
        picks = limited_slot_candidates(self.main, self.backup, self.shadow, 1)
        self.assertEqual(picks, ["1-2-3", "1-3-2", "2-1-3", "2-3-1", "3-1-2", "4-1-2"])
        self.assertEqual(len(set(picks)), 6)

    def test_two_slots_preserves_main_three_and_first_backup(self):
        picks = limited_slot_candidates(self.main, self.backup, self.shadow, 2)
        self.assertEqual(picks, ["1-2-3", "1-3-2", "2-1-3", "2-3-1", "4-1-2", "5-1-2"])
        self.assertEqual(len(set(picks)), 6)

    def test_fallback_keeps_six_unique_tickets_when_shadow_duplicates(self):
        picks = limited_slot_candidates(self.main, self.backup, "1-2-3;1-3-2;2-1-3", 2)
        self.assertEqual(picks, ["1-2-3", "1-3-2", "2-1-3", "2-3-1", "3-1-2", "3-2-1"])

    def test_rejects_invalid_baseline_ticket_sets(self):
        self.assertEqual(limited_slot_candidates(self.main, "2-3-1;1-2-3;3-2-1", self.shadow, 1), [])
        self.assertEqual(limited_slot_candidates(self.main, self.backup, self.shadow, 3), [])

    def test_evaluation_uses_latest_current_source_and_excludes_legacy(self):
        rows = [
            {
                "date": "2027-01-01", "stadium_number": "1", "race_number": "1",
                "baseline_source": "race_snapshot", "snapshot_at": "2027-01-01T08:01:00+09:00",
                "baseline_generated_at": "2027-01-01T08:00:00+09:00", "minutes_left": "10",
                "baseline_main_candidates": self.main, "baseline_backup_candidates": self.backup,
                "shadow_backup_candidates": self.shadow, "winning_combination": "4-1-2",
                "payout_yen": "1500", "baseline_hit": "0", "baseline_return_yen": "0",
            },
            {
                "date": "2027-01-01", "stadium_number": "1", "race_number": "1",
                "baseline_source": "race_snapshot", "snapshot_at": "2027-01-01T08:02:00+09:00",
                "baseline_generated_at": "2027-01-01T08:00:30+09:00", "minutes_left": "9",
                "baseline_main_candidates": self.main, "baseline_backup_candidates": self.backup,
                "shadow_backup_candidates": self.shadow, "winning_combination": "4-1-2",
                "payout_yen": "1500", "baseline_hit": "0", "baseline_return_yen": "0",
            },
            {
                "date": "2027-01-01", "stadium_number": "1", "race_number": "1",
                "baseline_source": "", "snapshot_at": "2027-01-01T08:03:00+09:00",
                "baseline_generated_at": "2027-01-01T08:00:45+09:00", "minutes_left": "8",
                "baseline_main_candidates": self.main, "baseline_backup_candidates": self.backup,
                "shadow_backup_candidates": self.shadow, "winning_combination": "4-1-2",
                "payout_yen": "1500", "baseline_hit": "0", "baseline_return_yen": "0",
            },
        ]
        report, evaluated = evaluate(rows)
        self.assertEqual(report["counts"]["current_policy_unique_races"], 1)
        self.assertEqual(report["counts"]["settled_paired_races"], 1)
        self.assertEqual(report["overall"]["limited_one_backup_slot"]["hits"], 1)
        self.assertEqual(report["overall"]["limited_two_backup_slots"]["hits"], 1)
        self.assertEqual(len(evaluated), 1)


if __name__ == "__main__":
    unittest.main()
