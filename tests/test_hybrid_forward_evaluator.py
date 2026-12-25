import json
import unittest

from research.hybrid_forward_evaluator import evaluate


class HybridForwardEvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.pl = [{
            "date": "2026-12-27", "stadium_number": "1", "race_number": "1",
            "main_candidates": "2-1-3;2-3-1;3-1-2",
            "backup_candidates": "1-2-3;1-3-2;1-4-2",
            "course_known_count": "6",
        }]
        ranking = [
            {"rank": 1, "combination": "1-2-3", "first_lane": "1"},
            {"rank": 2, "combination": "1-3-2", "first_lane": "1"},
            {"rank": 3, "combination": "2-1-3", "first_lane": "2"},
            {"rank": 4, "combination": "2-3-1", "first_lane": "2"},
            {"rank": 5, "combination": "3-2-1", "first_lane": "3"},
            {"rank": 6, "combination": "4-2-1", "first_lane": "4"},
            {"rank": 7, "combination": "5-2-1", "first_lane": "5"},
            {"rank": 8, "combination": "6-2-1", "first_lane": "6"},
        ]
        # Complete the required 24-row shape with valid unique ordered triples.
        used = {item["combination"] for item in ranking}
        for a in "123456":
            for b in "123456":
                for c in "123456":
                    combo = f"{a}-{b}-{c}"
                    if a != b and a != c and b != c and combo not in used:
                        ranking.append({"rank": len(ranking) + 1, "combination": combo, "first_lane": a})
                        used.add(combo)
                    if len(ranking) == 24:
                        break
                if len(ranking) == 24:
                    break
            if len(ranking) == 24:
                break
        self.legacy = [{
            "date": "2026-12-27", "stadium_number": "1", "race_number": "1",
            "candidate_ranking_schema_version": "legacy_rank_points_full24_v1",
            "candidate_ranking_json": json.dumps(ranking),
        }]
        self.results = [{
            "date": "2026-12-27", "stadium_number": "1", "race_number": "1",
            "winning_combination": "3-2-1", "payout_yen": "2500",
        }]

    def test_paired_comparison_uses_fixed_six_slot_accounting(self):
        report = evaluate(self.pl, self.legacy, self.results)
        self.assertEqual(report["eligible_races"], 1)
        self.assertEqual(report["strategies"]["A_pl_main_plus_pl_backup"]["stake_yen"], 600)
        self.assertEqual(report["strategies"]["B_pl_main_plus_legacy_backup_dedup"]["stake_yen"], 600)
        self.assertEqual(report["strategies"]["B_pl_main_plus_legacy_backup_dedup"]["hits"], 1)
        self.assertEqual(report["strategies"]["B_pl_main_plus_legacy_backup_dedup"]["return_yen"], 2500)

    def test_join_excludes_unmatched_races(self):
        report = evaluate(self.pl, [], self.results)
        self.assertEqual(report["eligible_races"], 0)
        self.assertEqual(report["joined_races"], 0)

    def test_rejects_duplicate_ranking_combinations(self):
        broken = [dict(row) for row in self.legacy]
        ranking = json.loads(broken[0]["candidate_ranking_json"])
        ranking[1]["combination"] = ranking[0]["combination"]
        broken[0]["candidate_ranking_json"] = json.dumps(ranking)
        report = evaluate(self.pl, broken, self.results)
        self.assertEqual(report["eligible_races"], 0)
        self.assertIn("legacy ranking contains duplicate combinations", report["skipped_rows"])

    def test_rejects_duplicate_race_keys_in_source(self):
        with self.assertRaisesRegex(ValueError, "Duplicate probability prediction race keys"):
            evaluate(self.pl + self.pl, self.legacy, self.results)

    def test_rejects_unknown_ranking_schema(self):
        broken = [dict(row) for row in self.legacy]
        broken[0]["candidate_ranking_schema_version"] = "unknown"
        report = evaluate(self.pl, broken, self.results)
        self.assertEqual(report["eligible_races"], 0)
        self.assertTrue(any("unsupported legacy ranking schema" in reason for reason in report["skipped_rows"]))


if __name__ == "__main__":
    unittest.main()
