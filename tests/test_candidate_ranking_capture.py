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


    def test_full_ranking_survives_prediction_csv_and_snapshot_jsonl(self):
        import csv
        import tempfile
        from pathlib import Path

        import main
        import snapshot_storage

        racers = {}
        for lane in range(1, 7):
            racers[str(lane)] = {
                "national_win_rate": float(8 - lane),
                "local_win_rate": float(7 - lane),
                "motor_top_2_percent": float(50 - lane * 3),
                "average_start_timing": float(0.10 + lane * 0.01)
            }
        race = {
            "date": "2099-01-01",
            "closed_at": "2099-01-01T23:59:00+09:00",
            "racers": racers,
            "preview": {"racers": {}}
        }
        result = main.predict_race(race)
        self.assertIsNotNone(result)
        (
            main_text, backup_text, exhibition_count, confidence_score,
            confidence_level, evaluation_summary, evaluation_details,
            missing_metrics, schema_version, lane_scores_json, ranking_json
        ) = result

        prediction = {
            "date": "2099-01-01", "stadium_number": "1", "race_number": "1",
            "closed_at": race["closed_at"],
            "main_candidates": main_text, "backup_candidates": backup_text,
            "confidence_score": confidence_score,
            "evaluation_details": evaluation_details,
            "candidate_ranking_schema_version": schema_version,
            "candidate_lane_scores_json": lane_scores_json,
            "candidate_ranking_json": ranking_json
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            csv_path = root / "predictions.csv"
            old_data_dir = main.DATA_DIR
            old_snapshot_data_dir = snapshot_storage.DATA_DIR
            old_snapshot_root = snapshot_storage.SNAPSHOT_ROOT
            try:
                main.DATA_DIR = str(root)
                snapshot_storage.DATA_DIR = root / "data"
                snapshot_storage.SNAPSHOT_ROOT = root / "data" / "snapshots"

                main.write_csv(str(csv_path), main.PREDICTION_FIELDS, [prediction])
                csv_row = main.read_csv(str(csv_path))[0]
                self.assertEqual(
                    csv_row["candidate_ranking_schema_version"],
                    "legacy_rank_points_full24_v1"
                )
                self.assertEqual(len(json.loads(csv_row["candidate_ranking_json"])), 24)
                self.assertEqual(
                    json.loads(csv_row["candidate_lane_scores_json"]),
                    json.loads(lane_scores_json)
                )

                key = ("2099-01-01", "1", "1")
                main.record_prediction_snapshots(
                    {"1": {"races": {"1": race}}},
                    {key: prediction},
                    __import__("datetime").datetime.now(main.JST)
                )
                snapshots = list(snapshot_storage.iter_snapshot_rows(
                    "race", include_legacy=False, date_filter="20990101"
                ))
                self.assertEqual(len(snapshots), 1)
                saved = snapshots[0]["prediction"]
                self.assertEqual(saved["candidate_ranking_schema_version"], schema_version)
                self.assertEqual(len(json.loads(saved["candidate_ranking_json"])), 24)
                self.assertEqual(
                    json.loads(saved["candidate_lane_scores_json"]),
                    json.loads(lane_scores_json)
                )
            finally:
                main.DATA_DIR = old_data_dir
                snapshot_storage.DATA_DIR = old_snapshot_data_dir
                snapshot_storage.SNAPSHOT_ROOT = old_snapshot_root


if __name__ == "__main__":
    unittest.main()
