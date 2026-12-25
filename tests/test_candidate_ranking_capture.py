import json
import unittest

from main import build_rank_candidate_ranking, predict_race


class CandidateRankingCaptureTests(unittest.TestCase):
    def test_all_24_ordered_trifectas_are_deterministic(self):
        scores = {"1": 12.0, "2": 10.0, "3": 8.0, "4": 6.0, "5": 4.0, "6": 2.0}
        top_boats, ranking = build_rank_candidate_ranking(scores)

        self.assertEqual(top_boats, ["1", "2", "3", "4"])
        self.assertEqual(len(ranking), 24)
        tickets = [f"{a}-{b}-{c}" for score, a, b, c in ranking]
        self.assertEqual(len(set(tickets)), 24)
        self.assertEqual(tickets[0], "1-2-3")

        expected = sorted(
            ranking,
            key=lambda item: (-item[0], int(item[1]), int(item[2]), int(item[3]))
        )
        self.assertEqual(ranking, expected)

    def test_ties_use_the_existing_lane_number_tiebreak(self):
        scores = {str(lane): 5.0 for lane in range(1, 7)}
        top_boats, ranking = build_rank_candidate_ranking(scores)

        self.assertEqual(top_boats, ["1", "2", "3", "4"])
        self.assertEqual(f"{ranking[0][1]}-{ranking[0][2]}-{ranking[0][3]}", "1-2-3")
        self.assertEqual(len(ranking), 24)

    def test_predict_race_returns_complete_replay_payload(self):
        racers = {}
        for lane in range(1, 7):
            racers[str(lane)] = {
                "national_win_rate": float(8 - lane),
                "local_win_rate": float(7 - lane),
                "motor_top_2_percent": float(50 - lane * 3),
                "average_start_timing": float(0.10 + lane * 0.01)
            }
        race = {"racers": racers, "preview": {"racers": {}}}

        result = predict_race(race)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 11)

        schema_version = result[8]
        lane_scores = json.loads(result[9])
        ranking = json.loads(result[10])

        self.assertEqual(schema_version, "legacy_rank_points_full24_v1")
        self.assertEqual(set(lane_scores), set("123456"))
        self.assertEqual(len(ranking), 24)
        self.assertEqual([row["rank"] for row in ranking], list(range(1, 25)))
        self.assertEqual(len({row["combination"] for row in ranking}), 24)
        self.assertEqual(ranking[0]["combination"], result[0].split(";")[0])

        for row in ranking:
            first, second, third = row["combination"].split("-")
            expected_score = (
                lane_scores[first] * 3
                + lane_scores[second] * 2
                + lane_scores[third]
            )
            self.assertAlmostEqual(row["score"], expected_score)


if __name__ == "__main__":
    unittest.main()
