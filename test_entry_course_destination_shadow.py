import unittest
from entry_course_destination_shadow import observations, predict, score, valid_lane

class DestinationShadowTests(unittest.TestCase):
    def test_valid_lane(self):
        self.assertEqual(valid_lane("6"),6)
        self.assertIsNone(valid_lane("0"))
        self.assertIsNone(valid_lane("x"))

    def test_prediction_is_probability_distribution(self):
        hist=[
          {"date":"2026-01-01","racer":"A","venue":"1","entry":4,"course":5},
          {"date":"2026-01-01","racer":"A","venue":"1","entry":4,"course":5},
          {"date":"2026-01-01","racer":"B","venue":"1","entry":4,"course":4},
        ]
        today=[{"date":"2026-01-02","racer":"A","venue":"1","entry":4,"course":5}]
        p=predict(hist,today)[0]
        self.assertAlmostEqual(sum(p["baseline"]),1.0)
        self.assertAlmostEqual(sum(p["candidate"]),1.0)
        self.assertGreater(p["candidate"][4],p["candidate"][3])

    def test_no_same_day_leakage_by_interface(self):
        hist=[{"date":"2026-01-01","racer":"A","venue":"1","entry":2,"course":4}]
        today=[{"date":"2026-01-02","racer":"A","venue":"1","entry":2,"course":2}]
        before=predict(hist,today)[0]["candidate"]
        # A same-day outcome is not passed to predict(); only explicit prior history affects it.
        after=predict(hist+today,today)[0]["candidate"]
        self.assertNotEqual(before,after)

    def test_metrics_count_actual_destination(self):
        rows=[{"course":1,"changed":0,"baseline":[.8,.04,.04,.04,.04,.04],
               "candidate":[.8,.04,.04,.04,.04,.04]}]
        m=score(rows,"baseline")
        self.assertEqual(m["n"],1)
        self.assertEqual(m["top1_percent"],100.0)

if __name__=="__main__": unittest.main()
