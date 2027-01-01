"""Phase 3.5 temporal, lineage and bounded-mass invariants."""
from datetime import timedelta
from unittest import TestCase
from unittest.mock import patch
import os

from ..refinement.fixtures import at, report, cases, world
from ..refinement.analysis import duplicates
from ..resolver.engine import decisions, inputs
from ..resolver.metrics import score, aggregate
from ..resolver.policy import Config
from ..schemas import parse, timestamp
from .mechanisms import factorial
from .provenance import snapshot
from .__main__ import protect_data


class Provenance(TestCase):
    def test_execution_identity(self):
        for status in ("", " M tracked.py", "?? untracked.py"):
            with patch(
                "experiments.phase3.verification.provenance.git",
                side_effect=["revision", status, "branch"],
            ):
                result = snapshot("test")
            self.assertEqual(result["starting_commit"], "revision")
            self.assertEqual(result["executed_commit"], None if status else "revision")

    def test_input_allowlist(self):
        # Test the check directly with a fictitious path. No filesystem operations.
        with self.assertRaises(PermissionError):
            protect_data("open", ("data/phase3/v1/other/file", "r", os.O_RDONLY))
        with self.assertRaises(PermissionError):
            protect_data("open", ("data/phase3/v1/development/file", "w", os.O_WRONLY))
        protect_data("open", ("data/phase3/v1/fixtures/file", "r", os.O_RDONLY))


def instant(minutes):
    return timestamp(parse(at(2, 3)) + timedelta(minutes=minutes))


def episode(minutes, actions, *, competing=False):
    h = world("I01_activation")
    start, end = instant(0), instant(minutes)
    h["labels"] = []
    h["periods"][0]["end"] = start
    h["periods"][1].update(start=start, end=end)
    h["transitions"][0].update(at=start, silent=True)
    if competing:
        h["periods"].append(
            dict(
                episode="2",
                start=end,
                end=instant(minutes + 1440),
                transition="2",
                value="A",
            )
        )
        h["transitions"].append(
            dict(id="2", at=end, destination="A", silent=True, first_report=None)
        )
    trace = []
    for minute, value in actions:
        trace.append(
            dict(
                at=instant(minute),
                inputs=[],
                value=value,
                scores={value: 1} if value else {},
                previous=trace[-1]["value"] if trace else None,
                reason="test",
                lost_support=False,
            )
        )
    return score(h, trace, {})


class Deadlines(TestCase):
    def test_short_episodes_and_fractional_end(self):
        for duration in (3, 360, 1440, 1601):
            with self.subTest(minutes=duration):
                row = episode(
                    duration, [(0, "A"), (duration - 1, "B"), (duration, "A")]
                )
                for n in (30, 60, 90, 180):
                    self.assertEqual(row[f"deadline_{n}_hits"], 1)
                    self.assertEqual(row[f"deadline_{n}_complete"], 0)
                self.assertEqual(row["detected_by_deadline"], 1)
                self.assertEqual(row["final_correct"], 1)
                self.assertAlmostEqual(row["detected_days"], (duration - 1) / 1440)
                self.assertAlmostEqual(row["restricted_days"], (duration - 1) / 1440)

    def test_endpoint_is_exclusive_at_deadline(self):
        for n in (30, 60, 90, 180):
            stop = n * 1440
            row = episode(
                stop, [(0, "A"), (stop - 1, "B"), (stop, "A")], competing=True
            )
            self.assertEqual(row[f"deadline_{n}_hits"], 2)
            self.assertEqual(row[f"deadline_{n}_complete"], 0)

    def test_complete_interior_deadline_and_last_same_time_action(self):
        for n in (30, 60, 90, 180):
            deadline = n * 1440
            row = episode(
                deadline + 1,
                [(0, "A"), (deadline, "A"), (deadline, "B"), (deadline + 1, None)],
            )
            self.assertEqual(row[f"deadline_{n}_complete_hits"], 1)
            if n == 90:
                self.assertEqual(row["complete_correct"], 1)
                self.assertEqual(row["detected_by_deadline"], 1)

    def test_return_after_competing_transition(self):
        row = episode(360, [(-1, "A"), (360, "B"), (361, "A")], competing=True)
        self.assertEqual(row["competing_transition"], 1)
        self.assertEqual(row["detected"], 1)
        self.assertEqual(row["deadline_correct"], 1)

    def test_no_observation_administrative_censoring(self):
        row = episode(360, [])
        self.assertEqual(row["censored_end"], 1)
        self.assertEqual(row["detected"], 0)
        self.assertEqual(row["restricted_days"], 0.25)
        self.assertEqual(row["deadline_correct"], 0)

    def test_unresolved_before_end(self):
        row = episode(360, [(0, "B"), (359, None), (360, "B")])
        self.assertEqual(row["deadline_correct"], 0)
        self.assertEqual(row["detected_by_deadline"], 1)
        self.assertEqual(row["final_correct"], 0)

    def test_pre_episode_state_cannot_supply_credit(self):
        row = episode(360, [(-1200, "B"), (-1, "A")])
        self.assertEqual(row["deadline_correct"], 0)
        self.assertEqual(row["detected_by_deadline"], 0)

    def test_fractional_conservation(self):
        rows = [episode(360, [(0, "A"), (90, "B")]), episode(5, [])]
        total = aggregate(rows)
        self.assertAlmostEqual(
            sum(total[k] for k in ("correct", "wrong", "unresolved")),
            total["known_days"],
        )
        self.assertAlmostEqual(total["correct"], 270 / 1440)

    def test_recovery_at_endpoint_is_excluded(self):
        h = world("I01_activation")
        h["initial_error"] = True
        obs = report(1, "B")
        trace = [
            dict(
                at=at(),
                value="B",
                inputs=["R1"],
                previous=None,
                scores={"B": 1},
                reason="test",
                lost_support=False,
            ),
            dict(
                at=at(1, 12),
                value="A",
                inputs=[],
                previous="B",
                scores={"A": 1},
                reason="test",
                lost_support=False,
            ),
        ]
        row = score(h, trace, {"R1": obs})
        self.assertEqual(
            (row["recovered"], row["recovery_competing"], row["recovery_days"]),
            (0, 1, 0.5),
        )


