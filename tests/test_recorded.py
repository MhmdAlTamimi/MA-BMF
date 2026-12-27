"""Checks for the recorded-only and edited stream comparison."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import compare_recorded as r


class Recorded(unittest.TestCase):
    def test_no_injected_claims(self):
        for split in r.SPLITS:
            for events in (r.wikidata(split, True), r.hoh(split, True, .33)):
                seen = {}
                for e in events:
                    self.assertEqual(e["value"], e["truth"])
                    self.assertEqual(e.get("origin","HoH"), "HoH")
                    self.assertGreater(e["day"], seen.get(e["slot"], 0))
                    seen[e["slot"]] = e["day"]
                latest = r.evaluate(events, "source", split, None, [])[0]
                self.assertEqual(latest["tp"], len(events)-len(seen))
                self.assertEqual(latest["online_correct"], len(events))

    def test_edited_wikidata_and_filter(self):
        for split, expected in [("dev", (61,31,54,6)), ("test",(57,38,42,14))]:
            events = r.wikidata(split, False)
            rule = r.evaluate(events, "edited", split, None, [])[1]
            self.assertEqual(tuple(rule[k] for k in ("true","false","tp","fp")), expected)
            clean = [e for e in events if e["true_at_publication"]]
            filtered = r.evaluate(clean, "filtered", split, None, [])[1]
            self.assertEqual(filtered["tp"], rule["tp"])
            self.assertEqual(filtered["false"], 0)

    def test_online_ignores_truth(self):
        for e in [r.hoh("dev",False,.33), r.wikidata("test",False)]:
            def decisions(events):
                return [(t["stored"],t["score"]) for t in r.benchmark(events,"rule")[1]]
            self.assertEqual(decisions(e), decisions([dict(v,truth=None,true_at_publication=False)
                                                      for v in e]))


if __name__ == "__main__":
    unittest.main()
