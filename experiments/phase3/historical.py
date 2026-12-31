"""Read-only inventory of the research branch. Run from repository root."""
import json
import csv
from pathlib import Path
from collections import Counter


def inventory():
    result = {}
    raw = Path("data/raw/wikidata/2026-12-14")
    for path in sorted(raw.glob("P*.json")):
        rows = json.loads(path.read_text())["rows"]
        result[str(path)] = dict(
            rows=len(rows),
            subjects=len({i["s"] for i in rows}),
            missing={k: sum(r.get(k) is None for r in rows) for k in rows[0]},
        )
    for path in sorted(
        [
            *Path("data/processed").rglob("stream.json"),
            *Path("edge-cases").glob("*/stream.json"),
        ]
    ):
        rows = json.loads(path.read_text())["episodes"]
        slots = {r["slot"] for r in rows}
        entry = dict(
            rows=len(rows),
            slots=len(slots),
            cases=Counter(r["case"] for r in rows),
            fields=sorted(rows[0]),
            missing={k: sum(r.get(k) is None for r in rows) for k in rows[0]},
        )
        if "wikidata" in str(path):
            entry.update(
                subjects=len({r["subject"] for r in rows}),
                predicates=len({r["relation"] for r in rows}),
            )
            periods = json.loads(path.with_name("timelines.json").read_text())
            entry["timeline_slots"] = len(periods)
            entry["gaps"] = [
                r["id"]
                for r in rows
                if not any(
                    (not p["start"] or p["start"] <= r["published"])
                    and (not p["end"] or r["published"] < p["end"])
                    for p in periods[r["slot"]]["periods"]
                )
            ]
            entry["repeats"] = {}
            for case in ("genuine change", "wrong value", "outdated restatement"):
                probes = [(i, r) for i, r in enumerate(rows) if r["case"] == case]
                later = [
                    [
                        q
                        for q in rows[i + 1 :]
                        if (q["slot"], q["value"]) == (r["slot"], r["value"])
                    ]
                    for i, r in probes
                ]
                entry["repeats"][case] = dict(
                    probes=len(probes),
                    later=sum(map(bool, later)),
                    later_true=sum(
                        any(q["true_at_publication"] for q in g) for g in later
                    ),
                    earlier_text=sum(
                        any(q["text"] == r["text"] for q in rows[:i]) for i, r in probes
                    ),
                )
        if "hoh" in str(path):
            versions = json.loads(path.with_name("timelines.json").read_text())
            entry["origin"] = Counter(r["origin"] for r in rows)
            entry["stale_equals_current"] = [
                r["id"]
                for r in rows
                if r["case"] == "outdated restatement"
                and r["claim"]
                == [
                    v
                    for v in versions[r["slot"]]["versions"]
                    if v["date"] <= r["published"]
                ][-1]["answer"]
            ]
        result[str(path)] = entry
    for folder in (
        "phase3",
        "history-dev",
        "training-free",
        "baselines",
        "recorded-splits",
        "synthetic-audit",
        "conflict-review",
        "hoh-history",
        "hoh-assessment",
    ):
        for path in sorted(Path("results", folder).glob("*.csv")):
            with path.open() as stream:
                reader = csv.reader(stream)
                result[str(path)] = dict(
                    columns=next(reader), rows=sum(1 for _ in reader)
                )
    return result


if __name__ == "__main__":
    print(json.dumps(inventory(), indent=2, sort_keys=True))
