import unittest

from research.hybrid_candidate_policy import (
    POLICY_VERSION,
    build_hybrid_portfolio,
    score_six_ticket_portfolio,
)


class HybridCandidatePolicyTests(unittest.TestCase):
    def setUp(self):
        # Legacy top axis is 1. The top-ranked eligible backup (2-1-3)
        # overlaps PL main, so the next-ranked eligible ticket must replace it.
        self.ranking = [
            {"rank": 1, "combination": "1-2-3", "first_lane": "1"},
            {"rank": 2, "combination": "1-3-2", "first_lane": "1"},
            {"rank": 3, "combination": "2-1-3", "first_lane": "2"},
            {"rank": 4, "combination": "2-3-1", "first_lane": "2"},
            {"rank": 5, "combination": "3-2-1", "first_lane": "3"},
            {"rank": 6, "combination": "4-2-1", "first_lane": "4"},
            {"rank": 7, "combination": "5-2-1", "first_lane": "5"},
        ]
        self.pl_main = ["2-1-3", "2-3-1", "3-1-2"]

    def test_replaces_main_overlap_and_returns_six_distinct_tickets(self):
        result = build_hybrid_portfolio(self.pl_main, self.ranking)
        self.assertEqual(result["policy_version"], POLICY_VERSION)
        self.assertEqual(result["backup_candidates"], ["3-2-1", "4-2-1", "5-2-1"])
        self.assertEqual(len(result["all_candidates"]), 6)
        self.assertEqual(len(set(result["all_candidates"])), 6)
        self.assertEqual(result["skipped_main_overlap"], 2)
        self.assertEqual(result["skipped_legacy_axis"], 2)

    def test_scoring_counts_one_payout_and_six_stakes(self):
        result = build_hybrid_portfolio(self.pl_main, self.ranking)
        scored = score_six_ticket_portfolio(result, "4-2-1", 12500)
        self.assertEqual(scored, {
            "hit": 1, "stake_yen": 600, "return_yen": 12500,
            "profit_yen": 11900, "roi_percent": 2083.33
        })

    def test_miss_is_minus_six_hundred_yen(self):
        result = build_hybrid_portfolio(self.pl_main, self.ranking)
        scored = score_six_ticket_portfolio(result, "6-5-4", 99999)
        self.assertEqual(scored["hit"], 0)
        self.assertEqual(scored["return_yen"], 0)
        self.assertEqual(scored["profit_yen"], -600)

    def test_rejects_duplicate_or_incomplete_main_tickets(self):
        with self.assertRaises(ValueError):
            build_hybrid_portfolio(["1-2-3", "1-2-3", "2-3-4"], self.ranking)

    def test_rejects_portfolio_with_invalid_ticket(self):
        bad = [dict(item) for item in self.ranking]
        bad[2]["combination"] = "2-2-3"
        with self.assertRaises(ValueError):
            build_hybrid_portfolio(self.pl_main, bad)


if __name__ == "__main__":
    unittest.main()
