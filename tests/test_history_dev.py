"""Regression tests for the two dev experiments, simulator and local endpoint."""
import json
import sys
import unittest
from datetime import datetime
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "simulator")]
import history_dev as dev
import serve
import simulate
from mabmf.history_probe import History


class Experiments(unittest.TestCase):
    def test_shared_fixture_and_matching(self):
        rows = dev.fixed(dev.load())
        self.assertEqual(len(rows), 92)
        self.assertEqual(sum(r["missing"] for r in rows), 2)
        self.assertEqual(sum(r["neither"] for r in rows), 1)
        self.assertEqual(dev.metrics(rows, "initial", .25)["correct"], 74)
        self.assertEqual(dev.metrics(rows, "shared", .25)["correct"], 65)
        self.assertTrue(all(r["input_candidate"] == 0 for r in rows))

    def test_sequential_baselines_and_no_label_dependency(self):
        events = dev.load()
        for model, expected in [("latest", 286), ("initial", 285), ("lookback", 287)]:
            summary, _ = dev.sequential(events, model)
            self.assertEqual((summary["correct"], summary["n"]), (expected, 315))
        flipped = [dict(e, truth=None, true_at_publication=not e["true_at_publication"]) for e in events]
        for model in dev.MODELS:
            def decisions(stream):
                return [(r["action"], r["current"], r["score"]) for r in dev.sequential(stream, model)[1]]
            self.assertEqual(decisions(events), decisions(flipped))

    def test_return_and_no_side_effect(self):
        a, b, c = [datetime(y, 1, 1) for y in (2000, 2002, 2003)]
        h = History.start("A", a, .13)
        h.record("B", b, "", True)
        self.assertLess(h.score("return", "A", c)["score"], h.score("initial", "A", c)["score"])
        h.score("lookback", "C", datetime(2010, 1, 1))
        self.assertEqual(h.fact.changes, [b])
        self.assertEqual(h.fact.value, "B")

    def test_scenarios(self):
        final = {(r["scenario"], r["model"]): r for r in dev.fixtures()}
        for name, policy, expected in [
            ("repeat", "candidate", True), ("different", "candidate", False),
            ("copied", "sources", False), ("independent", "sources", True),
            ("copied", "candidate", True), ("confirmed", "incumbent", False),
            ("unconfirmed", "incumbent", True), ("stable", "smooth5", False),
            ("turnover", "smooth5", True), ("quiet", "lookback", False),
            ("reliable", "quality", True),
            ("unreliable", "quality", False), ("future_date", "effective", False),
            ("old_date", "effective", False), ("reliable", "effective", True),
        ]:
            self.assertEqual(final[name, policy]["action"] == "accept", expected, (name, policy))
        self.assertTrue(final["quiet", "lookback"]["locked"])
        self.assertTrue(final["quiet", "smooth5"]["correct"])
        self.assertEqual(final["quiet", "smooth5"]["action"], "confirm")

    def test_named_values(self):
        points = [dict(id=i, value=v, time=t, correct=True)
                  for i, (v, t) in enumerate([("B", .3), ("B", .5), ("B", 1)])]
        result = simulate.run(points, .33, .25, 3, 2, policy="candidate")
        self.assertEqual([p["current"] for p in result["points"]], ["A", "B", "B"])
        self.assertEqual([p["inputs"]["candidate"] for p in result["points"]], [0, 1, 1])
        self.assertTrue(result["points"][2]["confirm"])
        self.assertEqual(sum(result["counts"].values()), 2)

    def test_local_endpoint(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), serve.Handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}"
                with urlopen(url, timeout=4) as page:
                    self.assertIn(b"Independent sources", page.read())
                for sources, accepted in [("xyz", True), ("xxx", False), ("   ", False)]:
                    points = [dict(id=i, correct=True, value="Bob", time=t, source=s)
                              for i, (t, s) in enumerate(zip([.1, .2, .4], sources))]
                    req = dict(points=points, policy="sources", initial="Alice", estimate=.33,
                               threshold=.25, lookback=3, horizon=1)
                    with urlopen(Request(url + "/run", data=json.dumps(req).encode()), timeout=4) as res:
                        final = json.load(res)["points"][-1]
                    self.assertEqual(final["accept"], accepted)
                    self.assertEqual(final["current"], "Bob" if accepted else "Alice")
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
