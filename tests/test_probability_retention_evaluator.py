import unittest

from research.probability_retention_evaluator import evaluate_probability_retention


def make_probabilities():
    # Valid normalized 120-combination payload; chosen values are adjusted below.
    import itertools
    combos = ["-".join(x) for x in itertools.permutations("123456", 3)]
    values = {combo: 1 / 120 for combo in combos}
    values["1-2-3"] = 0.10
    values["1-2-4"] = 0.08
    values["1-3-2"] = 0.07
    values["2-1-3"] = 0.06
    values["3-1-2"] = 0.05
    values["4-1-2"] = 0.04
    values["5-1-2"] = 0.03
    values["6-1-2"] = 0.02
    total = sum(values.values())
    return {k: v / total for k, v in values.items()}


class ProbabilityRetentionEvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.probs = make_probabilities()
        self.probability_rows = [{
            "date": "2026-12-27", "stadium_number": "1", "race_number": "1",
            "main_candidates": "1-2-3;1-2-4;1-3-2",
            "backup_candidates": "2-1-3;3-1-2;4-1-2",
            "pl_candidate_probabilities_json": __import__("json").dumps(self.probs),
        }]
        legacy_rank = [
            {"rank": 1, "combination": "5-1-2"},
            {"rank": 2, "combination": "6-1-2"},
        ]
        self.legacy_rows = [{
            "date": "2026-12-27", "stadium_number": "1", "race_number": "1",
            "candidate_ranking_json": __import__("json").dumps(legacy_rank),
        }]
        self.result_rows = [{
            "date": "2026-12-27", "stadium_number": "1", "race_number": "1",
            "winning_combination": "5-1-2", "payout_yen": "10000",
        }]

    def test_threshold_gates_candidate_probability_relative_to_replaced_backup(self):
        result = evaluate_probability_retention(
            self.probability_rows, self.legacy_rows, self.result_rows,
            thresholds=(0.25, 1.00),
        )
        low = result["thresholds"]["0.25"]
        strict = result["thresholds"]["1.0"]
        self.assertEqual(low["swaps"], 1)
        self.assertEqual(low["hits"], 1)
        self.assertEqual(strict["swaps"], 0)
        self.assertEqual(strict["hits"], 0)
        self.assertEqual(result["baseline"]["hits"], 0)

    def test_bom_prefixed_race_key_headers_are_normalized(self):
        probability = dict(self.probability_rows[0])
        probability["\\ufeffdate"] = probability.pop("date")
        legacy = dict(self.legacy_rows[0])
        legacy["\\ufeffdate"] = legacy.pop("date")
        result = dict(self.result_rows[0])
        result["\\ufeffdate"] = result.pop("date")
        evaluated = evaluate_probability_retention(
            [probability], [legacy], [result], thresholds=(0.25,),
        )
        self.assertEqual(evaluated["eligible_races"], 1)
        self.assertEqual(evaluated["thresholds"]["0.25"]["hits"], 1)

    def test_unsettled_rows_are_not_used(self):
        result = evaluate_probability_retention(
            self.probability_rows, self.legacy_rows, [],
        )
        self.assertEqual(result["eligible_races"], 0)
        self.assertEqual(result["rejected_rows"]["not_settled_yet"], 1)

    def test_malformed_probability_payload_is_rejected(self):
        row = dict(self.probability_rows[0], pl_candidate_probabilities_json="{}")
        result = evaluate_probability_retention(
            [row], self.legacy_rows, self.result_rows,
        )
        self.assertEqual(result["eligible_races"], 0)
        self.assertEqual(result["rejected_rows"]["invalid_probability_payload"], 1)


if __name__ == "__main__":
    unittest.main()
