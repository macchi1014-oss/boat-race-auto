import json
import unittest

from research.forward_capture_quality import audit_capture


def fixture():
    lanes = "123456"
    combos = [a+b+c for a in lanes for b in lanes if b != a
              for c in lanes if c not in (a, b)]
    ranking = [{"rank": i+1, "combination": c} for i, c in enumerate(combos[:24])]
    probs = {c: 1/120 for c in combos}
    vectors = {}
    for lane in lanes:
        vec = [0.0] * 26
        vec[9] = 0.0
        vec[12 + int(lane)-1] = 1.0
        vectors[lane] = vec
    key = {"date":"2026-12-27","stadium_number":"1","race_number":"1"}
    pred = {**key, "generated_at":"2026-12-27 12:00:00",
            "candidate_ranking_json":json.dumps(ranking)}
    shadow = {**key, "generated_at":"2026-12-27 12:00:00",
              "pl_candidate_probabilities_json":json.dumps(probs),
              "feature_vectors_json":json.dumps(vectors),
              "course_known_count":"6",
              "official_snapshot_captured_at":"2026-12-27T11:40:00+09:00",
              "official_snapshot_minutes_left":"20"}
    result = {**key, "winning_combination":"1-2-3", "payout_yen":"1000"}
    return pred, shadow, result


class ForwardCaptureQualityTests(unittest.TestCase):
    def test_complete_paired_settled_capture_is_eligible(self):
        pred, shadow, result = fixture()
        out = audit_capture([pred], [shadow], [result])
        self.assertEqual(out["eligible_settled_count"], 1)

    def test_card_time_incomplete_inputs_are_rejected(self):
        pred, shadow, result = fixture()
        shadow["course_known_count"] = "0"
        out = audit_capture([pred], [shadow], [result])
        self.assertEqual(out["eligible_settled_count"], 0)
        self.assertEqual(out["rejected"]["incomplete_course_or_exhibition_inputs"], 1)

    def test_unsettled_capture_not_counted_as_evaluation(self):
        pred, shadow, _ = fixture()
        out = audit_capture([pred], [shadow], [])
        self.assertEqual(out["eligible_settled_count"], 0)
        self.assertEqual(out["rejected"]["eligible_but_unsettled"], 1)

    def test_timestamp_mismatch_rejected(self):
        pred, shadow, result = fixture()
        shadow["generated_at"] = "2026-12-27 12:01:00"
        out = audit_capture([pred], [shadow], [result])
        self.assertEqual(out["rejected"]["timestamp_mismatch"], 1)


if __name__ == "__main__":
    unittest.main()
