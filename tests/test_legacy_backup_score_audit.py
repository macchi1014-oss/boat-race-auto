import json
import unittest

from research.legacy_backup_score_audit import (
    build_legacy_backup_score_audit,
    validate_legacy_backup_score_audit,
)


class LegacyBackupScoreAuditTests(unittest.TestCase):
    def setUp(self):
        self.ranking = [
            {"rank": i + 1, "combination": f"{a}-{b}-{c}", "score": 100-i}
            for i, (a, b, c) in enumerate([
                (a, b, c) for a in "1234" for b in "1234" for c in "1234"
                if len({a, b, c}) == 3
            ][:24])
        ]
        self.backups = ";".join(x["combination"] for x in self.ranking[3:6])
        self.prediction = {
            "baseline_backup_candidates": self.backups,
            "candidate_ranking_json": json.dumps(self.ranking),
        }

    def test_builds_exact_scores_and_ranks_for_three_legacy_backups(self):
        payload = build_legacy_backup_score_audit(
            self.backups, json.dumps(self.ranking)
        )
        self.prediction["legacy_backup_score_audit_json"] = payload
        audit = json.loads(payload)
        self.assertEqual(audit["schema_version"], "legacy_backup_score_audit_v1")
        self.assertEqual([x["combination"] for x in audit["tickets"]],
                         self.backups.split(";"))
        self.assertTrue(validate_legacy_backup_score_audit(self.prediction))

    def test_rejects_missing_backup_from_ranking(self):
        self.assertEqual(
            build_legacy_backup_score_audit("6-5-4;6-5-3;6-4-3",
                                            json.dumps(self.ranking)),
            "",
        )

    def test_rejects_tampered_score(self):
        payload = build_legacy_backup_score_audit(
            self.backups, json.dumps(self.ranking)
        )
        self.prediction["legacy_backup_score_audit_json"] = payload
        audit = json.loads(payload)
        audit["tickets"][0]["score"] += 1
        self.prediction["legacy_backup_score_audit_json"] = json.dumps(audit)
        self.assertFalse(validate_legacy_backup_score_audit(self.prediction))


if __name__ == "__main__":
    unittest.main()
