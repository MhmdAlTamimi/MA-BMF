import unittest
from dataclasses import replace
from pathlib import Path
from ..schemas import Disclosure, Observation, read_rows
from ..resolver.engine import inputs, decisions
from ..resolver.policy import Config
from ..resolver.ledger import Ledger
from ..resolver.metrics import aggregate, score
from ..resolver.statistics import frontier
from ..resolver.__main__ import verify_code
from .fixtures import at, cases, report, world


class Regression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events, cls.days, cls.cache = inputs("data/phase3/v1/fixtures/visible")

    def trace(self, name, **kwargs):
        return decisions(
            cases()[name], self.days[:6], self.cache, Config("refine", **kwargs)
        )

    def test_authored_contract(self):
        for name in cases():
            with self.subTest(name=name):
                self.assertEqual(world(name)["history_id"], name)

    def test_I01_expiry(self):
        tr = self.trace("I01_expiry")
        self.assertEqual((tr[-1]["at"], tr[-1]["value"]), (at(1, 12), None))
        h = world("I01_expiry")
        self.assertEqual(score(h, tr, {"R1": cases()["I01_expiry"][0]})["correct"], 0.5)

    def test_I01_activation(self):
        self.assertEqual(
            [(r["at"], r["value"]) for r in self.trace("I01_activation")],
            [(at(), None), (at(1, 12), "B")],
        )

    def test_I01_multiple(self):
        self.assertEqual(
            [(r["at"], r["value"]) for r in self.trace("I01_multiple")],
            [(at(), None), (at(1, 12), "B"), (at(1, 16), None)],
        )

    def test_I01_simultaneous(self):
        tr = self.trace("I01_simultaneous")
        self.assertEqual([x["trigger"] for x in tr], ["R1", "boundary", "R2"])
        self.assertEqual(tr[-1]["value"], "B")

    def test_I01_disclosure_at_activation(self):
        o = cases()["I01_activation"][0]
        amendment = Disclosure("1.0", "note", "R1", at(1, 12), "O", None, at())
        tr = decisions([o, amendment], self.days[:2], self.cache, Config("x"))
        self.assertEqual([r["trigger"] for r in tr], ["R1", "boundary", "note"])

    def test_I01_cancel(self):
        self.assertTrue(all(r["value"] is None for r in self.trace("I01_cancel")))

    def test_I01_fractional(self):
        tr = decisions(
            [report(1)],
            self.days[:5],
            self.cache,
            Config("x", days=1.5, exact_expiry=True),
        )
        self.assertEqual(tr[-1]["at"], at(2, 12))

    def test_I01_fractional_aggregation(self):
        trace = self.trace("I01_expiry")
        row = score(world("I01_expiry"), trace, {"R1": cases()["I01_expiry"][0]})
        totals = aggregate([row])
        self.assertEqual(totals["correct"], 0.5)
        self.assertEqual(totals["unresolved"], 5.5)
        self.assertEqual(totals["known_days"], 6)
        self.assertEqual(totals["conditional_accuracy"], 1)

    def test_I02_root(self):
        for grouping in ("origin", "root", "document", "bounded_root"):
            self.assertIsNone(self.trace("I02_root", grouping=grouping)[-1]["value"])

    def test_I02_chain(self):
        r = self.trace("I02_chain")[-1]
        self.assertEqual(r["excluded"]["R3"], "withdrawn_ancestor")
        self.assertIsNone(r["value"])

    def test_I02_copy_only(self):
        self.assertEqual(list(self.trace("I02_copy")[-1]["eligible"]), ["R1"])

    def test_I02_independent(self):
        self.assertEqual(list(self.trace("I02_independent")[-1]["eligible"]), ["R4"])

    def test_I02_late(self):
        tr = self.trace("I02_late")
        self.assertEqual(tr[-2]["value"], "A")
        self.assertIsNone(tr[-1]["value"])
        self.assertEqual(tr[-1]["excluded"]["R2"], "withdrawn_ancestor")

    def test_I02_correction(self):
        self.assertEqual(
            [r["value"] for r in self.trace("I02_correction")], ["A", "A", "B", None]
        )

    def test_I02_malformed(self):
        ledger = Ledger("Example|P169")
        for row in cases()["I02_root"][:2]:
            ledger.append(row)
        with self.assertRaises(ValueError):
            ledger.append(Disclosure("1.0", "late", "R1", at(2), "O", "R2", at()))
        with self.assertRaises(ValueError):
            ledger.append(report(3, "B", copied_from="R1"))
        with self.assertRaises(ValueError):
            ledger.append(report(3, copied_from="unseen"))
        self.assertEqual(len(ledger.records), 2)

    def test_I03_grouping(self):
        for group, count in [
            ("origin", 1),
            ("root", 2),
            ("document", 2),
            ("bounded_root", 1),
        ]:
            self.assertEqual(
                self.trace("I03_distinct", grouping=group)[-1]["scores"]["A"], count
            )
        self.assertEqual(self.trace("I02_root", grouping="root")[1]["scores"]["A"], 1)

    def test_I03_missing(self):
        self.assertEqual(
            self.trace("I03_unknown", grouping="root")[-1]["scores"]["A"], 2
        )
        self.assertEqual(
            self.trace("I03_unknown", unknown="exclude")[-1]["scores"]["A"], 1
        )
        self.assertEqual(self.trace("I03_unknown", masked=True)[-1]["scores"]["A"], 2)

    def test_I04_entry(self):
        for entry, first, last in (
            ("D0", "A", "B"),
            ("D1", None, None),
            ("D2", "A", None),
            ("D3", "A", None),
        ):
            tr = self.trace("I04_gap", entry=entry)
            self.assertEqual((tr[0]["value"], tr[-1]["value"]), (first, last))
        self.assertEqual(self.trace("I04_gap")[-1]["entry_cause"], "valid_end")

    def test_I04_recovery(self):
        rows = cases()["I04_gap"] + [report(3, "B", day=4, origin="O3")]
        tr = decisions(rows, self.days[:5], self.cache, Config("x", entry="D3"))
        self.assertEqual(tr[-1]["path"], "reentry")
        self.assertEqual(tr[-1]["value"], "B")

    def test_I05_portable(self):
        import hashlib

        path = Path("experiments/phase3/resolver/engine.py")
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        verify_code({"code": {"/different/location/" + str(path): sha}, "run": "test"})
        with self.assertRaises(ValueError):
            verify_code({"code": {str(path): "bad"}, "run": "test"})

    def test_I06_learning(self):
        key = "I06_learning"
        rows = cases()[key]
        tr = self.trace(key)
        m = score(world(key), tr, {o.observation_id: o for o in rows})
        self.assertEqual(
            (m["arrival_true"], m["learning_true"], m["decision_correct"]), (2, 1, 1)
        )
        self.assertEqual(m["learning_outdated_adopted"], 1)
        self.assertEqual(m.get("outdated_adopted", 0), 0)

    def test_I07_frontier(self):
        row = dict(
            panel="B",
            factor="all",
            method="a",
            correct_fraction=0.6,
            recall=0.2,
            incorrect_rate=0.1,
            outdated_rate=0.1,
            unresolved_fraction=0.2,
            wrong_fraction=0.2,
        )
        self.assertEqual(
            len(frontier([row, dict(row, method="b", wrong_fraction=0.1)])), 1
        )

    def test_I08_deterministic_prefix(self):
        events = cases()["I02_late"]
        cfg = Config(
            "test", grouping="root", temporal="decay", threshold=0.25, entry="D3"
        )

        def run(rows, days):
            return [
                {k: v for k, v in r.items() if k != "cost_ns"}
                for r in decisions(rows, days, self.cache, cfg)
            ]

        full = run(events, self.days[:6])
        self.assertEqual(full, run(events, self.days[:6]))
        self.assertEqual(
            [r for r in full if r["at"] < at(3)], run(events[:-1], self.days[:2])
        )

    def test_truth_isolation(self):
        rows = cases()["I06_learning"]
        cfg = Config("public", grouping="root")
        truth = world("I06_learning")
        a = decisions(rows, self.days[:6], self.cache, cfg)
        truth["periods"].clear()
        b = decisions(rows, self.days[:6], self.cache, cfg)
        for item in a + b:
            item.pop("cost_ns")
        self.assertEqual(a, b)
