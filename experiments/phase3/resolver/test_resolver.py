import unittest
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
from copy import deepcopy
from ..schemas import (
    Observation,
    Decision,
    GraphChange,
    read_rows,
    last_observed,
    validate_observations,
    timestamp,
)
from ..adapters import duration_check
from .policy import Config, decide, lead, weight
from .engine import inputs, Resolver, decisions
from .ledger import Ledger, positions
from .legacy import annual_score
from .design import configurations
from .metrics import score, aggregate


def public(trace):
    return [{k: v for k, v in d.items() if k != "cost_ns"} for d in trace]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path("data/phase3/v1/fixtures")
        cls.stream, cls.days, cls.cache = inputs(root / "visible")
        cls.hist = {h["family"]: h for h in read_rows(root / "private/histories.jsonl")}
        cls.rows = {
            o.observation_id: o for o in cls.stream if isinstance(o, Observation)
        }

    def case(self, name, **kwargs):
        h = self.hist[name]
        ids = {l["observation_id"] for l in h["labels"]}
        stream = [
            e
            for e in self.stream
            if getattr(e, "observation_id", getattr(e, "target", None)) in ids
        ]
        cfg = Config("fixture", **kwargs)
        result = Resolver(cfg, self.cache)
        result.replay(stream, self.days)
        return result

    def test_all_fixtures(self):
        self.assertEqual(len(self.hist), 26)
        for name, h in self.hist.items():
            with self.subTest(name=name):
                result = self.case(name)
                self.assertEqual(
                    len(result.ledgers[h["slot"]].current), len(h["labels"])
                )
                self.assertEqual(score(h, result.trace, self.rows)["unsupported"], 0)

    def test_duplicate_and_internal(self):
        h = self.hist["graph"]
        ledger = Ledger(h["slot"])
        first = self.rows[h["labels"][0]["observation_id"]]
        self.assertTrue(ledger.append(first))
        self.assertFalse(ledger.append(first))
        for event in (
            GraphChange(**h["graph_changes"][0]),
            Decision(first.slot, first.learned_at, first.value, "test"),
            replace(first, value="changed"),
        ):
            with self.assertRaises(ValueError):
                ledger.append(event)
        self.assertEqual(len(ledger.records), 1)
        self.assertEqual(
            last_observed(ledger.records, first.slot, first.value, self.days[90]),
            first.learned_at,
        )

    def test_copy(self):
        trace = self.case("copies", threshold=1).trace
        self.assertEqual(sorted(trace[3]["scores"].values()), [1, 1])
        self.assertEqual(trace[3]["value"], trace[0]["value"])
        self.assertNotEqual(
            self.case("copies", threshold=1, grouping="document").trace[3]["value"],
            trace[0]["value"],
        )

    def test_disclosure(self):
        resolver = self.case("late_copy", threshold=1)
        before, after = resolver.trace[2:4]
        self.assertEqual(len(before["eligible"]), 3)
        self.assertEqual(len(after["eligible"]), 2)
        self.assertEqual(before["value"], after["value"])
        ledger = next(iter(resolver.ledgers.values()))
        self.assertEqual(len(ledger.current), 3)
        self.assertEqual(len(ledger.records), 4)
        self.assertIsNone(ledger.as_known(before["at"]).records[1].origin)
        self.assertIsNotNone(ledger.current[ledger.records[1].observation_id].origin)

    def test_scope(self):
        trace = self.case("scope_update", missing="strict").trace
        self.assertEqual(list(trace[1]["excluded"].values()), ["missing_time"])
        self.assertEqual(len(trace[2]["eligible"]), 2)

    def test_temporal(self):
        change = self.case("boundary").trace
        self.assertEqual(change[1]["at"], change[2]["at"])
        self.assertIsNone(change[1]["value"])
        self.assertNotEqual(change[2]["value"], change[0]["value"])
        self.assertEqual(self.case("expiry").trace[-1]["at"], self.days[365])
        self.assertIsNone(self.case("expiry").trace[-1]["value"])
        self.assertEqual(len(self.case("durable").trace), 1)
        self.assertEqual(
            self.case("historical").trace[1]["value"],
            self.case("historical").trace[0]["value"],
        )
        self.assertEqual(self.case("delay", days=100).trace[1]["reason"], "empty")

    def test_future_and_cancel(self):
        future = self.case("future").trace
        self.assertEqual(len(future[1]["eligible"]), 1)
        self.assertEqual(future[2]["at"], self.days[90])
        self.assertEqual(len(future[2]["eligible"]), 2)
        cancelled = self.case("cancel").trace
        self.assertTrue(all(len(r["eligible"]) <= 1 for r in cancelled))
        self.assertTrue(
            all(r["value"] in (None, cancelled[0]["value"]) for r in cancelled)
        )

    def test_correction(self):
        tr = self.case("source_correction").trace
        self.assertEqual(tr[1]["reason"], "reinitialize")
        self.assertEqual(len(tr[1]["eligible"]), 1)
        self.assertEqual(
            tr[1]["value"], self.hist["source_correction"]["periods"][0]["value"]
        )

    def test_same_origin_conflict(self):
        tr = self.case("contradiction").trace
        self.assertIsNone(tr[1]["value"])
        self.assertEqual(set(tr[1]["excluded"].values()), {"origin_dispute"})

    def test_reuse(self):
        kept = self.case("repeat_true", threshold=1)
        discarded = self.case("repeat_true", threshold=1, reuse=False)
        self.assertEqual(kept.trace[2]["reason"], "switch")
        self.assertEqual(discarded.trace[2]["reason"], "contested")
        self.assertEqual(len(next(iter(discarded.ledgers.values())).records), 3)
        self.assertEqual(
            self.case("repeat_wrong", threshold=1).trace[2]["reason"], "switch"
        )

    def test_return_and_volume(self):
        tr = self.case("return", method="latest").trace
        self.assertEqual(tr[0]["value"], tr[2]["value"])
        self.assertNotEqual(tr[0]["value"], tr[1]["value"])
        tr = self.case("volume", temporal="lifetime").trace
        self.assertEqual(max(tr[-1]["scores"].values()), 100)
        self.assertEqual(tr[-1]["value"], tr[0]["value"])

    def test_abstention_and_ties(self):
        for scores, old in [
            ({"A": 1, "B": 1}, None),
            ({}, None),
            ({"A": 1, "B": 2, "C": 2}, "A"),
        ]:
            outcome = decide(scores, scores, old, Config("x"), 1)[0]
            self.assertEqual(outcome, old)
        self.assertIsNone(self.case("change", abstain_tie=True).trace[1]["value"])
        self.assertIsNone(self.case("change", minimum=2).trace[0]["value"])
        self.assertEqual(self.case("tie", atomic=True).trace[2]["reason"], "contested")

    def test_margins(self):
        self.assertEqual(lead(3, 1, 4, "raw"), 2)
        self.assertAlmostEqual(lead(3, 1, 4, "log"), 0.6931471805599453)
        self.assertEqual(lead(3, 1, 4, "pair"), 0.5)
        self.assertEqual(lead(3, 1, 6, "total"), 1 / 3)
        self.assertEqual(lead(0, 0, 0, "pair"), 0)
        self.assertEqual(lead(0, 0, 0, "total"), 0)
        self.assertLess(lead(100, 98, 198, "log"), lead(12, 10, 22, "log"))
        for threshold, expected in [(1, "B"), (2, "B"), (2.001, "A")]:
            self.assertEqual(
                decide({"A": 1, "B": 3}, {"A": 1, "B": 3}, "A", Config("x"), threshold)[
                    0
                ],
                expected,
            )

    def test_decay(self):
        self.assertEqual(weight(365, "decay", 365, 365), 0.5)
        self.assertEqual(weight(365, "hybrid", 365, 365), 0)
        self.assertEqual(weight(800, "window", 365, 365, True), 1)
        self.assertGreaterEqual(weight(1e6, "decay", 365, 365), 0)
        with self.assertRaises(ValueError):
            weight(-1, "window", 365, 365)

    def test_mapping(self):
        config = Config("x", adaptive_window=True, adaptive_threshold=True)
        for predicate, days, threshold in [("P36", 730, 3), ("P286", 182.5, 1)]:
            p = config.parameters(predicate, self.cache)
            self.assertEqual((p["window"], p["threshold"]), (days, threshold))
        self.assertEqual(
            replace(config, ranking="neutral").parameters("P286", self.cache)[
                "threshold"
            ],
            2,
        )
        with self.assertRaises(TypeError):
            Config("x", accuracy=0.9)
        with self.assertRaises(TypeError):
            Config("x", regime="aligned")
        with self.assertRaises(ValueError):
            Config("x", threshold=float("nan"))

    def test_annual_score(self):
        self.assertAlmostEqual(annual_score(0.2, 0, 2.33, 2.33), 0.29, places=2)
        self.assertAlmostEqual(annual_score(0.001, 0, 0.70, 0.70), 0.0007, places=4)
        self.assertEqual(annual_score(0, 0, 5, 5), 0)
        self.assertEqual(annual_score(0.5, 0, -1, -1), 0)

    def test_prefix_and_repeatability(self):
        config = Config("x", threshold=1)
        base = public(decisions(self.stream, self.days, self.cache, config))
        prefix = [e for e in self.stream if e.learned_at <= self.days[40]]
        self.assertEqual(
            [r for r in base if r["at"] <= self.days[40]],
            public(decisions(prefix, self.days[:41], self.cache, config)),
        )
        self.assertEqual(
            base, public(decisions(self.stream, self.days, self.cache, config))
        )
        truth = deepcopy(self.hist)
        for h in truth.values():
            h["periods"].clear()
            h["regime"] = "changed"
        self.assertEqual(
            base, public(decisions(self.stream, self.days, self.cache, config))
        )

    def test_duration(self):
        h = self.hist["unknown"]
        trace = self.case("unknown").trace
        states = {r["at"]: r["value"] for r in trace}
        check = duration_check(
            h["periods"], [Decision(h["slot"], k, v, "test") for k, v in states.items()]
        )
        result = score(h, trace, self.rows)
        for key in check:
            self.assertEqual(check[key] / 86400, result[key])
        self.assertEqual(result["unknown"], 60)

    def test_matched(self):
        root = Path("data/phase3/v1/development")
        stream, days, cache = inputs(root / "visible")
        triples = defaultdict(list)
        for h in read_rows(root / "private/histories.jsonl"):
            if h["panel"] == "A":
                triples[h["slot"]].append(h)
        self.assertEqual(len(triples), 48)
        for slot, worlds in triples.items():
            rows = [o for o in stream if o.slot == slot]
            trace = public(decisions(rows, days, cache, Config("M0")))
            self.assertEqual(len(worlds), 3)
            for h in worlds:
                ids = [l["observation_id"] for l in h["labels"]]
                self.assertEqual(ids, [o.observation_id for o in rows])
                self.assertEqual(
                    trace, public(decisions(rows, days, cache, Config("M0")))
                )

    def test_unknown_and_missing(self):
        root = Path("data/phase3/v1/development")
        stream, days, cache = inputs(root / "visible")
        row = next(o for o in stream if o.source is None)
        for mode, expected in [
            ("exclude", False),
            ("publisher", True),
            ("document", True),
        ]:
            result = decisions(
                [row], days, cache, Config("x", unknown=mode, missing="arrival")
            )
            self.assertEqual(bool(result[0]["eligible"]), expected)
        self.assertFalse(decisions([row], days, cache, Config("x"))[0]["eligible"])

    def test_budget(self):
        self.assertEqual(len(configurations()), 80)
