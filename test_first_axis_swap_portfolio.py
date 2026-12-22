import unittest

import first_axis_swap_portfolio as axis


class FirstAxisSwapPortfolioTests(unittest.TestCase):
    def test_candidate_has_six_unique_tickets_with_requested_axis(self):
        scores = {"1": 30, "2": 28, "3": 25, "4": 22, "5": 20, "6": 18}
        ranked = ["1", "2", "3", "4", "5", "6"]
        tickets = axis.candidate_tickets(scores, ranked, "2")
        self.assertEqual(len(tickets), 6)
        self.assertEqual(len(set(tickets)), 6)
        self.assertTrue(all(x.split("-")[0] == "2" for x in tickets[:3]))
        self.assertTrue(all(x.split("-")[0] != "2" for x in tickets[3:]))

    def test_ticket_parser_rejects_duplicate_or_malformed_tickets(self):
        self.assertIsNone(axis.parse_tickets("1-2-3;1-3-2;1-2-4", "1-2-3;2-3-1;2-1-4"))
        self.assertIsNone(axis.parse_tickets("1-2-3;1-3-2;1-2-4", "2-1-3;2-3-1;2-1-4"))

    def test_ticket_hit_uses_exact_trifecta_string(self):
        self.assertTrue(axis.ticket_hits(["1-2-3", "1-3-2"], ["1", "2", "3"]))
        self.assertFalse(axis.ticket_hits(["1-2-3"], ["2", "1", "3"]))

    def test_lane_one_rule_keeps_axis_and_other_lanes_switch_to_runner_up(self):
        ranked = ["3", "1", "2", "4", "5", "6"]
        self.assertEqual("3", axis.selected_axis_for_rule("1", ranked))
        self.assertEqual("1", axis.selected_axis_for_rule("3", ranked))


if __name__ == "__main__":
    unittest.main()
