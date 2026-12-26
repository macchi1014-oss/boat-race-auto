import json
import unittest

from research.forward_capture_quality import audit_capture
from research.legacy_backup_score_audit import build_legacy_backup_score_audit


def fixture():
    lanes = "123456"
    combos = [a+"-"+b+"-"+c for a in lanes for b in lanes if b != a
              for c in lanes if c not in (a, b)]
    ranking = [{"rank": i+1, "combination": c, "score": 100-i} for i, c in enumerate(combos[:24])]
    probs = {c: 1/120 for c in combos}
    vectors = {}
    for lane in lanes:
        vec = [0.0] * 26
        vec[9] = 0.0
        vec[12 + int(lane)-1] = 1.0
        vectors[lane] = vec
    key = {"date":"2026-12-27","stadium_number":"1","race_number":"1",
           "closed_at":"2026-12-27T11:56:00+09:00"}
    backups = ";".join(x["combination"] for x in ranking[3:6])
    ranking_json = json.dumps(ranking)
    pred = {**key, "generated_at":"2026-12-27T11:41:00+09:00",
            "baseline_backup_candidates":backups,
            "candidate_ranking_json":ranking_json,
            "legacy_backup_score_audit_json":build_legacy_backup_score_audit(
                backups, ranking_json)}
    shadow = {**key, "generated_at":"2026-12-27T11:41:00+09:00",
              "pl_candidate_probabilities_json":json.dumps(probs),
              "feature_vectors_json":json.dumps(vectors),
              "course_known_count":"6",
              "official_snapshot_captured_at":"2026-12-27T11:40:00+09:00",
              "official_snapshot_minutes_left":"16"}
    result = {**key, "winning_combination":"1-2-3", "payout_yen":"1000"}
    return pred, shadow, result


class ForwardCaptureQualityTests(unittest.TestCase):
    def test_complete_paired_settled_capture_is_eligible(self):
        pred, shadow, result = fixture()
        out = audit_capture([pred], [shadow], [result])
        self.assertEqual(out["eligible_settled_count"], 1)

    def test_tampered_prediction_time_backup_score_is_rejected(self):
        pred, shadow, result = fixture()
        audit = json.loads(pred["legacy_backup_score_audit_json"])
        audit["tickets"][0]["score"] += 1
        pred["legacy_backup_score_audit_json"] = json.dumps(audit)
        out = audit_capture([pred], [shadow], [result])
        self.assertEqual(out["eligible_settled_count"], 0)
        self.assertEqual(out["rejected"]["invalid_prediction_time_legacy_backup_scores"], 1)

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
        shadow["generated_at"] = "2026-12-27T11:42:00+09:00"
        out = audit_capture([pred], [shadow], [result])
        self.assertEqual(out["rejected"]["timestamp_mismatch"], 1)

    def test_outside_fixed_12_to_20_minute_window_rejected(self):
        pred, shadow, result = fixture()
        shadow["official_snapshot_minutes_left"] = "25"
        out = audit_capture([pred], [shadow], [result])
        self.assertEqual(out["rejected"]["outside_near_deadline_window"], 1)

    def test_duplicate_prediction_key_rejected(self):
        pred, shadow, result = fixture()
        out = audit_capture([pred, dict(pred)], [shadow], [result])
        self.assertEqual(out["eligible_settled_count"], 0)
        self.assertEqual(out["rejected"]["duplicate_prediction_key"], 1)

    def test_prediction_after_deadline_rejected(self):
        pred, shadow, result = fixture()
        pred["generated_at"] = "2026-12-27T11:57:00+09:00"
        shadow["generated_at"] = pred["generated_at"]
        out = audit_capture([pred], [shadow], [result])
        self.assertEqual(out["rejected"]["invalid_prediction_snapshot_order"], 1)


if __name__ == "__main__":
    unittest.main()
