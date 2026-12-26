"""Checks of the simulator (simulator/simulate.py), which runs MA-BMF's real code. No Neo4j and no Claude.

    .venv/Scripts/python tests/test_simulator.py
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "simulator"))

import simulate  # noqa: E402


class Simulator(unittest.TestCase):
    def test_coach_example(self):
        """The agreed coach example: two accepted changes in the first two years, a new coach one year later: 43%."""
        # changes at 0.5 and 1.0 years (threshold 1%, so both are accepted), new coach at 2.0: watched 2 years
        pts = [{"id": "a", "time": 0.5, "correct": True}, {"id": "b", "time": 1.0, "correct": True},
               {"id": "c", "time": 2.0, "correct": True}]
        out = simulate.run(pts, 0.33, 0.01, 3, 20)
        self.assertEqual([p["accept"] for p in out["points"]], [True, True, True])
        self.assertAlmostEqual(out["points"][2]["inputs"]["fact_pace"], 0.56, places=2)
        self.assertAlmostEqual(out["points"][2]["belief"], 0.43, places=2)

    def test_label_does_not_change_decisions(self):
        pts = [{"id": str(i), "time": t, "correct": True} for i, t in enumerate((0.5, 1.5, 4.0))]
        flipped = [dict(p, correct=False) for p in pts]
        a, b = simulate.run(pts, 0.13, 0.25, 3, 20), simulate.run(flipped, 0.13, 0.25, 3, 20)
        self.assertEqual([(p["belief"], p["accept"]) for p in a["points"]], [(p["belief"], p["accept"]) for p in b["points"]])
        self.assertEqual(sum(a["counts"].values()), 3)

    def test_line_resets_at_accepted_points(self):
        out = simulate.run([{"id": "x", "time": 5.0, "correct": True}], 0.33, 0.25, 3, 10)
        self.assertTrue(out["points"][0]["accept"])
        at5 = [p for p in out["line"] if p["time"] == 5.0 and p["stretch"] == 2]
        self.assertEqual(at5[0]["belief"], 0.0)


if __name__ == "__main__":
    unittest.main()
