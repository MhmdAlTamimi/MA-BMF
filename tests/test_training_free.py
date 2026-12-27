import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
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


if __name__ == "__main__":
    unittest.main()
