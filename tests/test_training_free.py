import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"scripts"), str(ROOT/"simulator")]
import compare_training_free as run
from mabmf.training_free import assess


class TrainingFree(unittest.TestCase):
    def test_new_annual_prior(self):
        m = np.array([0., .005, .01, .25, .99])
        np.testing.assert_allclose(assess(m, 0, 0, 1)["change"], m)
        self.assertEqual(assess(0., 0, 0, 40)["score"], 0)
        self.assertTrue(assess(.1, 0, 100, 5)["score"] > 0)
        with self.assertRaises(ValueError):
            assess(.2, 0, -1, 1)

    def test_evidence(self):
        one = assess(.01, 0, 0, 1)
        self.assertAlmostEqual(one["score"], .009/.109)
        self.assertGreater(assess(.01, 0, 0, 1, independent=True, agrees=True)["score"], .5)
        self.assertLess(assess(.01, 0, 0, 1, independent=True)["score"], one["score"])
        self.assertLess(assess(.2, 1, 4, 3, True)["score"], assess(.2, 1, 4, 3)["score"])

    def test_shared_features(self):
        x = np.zeros((5,12))
        x[:,1] = np.log(.011)
        x[1:,6] = 1
        x[1,7] = 1
        x[2,10] = 1
        x[3,11] = 1
        x[4,6] = 0
        x[4,8] = 1
        single, independent, copied, unknown, opposed = run.score("rule", x, 1)
        self.assertTrue(opposed < single < independent)
        self.assertEqual(single, copied)
        self.assertEqual(single, unknown)
        np.testing.assert_allclose(run.score("rule", x, 1), run.score("rule", x, np.ones(5)))

    def test_frozen_models(self):
        for model in run.LR.values():
            self.assertEqual(set(model["weights"]), set(run.phase3.FEATURES))
        path = ROOT/"results/phase3/models.json"
        if path.exists():
            saved = json.loads(path.read_text("utf8"))
            for key in run.LR:
                np.testing.assert_allclose(list(run.LR[key]["weights"].values()),
                                           list(saved[key]["weights"].values()), atol=1e-7)
                self.assertAlmostEqual(run.LR[key]["intercept"], saved[key]["intercept"], places=6)

    def test_synthetic_trace_online(self):
        from test_phase3 import PhaseThree
        p = PhaseThree().sample()
        def trace():
            decisions = []
            def predict(x, t):
                values = run.score("rule", x, t)
                decisions.extend(values)
                return values
            run.phase3.replay(p, predict)
            return decisions
        base = trace()
        p.truth.fill(1)
        self.assertEqual(base, trace())

    def test_dated_replay_and_simulator(self):
        import simulate
        pts = [dict(id=1, time=.5, value="A", source="news", correct=True),
               dict(id=2, time=.75, value="B", source="x", correct=False),
               dict(id=3, time=1., value="B", source="y", correct=True)]
        out = simulate.run(pts, .01, .5, 3, 2, policy="training_free")
        json.dumps(out, allow_nan=False)
        self.assertEqual([p["current"] for p in out["points"]], ["A","A","B"])
        self.assertAlmostEqual(out["points"][-1]["belief"],
                               assess(.01, 0, .5, .5, independent=True, agrees=True)["score"])
        events = [dict(id=j, day=day, value=value, slot="s", subject="q",
                       relation="P36", truth=value, true_at_publication=True)
                  for j, (day, value) in enumerate([(1, "A"), (730, "A"), (740, "B")])]
        for m in run.METHODS:
            def replay(stream):
                return [(r["score"], r["stored"]) for r in run.benchmark(stream, m)[1]]
            self.assertEqual(replay(events), replay([dict(e, truth=None, true_at_publication=False)
                                                     for e in events]))


if __name__ == "__main__":
    unittest.main()
