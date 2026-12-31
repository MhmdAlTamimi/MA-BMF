import unittest
from copy import deepcopy
from dataclasses import replace, asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from . import adapters, validation
from .__main__ import build, visible, read, check, DEV, FIX
from .generator import CONFIG, at, HORIZON
from .schemas import (
    Observation,
    Disclosure,
    Decision,
    GraphChange,
    load_observations,
    load_disclosures,
    validate_observations,
    events,
    queries,
    last_observed,
    encode,
)
from .historical import inventory


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.histories, cls.updates = read(FIX)
        cls.dev = read(DEV)
        cls.fixtures = {h["family"]: h for h in cls.histories}

    def case(self, name):
        h = self.fixtures[name]
        return h, [o for o in self.rows if h["slot"] == o.slot]

    def test_schema(self):
        row = self.rows[0]
        for field in ("truth", "case", "regime", "seed"):
            with self.assertRaises(TypeError):
                Observation(**{**asdict(row), field: "hidden"})
        with self.assertRaises(TypeError):
            Observation(**{k: v for k, v in asdict(row).items() if k != "value"})
        for invalid in (
            replace(row, version="2"),
            replace(row, sequence=True),
            replace(row, ambiguous=1),
            replace(row, slot="other"),
            replace(row, text="extra"),
            replace(row, missing=[]),
        ):
            with self.assertRaises(ValueError):
                validate_observations([invalid])

    def test_order_and_duplicates(self):
        for rows in (
            [self.rows[0]] * 2,
            self.rows[::-1],
            [self.rows[0], replace(self.rows[1], document_id=self.rows[0].document_id)],
        ):
            with self.assertRaises(ValueError):
                validate_observations(rows)

    def test_dates(self):
        row = self.rows[0]
        for changes in (
            dict(reference_at=at(100)),
            dict(learned_at=at(-1)),
            dict(valid_from=at(5), valid_to=at(5)),
            dict(arrival_at="2000-01-01"),
            dict(published_at=at(50)),
        ):
            with self.assertRaises(ValueError):
                validate_observations([replace(row, **changes)])

    def test_truth_corruption(self):
        for key in (
            "truth_arrival",
            "truth_reference",
            "correction",
            "incorrect",
            "outdated",
            "root",
        ):
            histories = deepcopy(self.histories)
            histories[0]["labels"][0][key] = "manipulated"
            with self.assertRaises((ValueError, KeyError)):
                validation.validate(self.rows, histories, self.updates, True)

    def test_overlap_and_transition_ids(self):
        for key, value in (
            ("start", at(1)),
            ("transition", "invalid"),
            ("episode", "duplicate"),
        ):
            histories = deepcopy(self.histories)
            next(h for h in histories if h["family"] == "return")["periods"][1][
                key
            ] = value
            with self.assertRaises(ValueError):
                validation.validate(self.rows, histories, self.updates, True)

    def test_half_open_and_return(self):
        h, rows = self.case("boundary")
        self.assertEqual(rows[0].valid_to, rows[1].valid_from)
        self.assertEqual(h["labels"][1]["truth_arrival"], rows[1].value)
        h, rows = self.case("return")
        self.assertEqual(rows[0].value, rows[-1].value)
        self.assertNotEqual(h["periods"][0]["episode"], h["periods"][-1]["episode"])

    def test_delay_and_history(self):
        h, rows = self.case("historical")
        self.assertTrue(h["labels"][1]["true_at_reference"])
        self.assertFalse(h["labels"][1]["outdated"])
        self.assertNotEqual(h["labels"][1]["truth_arrival"], rows[1].value)
        self.assertLess(rows[1].reference_at, rows[1].published_at)
        self.assertLess(
            self.case("delay")[1][1].published_at, self.case("delay")[1][1].arrival_at
        )

    def test_correction_and_cancel(self):
        h, rows = self.case("source_correction")
        self.assertTrue(h["labels"][1]["correction"])
        self.assertEqual(rows[1].corrects, rows[0].observation_id)
        self.assertFalse(h["transitions"])
        _, rows = self.case("cancel")
        self.assertLess(rows[2].arrival_at, rows[1].valid_from)

    def test_graph_contamination(self):
        h, rows = self.case("graph")
        change = GraphChange(**h["graph_changes"][0])
        self.assertEqual(
            last_observed(rows, change.slot, change.value, change.at),
            rows[0].learned_at,
        )
        for internal in (
            change,
            Decision(change.slot, change.at, change.value, "accepted"),
        ):
            with self.assertRaises(ValueError):
                validate_observations([*rows, internal])

    def test_copy_and_late_discovery(self):
        _, rows = self.case("copies")
        self.assertEqual(len({o.origin for o in rows[1:]}), 1)
        _, rows = self.case("late_copy")
        self.assertIsNone(rows[1].copied_from)
        self.assertIsNone(rows[1].origin)
        update = next(u for u in self.updates if u.target == rows[1].observation_id)
        self.assertGreater(update.learned_at, rows[2].learned_at)
        self.assertEqual(update.copied_from, rows[2].observation_id)
        with self.assertRaises(ValueError):
            validate_observations(
                [rows[0], replace(rows[1], copied_from=rows[2].observation_id)]
            )

    def test_future_disclosure(self):
        with TemporaryDirectory() as folder:
            p = Path(folder) / "updates"
            update = next(u for u in self.updates if u.copied_from)
            p.write_text(encode(asdict(replace(update, learned_at=at(40)))))
            with self.assertRaises(ValueError):
                load_disclosures(p, self.rows)

    def test_prefix(self):
        prefix = [o for o in self.rows if o.learned_at <= at(40)]
        expected = [
            o for o in events(self.rows, self.updates) if o.learned_at <= at(40)
        ]
        changed = [
            replace(o, sequence=o.sequence + 1000) if o.learned_at > at(40) else o
            for o in self.rows
        ]
        self.assertEqual(prefix, expected)
        self.assertEqual(
            expected, [o for o in events(changed, []) if o.learned_at <= at(40)]
        )
        self.assertEqual(
            visible(prefix, [])["observations.jsonl"],
            visible(self.rows, self.updates)["observations.jsonl"][: len(prefix)],
        )

    def test_labels_isolated(self):
        rows, truth, updates = deepcopy(self.dev)
        before = encode(visible(rows, updates))
        for h in truth:
            h["outcome"] = "changed"
            h["labels"].clear()
            h["periods"].clear()
        self.assertEqual(before, encode(visible(rows, updates)))
        self.assertEqual(
            adapters.export(rows, adapters.benchmark(truth)),
            adapters.export(*[rows, adapters.benchmark(self.dev[1])]),
        )

    def test_disjoint(self):
        with self.assertRaises(ValueError):
            validation.disjoint(self.dev, self.dev)
        other = build(7352, "evaluation")
        validation.disjoint(self.dev, other)
        validation.disjoint((self.rows, self.histories, self.updates), other)

    def test_reproduce(self):
        self.assertEqual(self.dev, build(CONFIG["development_seed"], "development"))
        self.assertEqual(
            encode(visible(self.dev[0], self.dev[2])), encode(visible(*self.dev[::2]))
        )

    def test_match(self):
        groups = {}
        for h in self.dev[1]:
            if h["panel"] == "A":
                groups.setdefault(h["matched"], []).append(h)
        self.assertEqual(len(groups), 48)
        for histories in groups.values():
            self.assertEqual(
                len(
                    {tuple(l["observation_id"] for l in h["labels"]) for h in histories}
                ),
                1,
            )
            self.assertEqual(
                {h["outcome"] for h in histories}, {"incorrect", "outdated", "genuine"}
            )

    def test_silent_event(self):
        histories = deepcopy(self.dev[1])
        event = next(t for h in histories for t in h["transitions"] if t["silent"])
        event["silent"] = False
        with self.assertRaises(ValueError):
            validation.validate(self.dev[0], histories, self.dev[2])

    def test_evaluation_clock(self):
        h, rows = self.case("unknown")
        decisions = [
            Decision(h["slot"], at(0), rows[0].value, "initial"),
            Decision(h["slot"], at(100), None, "expiry"),
        ]
        totals = adapters.duration_check(h["periods"], decisions)
        self.assertEqual(
            [v / 86400 for v in totals.values()], [30, 10, HORIZON - 100, 60]
        )
        self.assertEqual(
            len(list(queries(dict(start=at(0), end=at(HORIZON), query_days=1)))),
            HORIZON,
        )

    def test_baseline_arguments(self):
        rows, truth, _ = self.dev
        slots = adapters.benchmark(truth)
        self.assertEqual(len(slots), 18)
        payloads = adapters.export(rows, slots)
        adapters.validate_export(rows, slots, payloads)
        for d in payloads:
            self.assertEqual(
                d["mem0"]["messages"][0]["content"], d["graphiti"]["episode_body"]
            )
            self.assertFalse(
                any(
                    k in encode(d)
                    for k in (
                        "truth_arrival",
                        "genuine change",
                        "incorrect claim",
                        "outdated misinformation",
                    )
                )
            )

    def test_historical(self):
        result = inventory()
        v = result["data/processed/wikidata-synthetic-v2/dev/stream.json"]["repeats"]
        self.assertEqual(
            [(x["probes"], x["later"]) for x in v.values()],
            [(61, 36), (10, 0), (21, 0)],
        )
        self.assertEqual(
            result["data/processed/hoh-edited/dev/stream.json"]["stale_equals_current"],
            ["HD0124", "HD0229"],
        )
