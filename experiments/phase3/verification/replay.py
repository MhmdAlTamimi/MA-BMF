"""Regression only. Replay the locked Phase 3.4 grid and compare with saved results."""
from collections import Counter
from dataclasses import replace, asdict
import gzip
import json
from math import isclose
from tempfile import TemporaryDirectory
from pathlib import Path

from ..refinement.analysis import paired, profile, folds, nearest, duplicates
from ..refinement.runner import (
    counterexamples,
    grid,
    read_csv,
    reference_compare,
    inputs_for_run,
    split_records,
)
from ..resolver.__main__ import digest, table, write_json
from ..resolver.engine import decisions
from ..resolver.metrics import score, strata
from ..resolver.statistics import frontier
from ..schemas import require, read_rows
from .mechanisms import factorial
from .provenance import ARCHIVE, ROOT


def compare_trace(name, records):
    path = ARCHIVE / "decisions" / (name + ".jsonl.gz")
    with gzip.open(path, "rt") as stream:
        for index, (prior, record) in enumerate(
            zip(map(json.loads, stream), records, strict=True)
        ):
            prior.pop("run")
            prior.pop("cost_ns")
            record.pop("cost_ns")
            require(prior == record, f"trace drift {name} {record['slot']} {index}")


def changes(name, history, previous, current):
    for key in sorted(previous.keys() | current.keys()):
        old = previous.get(key, "")
        new = current.get(key, "")
        if old != new:
            endpoint = (
                name == "regression"
                and history == "I01_multiple"
                and (key.startswith("deadline_") or key == "detected_by_deadline")
            )
            yield dict(
                method=name,
                history=history,
                metric=key,
                old=old,
                corrected=new,
                classification="implementation correction"
                if endpoint
                else "review required",
                cause="exclusive endpoint uses the last state strictly before it"
                if endpoint
                else "unexplained drift",
            )


def compare_tables(out, results, paths, multiplicity):
    summary = [
        dict(method=name, **s) for name, data in results.items() for s in strata(data)
    ]
    for row in summary:
        total = sum(row.get(k, 0) for k in ("correct", "wrong", "unresolved"))
        require(isclose(total, row["known_days"]), "duration sum")
    tables = dict(
        per_history=[dict(method=n, **r) for n, rows in results.items() for r in rows],
        aggregate=summary,
        paths=paths,
        # Reproduce the old header only in the temporary comparison file.
        multiplicity=[
            {
                ("known_copy_positions" if k == "evaluator_copy_positions" else k): v
                for k, v in row.items()
            }
            for row in multiplicity
        ],
        # compare_trace established exact equivalence to these stored logs.
        reference_check=reference_compare(results, ARCHIVE),
        paired=paired(results),
        rankings=profile(summary),
        frontier=frontier(summary),
        folds=folds(results, summary),
        nearest=nearest(summary),
    )
    comparisons = []
    differences = []
    with TemporaryDirectory() as folder:
        for name, rows in tables.items():
            filename = name + ".csv"
            saved = ARCHIVE / filename
            current = Path(folder) / filename
            table(current, rows)
            before, after = digest(saved), digest(current)
            comparisons.append(
                dict(
                    table=name,
                    rows=len(rows),
                    archived=before,
                    replayed=after,
                    identical=before == after,
                )
            )
            if before != after:
                for i, (old, new) in enumerate(
                    zip(read_csv(saved), read_csv(current), strict=True)
                ):
                    differences.extend(
                        changes(
                            new.get("method", name),
                            new.get("history", f"{name} row {i+1}"),
                            old,
                            new,
                        )
                    )
    table(out / "tables.csv", comparisons)
    return differences


def regression(out):
    configs = grid()
    archived = json.loads((ARCHIVE / "configurations.json").read_text())
    for cfg in archived:
        cfg.setdefault("mask_dependencies", None)
    require(
        archived == json.loads(json.dumps([asdict(c) for c in configs])),
        "archived grid",
    )
    stream, days, cache, rows = inputs_for_run()
    histories = list(read_rows(ROOT / "development/private/histories.jsonl"))
    require(
        Counter(h["panel"] for h in histories) == {"A": 144, "B": 144, "C": 36},
        "panels",
    )
    results = {}
    replay = []
    paths = []
    multiplicity = []
    rounding = []
    for cfg in configs:
        name = cfg.name
        trace = decisions(stream, days, cache, cfg)
        compare_trace(name, trace)
        if cfg.masked:
            # Only the public dependency channel changes, with grouping kept masked.
            control = decisions(
                stream, days, cache, replace(cfg, mask_dependencies=False)
            )
            compare_trace(name, control)
        grouped = split_records(trace)
        metrics = []
        counts = Counter()
        for h in histories:
            records = grouped[h["slot"]]
            row = score(h, records, rows)
            total = sum(row.get(k, 0) for k in ("correct", "wrong", "unresolved"))
            require(
                isclose(total, row["known_days"]) and not row["unsupported"],
                "service invariant",
            )
            metrics.append(row)
            if h["panel"] == "B":
                # Phase 3.4 scored sorted JSON records. Preserve the corresponding
                # order of additions and quantify the in-memory order effect.
                direct = sum(
                    sum(x["weight"] for x in r["eligible"].values()) for r in records
                )
                for record in records:
                    record["eligible"] = dict(sorted(record["eligible"].items()))
                audit = duplicates(h, records)
                serialized = audit["effective_support"]
                if direct != serialized:
                    rounding.append(
                        dict(
                            method=name,
                            history=h["history_id"],
                            metric="effective_support",
                            insertion_order=direct,
                            archived_key_order=serialized,
                            delta=direct - serialized,
                            cause="floating-point summation order",
                            classification="numerical diagnostic",
                        )
                    )
                multiplicity.append(dict(method=name, **audit))
                counts.update(
                    (r["path"], r["reason"], r["entry_cause"]) for r in records
                )
        paths.extend(
            dict(method=name, path=k[0], reason=k[1], cause=k[2], count=n)
            for k, n in counts.items()
        )
        results[name] = metrics
        replay.append(
            dict(
                method=name,
                histories=len(metrics),
                decisions=len(trace),
                identical_trace=True,
                grouping_only_equals_full=True if cfg.masked else None,
            )
        )
    table(out / "replay.csv", replay)
    table(out / "evidence_positions.csv", multiplicity)
    write_json(out / "rounding.json", rounding)
    differences = compare_tables(out, results, paths, multiplicity)
    prior = json.loads((ARCHIVE / "regressions.json").read_text())
    corrected = counterexamples(cache)
    for old, new in zip(prior, corrected, strict=True):
        for case in (old, new):
            for record in case["decisions"]:
                record.pop("cost_ns")
        require(
            old["case"] == new["case"] and old["decisions"] == new["decisions"],
            "authored trace drift",
        )
        differences.extend(
            changes("regression", new["case"], old["metrics"], new["metrics"])
        )
    write_json(out / "differences.json", differences)
    require(
        all(row["classification"] != "review required" for row in differences),
        "unexplained drift",
    )
    write_json(out / "factorial.json", list(factorial(cache)))
    write_json(out / "authored.json", corrected)
    return len(differences)
