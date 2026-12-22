import unittest
from unittest.mock import patch

import official_beforeinfo_ablation as ablation


class OfficialBeforeinfoControlTests(unittest.TestCase):
    def test_control_strips_existing_official_fields_before_scoring(self):
        race = {
            "racers": {str(i): {"lane": i} for i in range(1, 7)},
            "preview": {"racers": {
                str(i): {
                    "exhibition_time": 6.70 + i / 100,
                    "course_number": i,
                    "start_timing": 0.15,
                }
                for i in range(1, 7)
            }},
        }
        snapshot = {"boats": {
            str(i): {"exhibition_time": 6.50, "course_number": 6}
            for i in range(1, 7)
        }}
        captured = {}

        def fake_overlay(model_race, filtered):
            captured["race"] = model_race
            captured["snapshot"] = filtered
            return model_race

        picks = ("1-2-3;1-3-2;1-2-4", "2-1-3;2-3-1;2-1-4")
        with patch.object(ablation.engine, "race_with_official_beforeinfo", side_effect=fake_overlay), \
             patch.object(ablation.engine, "predict_race", return_value=(picks[0], picks[1], 0, 0, "", "", "{}", "")):
            result = ablation.variant_picks(race, snapshot, ())

        self.assertEqual(result, picks)
        for boat in captured["race"]["preview"]["racers"].values():
            self.assertNotIn("exhibition_time", boat)
            self.assertNotIn("course_number", boat)
        for boat in captured["snapshot"]["boats"].values():
            self.assertEqual(boat, {})

    def test_treatment_injects_only_requested_field(self):
        race = {
            "racers": {str(i): {"lane": i} for i in range(1, 7)},
            "preview": {"racers": {
                str(i): {"exhibition_time": 6.8, "course_number": i}
                for i in range(1, 7)
            }},
        }
        snapshot = {"boats": {
            str(i): {"exhibition_time": 6.5, "course_number": 6}
            for i in range(1, 7)
        }}
        captured = {}

        def fake_overlay(model_race, filtered):
            captured["race"] = model_race
            captured["snapshot"] = filtered
            return model_race

        picks = ("1-2-3;1-3-2;1-2-4", "2-1-3;2-3-1;2-1-4")
        with patch.object(ablation.engine, "race_with_official_beforeinfo", side_effect=fake_overlay), \
             patch.object(ablation.engine, "predict_race", return_value=(picks[0], picks[1], 0, 0, "", "", "{}", "")):
            ablation.variant_picks(race, snapshot, ("exhibition_time",))

        self.assertEqual(captured["snapshot"]["boats"]["1"], {"exhibition_time": 6.5})
        self.assertNotIn("exhibition_time", captured["race"]["preview"]["racers"]["1"])
        self.assertNotIn("course_number", captured["race"]["preview"]["racers"]["1"])

    def test_recompute_variants_rebuilds_all_four_arms_in_paired_order(self):
        picks = ("1-2-3;1-3-2;1-2-4", "2-1-3;2-3-1;2-1-4")
        with patch.object(ablation, "variant_picks", return_value=picks) as scorer:
            result = ablation.recompute_variants({"racers": {}}, {"boats": {}})

        self.assertEqual(
            [call.args[2] for call in scorer.call_args_list],
            [(), ("exhibition_time",), ("course_number",), ("course_number", "exhibition_time")],
        )
        self.assertEqual(set(result), {"recomputed_control", "exhibition_only", "course_only", "both"})
        self.assertTrue(all(value == picks for value in result.values()))


if __name__ == "__main__":
    unittest.main()
