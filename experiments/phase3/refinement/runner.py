"""Portable, development-only run and independent re-scoring."""
import argparse, csv, json, resource, time, unittest
from math import isclose
from collections import defaultdict, Counter
from datetime import datetime, timezone
from dataclasses import asdict
from pathlib import Path
from ..resolver.__main__ import (
    digest,
    read_lines,
    write_lines,
    write_json,
    table,
    split_records,
    verify,
)
from ..resolver.engine import inputs, decisions
from ..resolver.metrics import score, strata
from ..resolver.statistics import frontier
from ..resolver.policy import Config
from ..verification.provenance import ARCHIVE, check_archive, snapshot
from ..schemas import Observation, read_rows, require, encode
from .design import grid, REFS
from .analysis import paired, profile, folds, nearest, duplicates
from .fixtures import at, cases, world

ROOT = Path("data/phase3/v1")
OLD = Path("results/phase3/resolver_development/20261231T184526.660858Z")
OUT = Path("results/phase3/refinement_development")
SPEC = Path("docs/MA-BMF_Phase_3_4_Experimental_Specification.md")
TESTS = [
    "experiments.phase3.test_data",
    "experiments.phase3.resolver.test_resolver",
    "experiments.phase3.refinement.test_refinement",
]


def now():
    return datetime.now(timezone.utc)


