"""Offline dev diagnostic. Perfect slot/value extraction, one current value.

Each policy sees its own past decisions. Labels are used only for scoring.
Run from any directory with Python 3.11. No API calls or writes.
"""
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mabmf.approach import Fact, decide, years_between
from mabmf.belief import THRESHOLD, belief_of_change, normal_pace

DEV = Path("wikidata-synthetic-v2/dev")
# Frozen annual probabilities from mabmf-graphiti-t0.25/mutability_cache.jsonl.
# The results directory is ignored by Git. Keep the replay independent of it.
ESTIMATES = dict(P286=.33, P169=.13, P488=.22, P6=.25, P35=.12, P36=.01, P19=.01)


def replay(policy, episodes, timelines, estimates):
    facts, seen, scores = {}, set(), Counter()
    for e in episodes:
        slot, value, day = e["slot"], e["value"], e["published"]
        now = datetime.fromisoformat(day)
        rate = estimates[e["relation"]]
        if slot not in facts:
            facts[slot] = Fact(slot, e["relation"], rate, "", now, now, value)
        f = facts[slot]
        if f.value != value:
            if policy == "simulator":
                decide(f, value, now)
            else:
                p = belief_of_change(normal_pace(rate), years_between(f.last_change, now))
                if (policy == "latest" or (policy == "time" and p >= THRESHOLD)
                        or (policy == "unseen" and (slot, value) not in seen)):
                    f.value, f.last_change = value, now
        seen.add((slot, value))
        truth = next((v["value"] for v in timelines[slot]["periods"]
                  if e["relation"] == "P19" or
                  (v["start"] <= day and (v["end"] is None or day < v["end"]))), None)
        if truth is None and policy == "latest":
            print("No active timeline value", e["id"], slot, day)
        assert (truth == value) == e["true_at_publication"]
        scores["correct"] += f.value == truth
        scores[e["case"]] += f.value == value
    return scores


if __name__ == "__main__":
    data = ROOT / "data/processed" / DEV
    episodes = json.loads((data / "stream.json").read_text("utf8"))["episodes"]
    timelines = json.loads((data / "timelines.json").read_text("utf8"))
    print("Policy | correct after document | incoming value current after document by case")
    cases = Counter(e["case"] for e in episodes)
    for policy in ("latest", "time", "simulator", "unseen"):
        scores = replay(policy, episodes, timelines, ESTIMATES)
        print(policy, f'{scores["correct"]}/{len(episodes)}',
              *(f"{case} {scores[case]}/{n}" for case, n in cases.items()))
