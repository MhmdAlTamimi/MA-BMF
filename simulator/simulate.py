"""Run made-up points for one fact through MA-BMF's real decision (src/mabmf/approach.py).

One simulation is one fact. Its first value is at time 0; each point is a new value
claimed for it at some time (years since the first value), labelled correct or false.
The approach never sees the label: it only colours the points and counts the outcomes.
Every point is a different new value (points have no names).
"""

from __future__ import annotations

import copy
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mabmf.approach import Fact, decide  # noqa: E402

START = datetime(2000, 1, 1, tzinfo=timezone.utc)  # time 0; only differences between times matter


def at(years: float) -> datetime:
    return START + timedelta(days=365.25 * years)


def run(points: list[dict], estimate: float, threshold: float, lookback_changes: float,
        horizon: float, curve_points: int = 400) -> dict:
    """points: [{"id": any, "time": years, "correct": bool}]. Returns the decision for each point,
    the line (the belief a brand-new value would get at each moment) and the four counts."""
    fact = Fact("a fact", "", estimate, "", first_document=START, last_change=START, value="first value")
    states = [(0.0, copy.deepcopy(fact))]  # the fact as MA-BMF knows it, after each accepted point
    results = []
    for i, p in enumerate(sorted(points, key=lambda p: p["time"])):
        out = decide(fact, f"new value {i + 1}", at(p["time"]), threshold, lookback_changes)
        accept = out["decision"] == "accept_new"
        results.append({"id": p["id"], "time": p["time"], "correct": p["correct"], "belief": out["belief"],
                        "accept": accept, "inputs": out["inputs"]})
        if accept:
            states.append((p["time"], copy.deepcopy(fact)))

    line = []
    times = sorted({horizon * k / curve_points for k in range(curve_points + 1)} | {t for t, _ in states})
    for t in times:
        n = sum(1 for when, _ in states if when <= t)  # which stretch of the line (accepted points so far)
        state = states[n - 1][1]
        line.append({"time": t, "belief": decide(copy.deepcopy(state), "probe", at(t), threshold, lookback_changes)["belief"],
                     "stretch": n})

    counts = {"correct_accepted": 0, "correct_refused": 0, "false_accepted": 0, "false_refused": 0}
    for r in results:
        counts[("correct_" if r["correct"] else "false_") + ("accepted" if r["accept"] else "refused")] += 1
    return {"points": results, "line": line, "counts": counts}