def read_csv(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def inputs_for_run():
    for name in ("development", "fixtures"):
        verify(ROOT / name)
    stream, days, cache = inputs(ROOT / "development/visible")
    rows = {o.observation_id: o for o in stream if type(o) is Observation}
    require(
        (len(rows), len({o.slot for o in rows.values()})) == (3051, 228),
        "development dimensions",
    )
    return stream, days, cache, rows


def canonical(records):
    return [
        {
            k: v
            for k, v in r.items()
            if k not in ("run", "cost_ns", "entry_cause", "path")
        }
        for r in records
    ]


def reference_compare(results, out):
    old = read_csv(OLD / "per_history.csv")
    by_method = defaultdict(dict)
    for r in old:
        if r["method"] in REFS:
            by_method[r["method"]][r["history"]] = r
    diffs = []
    for m in REFS:
        prior = by_method[m]
        changed = 0
        fields = Counter()
        for row in results[m]:
            was = prior[row["history"]]
            delta = [
                k
                for k in was
                if k in row
                and k != "method"
                and was[k] != (str(row[k]) if row[k] is not None else "")
            ]
            changed += bool(delta)
            fields.update(delta)
        current = read_lines(out / "decisions" / (m + ".jsonl.gz"))
        former = read_lines(OLD / "decisions" / (m + ".jsonl.gz"))
        same = canonical(current) == canonical(former)
        diffs.append(
            dict(
                method=m,
                matched_histories=len(prior),
                changed_histories=changed,
                changed_fields=encode(dict(fields)),
                identical_decisions=same,
                old_decisions=len(former),
                new_decisions=len(current),
            )
        )
    return diffs


def counterexamples(cache):
    out = []
    for case, stream in cases().items():
        trace = decisions(
            stream, [at(i) for i in range(1, 7)], cache, Config("regression")
        )
        h = world(case)
        records = {o.observation_id: o for o in stream if type(o) is Observation}
        out.append(
            dict(
                case=case,
                events=[asdict(o) for o in stream],
                truth=h["periods"],
                decisions=trace,
                metrics=score(h, trace, records),
            )
        )
    return out


def assess(out, rows, cache):
    histories = list(read_rows(ROOT / "development/private/histories.jsonl"))
    require(
        Counter(h["panel"] for h in histories) == {"A": 144, "B": 144, "C": 36},
        "history counts",
    )
    results, stats, audit, paths, scenarios = {}, {}, [], [], []
    for cfg in grid():
        name = cfg.name
        records = split_records(read_lines(out / "decisions" / (name + ".jsonl.gz")))
        metrics = [score(h, records[h["slot"]], rows) for h in histories]
        require(not any(x["unsupported"] for x in metrics), "unsupported service")
        results[name] = metrics
        stats[name] = [dict(method=name, **r) for r in strata(metrics)]
        path_counts = Counter()
        for h in histories:
            if h["panel"] != "B":
                continue
            trace = records[h["slot"]]
            audit.append(dict(method=name, **duplicates(h, trace)))
            for r in trace:
                path_counts[r["path"], r["reason"], r["entry_cause"]] += 1
        paths.extend(
            dict(method=name, path=k[0], reason=k[1], cause=k[2], count=n)
            for k, n in path_counts.items()
        )
        triples = defaultdict(set)
        for row in metrics:
            if row["panel"] == "A":
                triples[row["slot"]].add((row["probe_adopted"], row["burst_adopted"]))
        require(
            len(triples) == 48 and all(len(v) == 1 for v in triples.values()),
            "matched decisions",
        )
    summary = [r for values in stats.values() for r in values]
    for row in summary:
        served = sum(row.get(key, 0) for key in ("correct", "wrong", "unresolved"))
        require(isclose(served, row["known_days"], abs_tol=1e-7), "duration totals")
    table(out / "aggregate.csv", summary)
    table(
        out / "per_history.csv",
        [dict(method=m, **r) for m, rs in results.items() for r in rs],
    )
    table(out / "paths.csv", paths)
    table(out / "multiplicity.csv", audit)
    table(out / "reference_check.csv", reference_compare(results, out))
    table(out / "paired.csv", paired(results))
    table(out / "rankings.csv", profile(summary))
    table(out / "frontier.csv", frontier(summary))
    table(out / "folds.csv", folds(results, summary))
    table(out / "nearest.csv", nearest(summary))
    write_json(out / "regressions.json", counterexamples(cache))
    # Preserve full evidence snapshots at the first divergent service decision.
    chosen = [
        ("G2_W0", "G1_W0"),
        ("G2_W0", "G0_W0"),
        ("G2_D3", "G2_D0"),
        ("G2_D2", "G2_D0"),
        ("adaptive_decay", "G2_D3_decay"),
        ("adaptive_window_D3", "G2_D3"),
        ("G2_W0", "G2_discard"),
        ("G2_D3_decay", "G2_D3_discard"),
        ("G2_W1", "G2_W0"),
        ("G2_W1", "latest"),
        ("G2_masked", "G2_W0"),
    ]
    index = {h["history_id"]: h for h in histories}
    for a, b in chosen:
        lhs = {x["history"]: x for x in results[a] if x["panel"] == "B"}
        rhs = {x["history"]: x for x in results[b] if x["panel"] == "B"}
        ordered = sorted(
            lhs,
            key=lambda k: (lhs[k]["correct_fraction"] - rhs[k]["correct_fraction"], k),
        )
        selection = {index[k]["slot"] for k in (ordered[0], ordered[-1])}
        traces = {
            m: split_records(
                r
                for r in read_lines(out / "decisions" / (m + ".jsonl.gz"))
                if r["slot"] in selection
            )
            for m in (a, b)
        }
        for label, k in (("low", ordered[0]), ("high", ordered[-1])):
            h = index[k]
            slot = h["slot"]
            pair = {m: traces[m][slot] for m in (a, b)}
            times = sorted({r["at"] for t in pair.values() for r in t})

            def state(seq, t):
                return next((r for r in reversed(seq) if r["at"] <= t), {"value": None})

            first = next(
                (
                    t
                    for t in times
                    if state(pair[a], t)["value"] != state(pair[b], t)["value"]
                ),
                None,
            )
            scenarios.append(
                dict(
                    contrast=a + "-" + b,
                    extreme=label,
                    history=k,
                    slot=slot,
                    first_difference=first,
                    delta=lhs[k]["correct_fraction"] - rhs[k]["correct_fraction"],
                    truth=h["periods"],
                    visible=[asdict(rows[l["observation_id"]]) for l in h["labels"]],
                    trace=pair,
                    at_difference={m: state(t, first) for m, t in pair.items()}
                    if first
                    else {},
                )
            )
    stress_slots = {h["slot"] for h in histories if h["panel"] == "C"}
    stress_logs = {
        m: split_records(
            r
            for r in read_lines(out / "decisions" / (m + ".jsonl.gz"))
            if r["slot"] in stress_slots
        )
        for m in ("unit", "G2_W0", "G3_W1", "G2_D0_hybrid", "G2_discard", "latest")
    }
    for h in histories:
        if h["panel"] == "C":
            slot = h["slot"]
            scenarios.append(
                dict(
                    contrast=h["parameters"]["case"],
                    extreme="stress",
                    slot=slot,
                    history=h["history_id"],
                    truth=h["periods"],
                    visible=[asdict(rows[l["observation_id"]]) for l in h["labels"]],
                    trace={m: values[slot] for m, values in stress_logs.items()},
                )
            )
    write_lines(out / "failure_cases.jsonl.gz", scenarios)
    return results


def run():
    start = now()
    provenance = snapshot("python3.11 -m experiments.phase3.refinement.runner")
    out = OUT / start.strftime("%Y%m%dT%H%M%S.%fZ")
    (out / "decisions").mkdir(parents=True)
    print("Run", out, flush=True)
    with (out / "tests.log").open("w") as f:
        tests = unittest.TextTestRunner(stream=f, verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromNames(TESTS)
        )
    require(tests.wasSuccessful(), "see tests.log")
    stamp = json.loads(SPEC.with_suffix(".json").read_text())
    require(stamp["sha256"] == digest(SPEC), "specification drift")
    stream, days, cache, rows = inputs_for_run()
    configs = grid()
    write_json(out / "configurations.json", [asdict(c) for c in configs])
    timings = []
    for cfg in configs:
        begin = time.perf_counter()
        records = decisions(stream, days, cache, cfg)
        elapsed = time.perf_counter() - begin
        for row in records:
            row["run"] = out.name
        write_lines(out / "decisions" / (cfg.name + ".jsonl.gz"), records)
        cost = sorted(r["cost_ns"] for r in records)
        timings.append(
            dict(
                method=cfg.name,
                seconds=elapsed,
                decisions=len(records),
                median_ns=cost[len(cost) // 2],
                p95_ns=cost[int(0.95 * len(cost))],
            )
        )
    table(out / "timing.csv", timings)
    assess(out, rows, cache)
    require(
        all(digest(Path(k)) == v for k, v in provenance["code"].items()),
        "source changed during run",
    )
    manifest = dict(
        run=out.name,
        **provenance,
        start=start.isoformat(),
        end=now().isoformat(),
        seconds=(now() - start).total_seconds(),
        peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        seed=34017,
        bootstrap_draws=5000,
        configurations=len(configs),
        config_sha256=digest(out / "configurations.json"),
        specification=stamp,
        tests=dict(
            count=tests.testsRun,
            failed=len(tests.failures) + len(tests.errors),
            skipped=len(tests.skipped),
        ),
        inputs={
            str(p): digest(p)
            for p in (
                ROOT / "development/manifest.json",
                ROOT / "fixtures/manifest.json",
                OLD / "manifest.json",
                OLD / "per_history.csv",
            )
        },
        artifacts={
            str(p.relative_to(out)): digest(p)
            for p in sorted(out.rglob("*"))
            if p.is_file()
        },
    )
    write_json(out / "manifest.json", manifest)
    print("Complete", len(configs), manifest["seconds"], "seconds", flush=True)


def verify_run(out):
    historical = out.resolve() == ARCHIVE.resolve()
    manifest = (
        check_archive()
        if historical
        else json.loads((out / "manifest.json").read_text())
    )
    for base, entries in (
        (out, manifest["artifacts"]),
        (Path(), {} if historical else manifest["code"]),
        (Path(), manifest["inputs"]),
    ):
        for key, sha in entries.items():
            path = Path(key)
            require(
                not path.is_absolute()
                and ".." not in path.parts
                and digest(base / path) == sha,
                "integrity: " + key,
            )
    require(digest(SPEC) == manifest["specification"]["sha256"], "specification")
    saved = json.loads((out / "configurations.json").read_text())
    require(
        digest(out / "configurations.json") == manifest["config_sha256"],
        "configuration hash",
    )
    for config in saved:
        config.setdefault("mask_dependencies", None)
    require(
        saved == json.loads(encode([asdict(c) for c in grid()])), "configuration drift"
    )
    stream, days, cache, rows = inputs_for_run()
    truth = list(read_rows(ROOT / "development/private/histories.jsonl"))
    expected = {
        (r["method"], r["history"]): r for r in read_csv(out / "per_history.csv")
    }
    count = 0
    for cfg in grid():
        records = read_lines(out / "decisions" / (cfg.name + ".jsonl.gz"))
        grouped = split_records(records)
        for h in truth:
            got = score(h, grouped[h["slot"]], rows)
            want = expected[cfg.name, h["history_id"]]
            require(
                all(("" if v is None else str(v)) == want[k] for k, v in got.items()),
                "metric drift",
            )
            count += 1
        if cfg.name in (
            "M0",
            "G2_W0",
            "G2_D3_decay",
            "adaptive_decay",
            "G2_D3_discard",
        ):
            fresh = decisions(stream, days, cache, cfg)
            require(canonical(records) == canonical(fresh), "replay drift")
    require(count == len(expected), "missing history")
    print(
        "Verified", count, "history metrics, all hashes and five deterministic replays"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if args.verify:
        require(
            args.verify.resolve().parent == OUT.resolve(), "development run required"
        )
        verify_run(args.verify)
    else:
        run()


if __name__ == "__main__":
    main()
