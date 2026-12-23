"""Checks of the MA-BMF calculation and decisions. No Neo4j and no Claude.

    .venv/Scripts/python tests/test_mabmf.py
"""

import asyncio
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from graphiti_core.edges import EntityEdge  # noqa: E402
from graphiti_core.utils.maintenance.edge_operations import _apply_temporal_invalidation  # noqa: E402

from mabmf.belief import chance_of_change  # noqa: E402
from mabmf.graphiti_policy import MabmfPolicy  # noqa: E402


def day(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


class Calculation(unittest.TestCase):
    def test_examples_in_the_report(self):
        self.assertAlmostEqual(chance_of_change(0.20, 0, 2.33, 2.33)[0], 0.29, places=2)   # VimpelCom
        self.assertAlmostEqual(chance_of_change(0.001, 0, 0.70, 0.70)[0], 0.0007, places=4)  # Canada

    def test_history_takes_over(self):
        # the same estimate, but 10 changes in 10 years: close to 1 change per year
        self.assertAlmostEqual(chance_of_change(0.05, 10, 10, 1)[1], 0.37, places=2)
        # no history at all: exactly Claude's estimate
        self.assertAlmostEqual(chance_of_change(0.05, 0, 0, 1)[0], 0.05)

    def test_limits(self):
        self.assertEqual(chance_of_change(0.0, 0, 5, 5)[0], 0.0)
        self.assertLess(chance_of_change(1.0, 0, 5, 5)[0], 1.0)
        self.assertEqual(chance_of_change(0.5, 0, -1, -1)[0], 0.0)  # an older document arriving late


class Decisions(unittest.TestCase):
    """Runs Graphiti's real rule inside the hook."""

    def setUp(self):
        self.estimate = 0.2
        cli = SimpleNamespace(complete=AsyncMock(side_effect=lambda *a, **k: {"score": self.estimate, "explanation": ""}))
        self.policy = MabmfPolicy(cli, _apply_temporal_invalidation)
        self.driver = SimpleNamespace(graph_operations_interface=None, execute_query=AsyncMock())

    def edge(self, value, subject, name, start):
        return EntityEdge(uuid=f"{value}-{subject}-{start}", group_id="g", source_node_uuid=value, target_node_uuid=subject,
                          name=name, fact=f"{value} {name} {subject}", created_at=day(start), valid_at=day(start))

    def document(self, value, subject, date, conflicts_with=(), name="CEO_OF"):
        e = self.edge(value, subject, name, date)
        self.policy.start_episode(date, day(date))
        ended = self.policy.hook(e, list(conflicts_with))
        nodes = [SimpleNamespace(uuid=u, name=u) for u in (value, subject)]
        asyncio.run(self.policy.after_episode(SimpleNamespace(nodes=nodes, edges=[e, *ended]), self.driver))
        return e, ended

    def test_accept(self):
        old, _ = self.document("Lunder", "VimpelCom", "2001-06-28")
        new, ended = self.document("Izosimov", "VimpelCom", "2003-10-27", [old])
        self.assertEqual(ended, [old])
        self.assertEqual(old.invalid_at, new.valid_at)
        c = self.policy.conflicts[0]
        self.assertEqual((c["old_value"], c["new_value"], c["decision"]), ("Lunder", "Izosimov", "accept_new"))
        fact = self.policy.facts["VimpelCom|CEO_OF"]
        self.assertEqual((fact.accepted_changes, fact.value, fact.last_change), (1, "Izosimov", day("2003-10-27")))
        self.driver.execute_query.assert_not_called()

    def test_refuse_then_judge_again(self):
        self.estimate = 0.001
        old, _ = self.document("Ottawa", "Canada", "2000-02-10", name="CAPITAL_OF")
        new, ended = self.document("Kolonia", "Canada", "2000-10-24", [old], name="CAPITAL_OF")
        self.assertEqual(ended, [])
        self.assertIsNone(old.invalid_at)
        self.assertIsNone(old.expired_at)
        self.assertEqual(self.driver.execute_query.call_args.kwargs["uuids"], [new.uuid])  # deleted from the graph
        fact = self.policy.facts["Canada|CAPITAL_OF"]
        self.assertEqual((fact.accepted_changes, fact.value, fact.last_change), (0, "Ottawa", day("2000-02-10")))
        self.document("Kolonia", "Canada", "2001-10-24", [old], name="CAPITAL_OF")
        self.assertEqual([c["decision"] for c in self.policy.conflicts], ["keep_old", "keep_old"])
        self.assertAlmostEqual(self.policy.conflicts[1]["inputs"]["years_since_last_change"], 1.7, places=2)

    def test_not_judged(self):
        old, _ = self.document("Lunder", "VimpelCom", "2001-06-28")
        # an older document arriving late does not replace anything: Graphiti's own rule handles it
        late, ended = self.document("Earlier", "VimpelCom", "2000-01-01", [old])
        self.assertEqual((ended, late.invalid_at), ([], old.valid_at))
        # a relation type that is not declared follows Graphiti's rule
        friend = self.edge("A", "B", "FRIEND_OF", "2001-01-01")
        _, ended = self.document("C", "B", "2001-02-01", [friend], name="FRIEND_OF")
        self.assertEqual(ended, [friend])
        self.assertEqual(self.policy.conflicts, [])


if __name__ == "__main__":
    unittest.main()
