"""Phase 3 integrity checks. No network, held-out files or model artifacts."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import phase3 as run
import phase3_data as data
import phase3_transfer as transfer


class PhaseThree(unittest.TestCase):
    def sample(self, seed=data.TRAIN_SEED, scenario="base"):
        small = np.repeat(np.array([[.01, .25], [.13, .85], [.33, .85]]), 120, axis=0).T
        with patch.object(data, "population", return_value=small):
            return data.simulate(seed, scenario=scenario)

    def test_independent_panels_and_paired_stress(self):
        p = self.sample()
        for seed in (data.CALIBRATION_SEED, data.EVAL_SEED, data.REPLICATION_SEED):
            self.assertFalse(np.intersect1d(p.entity, self.sample(seed).entity).size)
        shifted = self.sample(scenario="reversed")
        np.testing.assert_array_equal(p.truth, shifted.truth)
        np.testing.assert_array_equal(p.claim, shifted.claim)
        self.assertTrue((p.rate != shifted.rate).any())
        copied = p.provenance == 2
        self.assertTrue(copied.any())
        np.testing.assert_array_equal(p.claim[copied], p.earlier[copied])

    def test_fixed_features_precede_audit(self):
        panel = self.sample()
        i, x, y, t = run.replay(panel)
        panel.truth[-1] = 999
        ii, xx, yy, tt = run.replay(panel)
        for a,b in ((i,ii),(x,xx),(t,tt)):
            np.testing.assert_array_equal(a, b)
        self.assertTrue((y != yy).any())

    def test_online_state_independent_of_labels(self):
        panel = self.sample()
        model = dict(intercept=-1, weights={k: .4 for k in run.FEATURES})
        with patch.object(run, "predict", wraps=run.predict) as predict:
            run.replay(panel, model)
            before = [a.args[1] for a in predict.call_args_list]
            predict.reset_mock()
            panel.truth.fill(1)
            run.replay(panel, model)
            self.assertEqual(len(before), predict.call_count)
            for x, call in zip(before, predict.call_args_list):
                np.testing.assert_array_equal(x, call.args[1])

    def test_ablation_and_serialization(self):
        _, x, y, _ = run.replay(self.sample())
        models = json.loads(json.dumps(run.fit(x,y)))
        for name, model in models.items():
            hidden = [j for j in range(x.shape[1]) if j not in run.MODELS[name]]
            changed = x.copy()
            changed[:,hidden] += 2
            np.testing.assert_array_equal(run.predict(model,x), run.predict(model,changed))
            self.assertTrue(np.isfinite(run.predict(model,x)).all())

    def test_raw_pool_excludes_benchmark_dev(self):
        path = ROOT / "data/processed/wikidata-synthetic-v2/dev/stream.json"
        subjects = {r["subject"] for r in json.loads(path.read_text("utf8"))["episodes"]}
        raw = data.raw_pool()
        self.assertTrue(len(raw) > 6000)
        self.assertFalse(subjects.intersection(r[0] for r in raw))

    def test_paired_resampling(self):
        result = list(run.paired(np.repeat(np.arange(40), 2), [np.zeros(80)], np.ones(80)))
        self.assertEqual(result, [(0.,0.,0.)])

    def test_calendar_prior_excludes_self_and_future(self):
        p = data.wikidata()
        _, _, folds = transfer.crossfit(p)
        t, i = np.nonzero(p.observed)
        years = p.first_year[i] + t
        rates = transfer.past_only(p, folds)[t, i]
        for j in range(0, len(t), 1009):
            mask = ((years < years[j]) & (folds[i] != folds[i[j]]) &
                    (p.group[i] == p.group[i[j]]))
            self.assertNotIn(p.entity[i[j]], p.entity[i[mask]])
            changes = (p.truth[t[mask],i[mask]] != p.truth[t[mask]-1,i[mask]]).sum()
            expected = (100*p.rate[i[j]] + changes)/(100 + mask.sum())
            self.assertAlmostEqual(expected, rates[j])


if __name__ == "__main__":
    unittest.main()
