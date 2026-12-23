import unittest
from entry_course_destination_conditional_shadow import observations, norm, predict, score

class ConditionalDestinationTests(unittest.TestCase):
    def test_observations_only_changed_courses(self):
        rows=[{"date":"2026-01-01","racer_number":"1","stadium_number":"1","entry_number":"1","course_number":"1"},
              {"date":"2026-01-01","racer_number":"2","stadium_number":"1","entry_number":"2","course_number":"4"}]
        self.assertEqual(len(observations(rows)),1)
        self.assertEqual(observations(rows)[0]["course"],4)

    def test_distribution_excludes_entry_and_sums_one(self):
        p=norm([10,2,3,4,5,6],2)
        self.assertAlmostEqual(sum(p),1.0)
        self.assertEqual(p[1],0.0)

    def test_racer_history_changes_conditional_destination(self):
        hist=[]
        for _ in range(8):
            hist.append({"date":"2026-01-01","racer":"A","venue":"1","entry":2,"course":5})
        day=[{"date":"2026-01-02","racer":"A","venue":"1","entry":2,"course":5}]
        pred=predict(hist,day)[0]
        self.assertGreater(pred["candidate"][4],pred["baseline"][4])

    def test_metrics_count_only_changed_targets(self):
        rows=[{"course":4,"baseline":[.2,0,.2,.2,.2,.2],"candidate":[.1,0,.1,.6,.1,.1]}]
        self.assertEqual(score(rows,"candidate")["top1_percent"],100.0)

if __name__=="__main__": unittest.main()
