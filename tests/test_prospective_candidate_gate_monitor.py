import unittest
from prospective_candidate_gate_monitor import evaluate, eligible


LOCK = {
    "locked_at": "2027-01-02T04:30:00+09:00",
    "eligible_from_date": "2027-01-02",
    "allowed_baseline_sources": ["race_snapshot"],
    "eligibility": {"entry_course_mismatch_count_min": 2},
    "evaluation": {"minimum_independent_dates_before_stability_review": 8},
}


def row(**updates):
    base = {
        "date": "2027-01-02",
        "snapshot_at": "2027-01-02T04:31:00+09:00",
        "baseline_source": "race_snapshot",
        "entry_course_mismatch_count": "2",
        "exhibition_best_lane": "5",
        "baseline_main_first_lanes": "1;2;3",
        "baseline_hit": "0",
        "baseline_return": "0",
        "limited1_hit": "1",
        "limited1_return": "1200",
    }
    base.update(updates)
    return base


class ProspectiveCandidateGateTests(unittest.TestCase):
    def test_frozen_gate_accepts_post_lock_complete_candidate(self):
        self.assertTrue(eligible(row(), LOCK))

    def test_rejects_snapshot_before_lock(self):
        self.assertFalse(eligible(row(snapshot_at="2027-01-02T04:29:59+09:00"), LOCK))

    def test_rejects_fastest_lane_already_in_main_first_three(self):
        self.assertFalse(eligible(row(exhibition_best_lane="2"), LOCK))

    def test_rejects_csv_fallback_baseline(self):
        self.assertFalse(eligible(row(baseline_source="predictions_csv"), LOCK))

    def test_rejects_incomplete_main_first_lanes(self):
        self.assertFalse(eligible(row(baseline_main_first_lanes="1;2"), LOCK))

    def test_empty_prospective_cohort_waits_without_failure(self):
        report, details = evaluate([row(snapshot_at="2027-01-02T04:29:00+09:00")], LOCK)
        self.assertEqual(report["counts"]["eligible_settled_races"], 0)
        self.assertEqual(report["status"], "waiting_for_new_eligible_settled_races")
        self.assertFalse(report["stability_review_ready"])
        self.assertEqual(details, [])

    def test_evaluation_uses_fixed_six_ticket_stake(self):
        report, _ = evaluate([row()], LOCK)
        self.assertEqual(report["baseline"]["stake_yen"], 600)
        self.assertEqual(report["one_backup_slot"]["stake_yen"], 600)
        self.assertEqual(report["baseline"]["hits"], 0)
        self.assertEqual(report["one_backup_slot"]["hits"], 1)


if __name__ == "__main__":
    unittest.main()