class Mechanisms(TestCase):
    @classmethod
    def setUpClass(cls):
        _, _, cls.cache = inputs("data/phase3/v1/fixtures/visible")
        cls.results = {
            (r["case"], r["condition"]): r["trace"] for r in factorial(cls.cache)
        }

    def test_crossed_masks(self):
        self.assertEqual(len(self.results), 36)
        for (name, code), trace in self.results.items():
            with self.subTest(name=name, code=code):
                hidden = code[-1] == "1"
                grouped = code[1] == "0"
                last = trace[-1]
                if name in ("I02_root", "I02_chain", "publishers", "I02_late"):
                    self.assertEqual(last["value"], "A" if hidden else None)
                if name in ("I02_root", "publishers"):
                    self.assertEqual(
                        trace[-2]["counts"]["A"], 1 if grouped else len(trace) - 1
                    )
                if name == "I02_copy":
                    self.assertEqual(list(last["eligible"]), ["R1"])
                if name == "I02_late":
                    self.assertEqual(trace[-2]["value"], "A")
                if name == "I02_independent":
                    self.assertIn("R4", last["eligible"])
                if name == "I03_unknown":
                    self.assertEqual(last["scores"]["A"], 2)
                if name == "after_withdrawal":
                    self.assertEqual(last["scores"].get("A", 0), int(hidden))
                    self.assertIn("B", last["scores"])
                if name == "I02_correction":
                    self.assertEqual("A" in trace[-2]["scores"], hidden)
                    self.assertNotIn("B", last["scores"])

    def g3(self, stream, **options):
        return decisions(
            stream,
            [at(1), at(2), at(3)],
            self.cache,
            Config("G3", grouping="bounded_root", **options),
        )[-1]

    def test_same_origin_multiple_roots_meet_position_minimum(self):
        row = self.g3([report(1), report(2, day=2)], minimum=2)
        self.assertEqual(
            (row["counts"], row["scores"], row["value"]), ({"A": 2}, {"A": 1}, "A")
        )

    def test_decayed_conflict_splits_mass(self):
        row = self.g3(
            [report(1), report(2, "B", day=2), report(3, "C", day=3, origin="other")],
            temporal="decay",
            half_life=1,
        )
        self.assertAlmostEqual(row["scores"]["A"], 1 / 6)
        self.assertAlmostEqual(row["scores"]["B"], 1 / 3)
        self.assertEqual(row["scores"]["C"], 1)

    def test_known_and_hidden_copy(self):
        known = self.g3(cases()["I02_root"][:2])
        hidden = self.g3(cases()["I03_unknown"])
        self.assertEqual(known["counts"], {"A": 1})
        self.assertEqual(hidden["scores"], {"A": 2})

    def test_hidden_copy_label_only_affects_evaluator(self):
        row = self.g3(cases()["I03_unknown"])
        history = dict(
            history_id="case",
            slot=row["slot"],
            labels=[
                dict(observation_id=i, root="R1", origin="one", cause="same")
                for i in row["eligible"]
            ],
        )
        audit = duplicates(history, [row])
        self.assertEqual(audit["evaluator_copy_positions"], 1)
        self.assertEqual(audit["positions"], 2)
        self.assertNotIn("known_copy_positions", audit)

    def test_coordinated_distinct_origins(self):
        row = self.g3(
            [report(1), report(2, "B", origin="2"), report(3, "B", origin="3")],
            threshold=0,
        )
        self.assertEqual((row["scores"], row["value"]), ({"A": 1, "B": 2}, "B"))

    def test_fully_masked_copy_flag_cannot_break_ties(self):
        stream = [report(1, source="other"), report(2, copied_from="R1"), report(3)]
        row = self.g3(stream, masked=True)
        self.assertIn("R2", row["eligible"])
        self.assertNotIn("R3", row["eligible"])

    def test_grouping_only_prefix(self):
        for code in ("P00", "P01", "P10", "P11"):
            cfg = Config(
                code,
                grouping="root",
                masked=code[1] == "1",
                mask_dependencies=code[2] == "1",
            )
            prefix = decisions(
                cases()["I02_late"][:-1], [at(1), at(2)], self.cache, cfg
            )
            for row in prefix:
                row.pop("cost_ns")
            self.assertEqual(prefix, self.results["I02_late", code][:-1])
