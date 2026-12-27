"""Replay one made-up fact. Blank values are distinct, labels only score outcomes."""

from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mabmf.history_probe import History  # noqa: E402

START = datetime(2000, 1, 1, tzinfo=timezone.utc)  # time 0; only differences between times matter


def at(years: float) -> datetime:
    return START + timedelta(days=365.25 * years)


def run(points: list[dict], estimate: float, threshold: float, lookback_changes: float,
        horizon: float, curve_points: int = 400, policy="lookback", initial="A") -> dict:
    history = History.start(initial, START, estimate)
    ordered = sorted(points, key=lambda p: p["time"])
    times = sorted({horizon * k / curve_points for k in range(curve_points + 1)}
                   | {p["time"] for p in ordered})
    results, line = [], []
    i, stretch = 0, 1
    for t in times:
        now = at(t)
        while i < len(ordered) and ordered[i]["time"] == t:
            p = ordered[i]
            i += 1
            value = p.get("value", "").strip() or ("anonymous", i)
            source = p.get("source", "").strip()
            confirm = value == history.fact.value
            info = history.score(policy, value, now, source, lookback_changes)
            accept = not confirm and info["score"] >= threshold
            history.record(value, now, source, accept)
            info["fact_pace"] = info["pace"]
            results.append(dict(id=p["id"], time=t, correct=p["correct"], belief=info["score"],
                                accept=accept, confirm=confirm, inputs=info,
                                current=history.fact.value if isinstance(history.fact.value, str)
                                else f"#{history.fact.value[1]}"))
            if accept or (confirm and policy in ("confirmed", "incumbent", "training_free")):
                stretch += 1
        probe = history.score(policy, ("probe",), now, lookback=lookback_changes)
        line.append(dict(time=t, belief=probe["score"], stretch=stretch))
    counts = {"correct_accepted": 0, "correct_refused": 0, "false_accepted": 0, "false_refused": 0}
    for r in results:
        if not r["confirm"]:
            counts[("correct_" if r["correct"] else "false_") + ("accepted" if r["accept"] else "refused")] += 1
    return {"points": results, "line": line, "counts": counts}
