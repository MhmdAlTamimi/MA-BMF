import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import compare_baselines as b
from phase3_data import Panel


class Baselines(unittest.TestCase):
    def test_latest_and_retain(self):
        events, _ = b.frozen.benchmark_inputs()
        _, latest = b.frozen.benchmark(events, lambda x,t:b.decide("latest",x,t), vote=True)
        _, retain = b.frozen.benchmark(events, lambda x,t:b.decide("retain",x,t), vote=True)
        first = {}
        for event, a, r in zip(events, latest, retain):
            self.assertEqual(a["stored"], event["value"])
            self.assertEqual(r["stored"], first.setdefault(event["slot"],event["value"]))

    def test_vote_remembers_refused_reports_and_expires(self):
        values = ["A", "B", "B", "C", "D", "A"]
        events = [dict(id=j, day=j, value=v, slot="slot", subject="s", relation="P36",
                       truth=v, true_at_publication=True) for j,v in enumerate(values)]
        _, trace = b.frozen.benchmark(events, lambda x,t:b.decide("vote",x,t), vote=True)
        self.assertEqual([r["stored"] for r in trace], ["A","A","B","B","B","B"])

    def test_unobserved_years_do_not_vote(self):
        def column(values):
            return np.array(values)[:,None]
        p = Panel(np.array([.01]),column([1,1,1,1,1]),column([False,False,True,True,True]),
                  column([0,2,2,3,4]),column([0,2,0,3,0]),column([0,2,0,2,0]),
                  np.array([10]),np.array([[.01,.25]]))
        _, x, _, _ = b.phase3.replay(p, vote=True)
        self.assertEqual(b.decide("vote",x,0).tolist(), [False,True,False])

    def test_match_previous_results(self):
        tables = {k:[] for k in ("summary","paired","conflicts","online")}
        b.benchmark(tables)
        scores = {r["method"]:(r["correct"],r["right"]) for r in tables["summary"]}
        self.assertEqual(scores["rule"], (66,276))
        self.assertEqual(scores["full"], (64,280))
        self.assertEqual(scores["latest"], (57,280))


if __name__ == "__main__":
    unittest.main()
