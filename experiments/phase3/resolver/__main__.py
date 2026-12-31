"""Development-only commands. The resolver reads only the public evidence files."""
import argparse
import csv
import gzip
import hashlib
import json
import platform
import resource
import subprocess
import sys
import time
import unittest
from collections import defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from .engine import inputs, decisions
from .design import configurations
from .metrics import score, strata
from .statistics import analysis, frontier
from .diagnostics import examples, reliability
from ..schemas import Observation, encode, read_rows, require

ROOT = Path("data/phase3/v1")
OUTPUT = Path("results/phase3/resolver_development")
CODE = Path(__file__).parent


def now():
    return datetime.now(timezone.utc)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(file, rows):
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with file.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")


def write_lines(path, data):
    with gzip.open(path, "wt", encoding="utf-8") as f:
        for record in data:
            f.write(encode(record) + "\n")


def read_lines(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def split_records(records):
    slots = defaultdict(list)
    for rec in records:
        slots[rec["slot"]].append(rec)
    return slots


def verify(folder):
    manifest = json.loads((folder / "manifest.json").read_text())
    require(
        manifest["split"] == folder.name and folder.name in ("fixtures", "development"),
        "split",
    )
    for path, sha in manifest["files"].items():
        require(digest(folder / path) == sha, "dataset integrity")


def run():
    start = now()
    out = OUTPUT / start.strftime("%Y%m%dT%H%M%S.%fZ")
    out.mkdir(parents=True)
    (out / "decisions").mkdir()
    print("Run", out, flush=True)
    tests = unittest.TextTestRunner(verbosity=1).run(
        unittest.defaultTestLoader.loadTestsFromNames(
            [
                "experiments.phase3.test_data",
                "experiments.phase3.resolver.test_resolver",
            ]
        )
    )
    require(tests.wasSuccessful(), "tests failed")
    for folder in (ROOT / "development", ROOT / "fixtures"):
        verify(folder)
    configs = configurations()
    write_json(out / "configurations.json", [asdict(c) for c in configs])
    visible = ROOT / "development" / "visible"
    stream, days, cache = inputs(visible)
    rows = {o.observation_id: o for o in stream if isinstance(o, Observation)}
    timing = []
    for cfg in configs:
        t = time.perf_counter()
        records = decisions(stream, days, cache, cfg)
        seconds = time.perf_counter() - t
        for r in records:
            r["run"] = out.name
        write_lines(out / "decisions" / (cfg.name + ".jsonl.gz"), records)
        costs = sorted(r["cost_ns"] for r in records)
        timing.append(
            dict(
                method=cfg.name,
                seconds=seconds,
                decisions=len(records),
                median_ns=costs[len(costs) // 2],
                p95_ns=costs[int(0.95 * len(costs))],
            )
        )
    table(out / "timing.csv", timing)
    # Cross the truth boundary only after all public replay logs are complete.
    histories = list(read_rows(ROOT / "development/private/histories.jsonl"))
    results, stats, oracle = {}, [], []
    for cfg in configs:
        records = split_records(
            read_lines(out / "decisions" / (cfg.name + ".jsonl.gz"))
        )
        values = [score(h, records[h["slot"]], rows) for h in histories]
        require(not any(x["unsupported"] for x in values), "unsupported answer")
        results[cfg.name] = values
        stats.extend(dict(method=cfg.name, **s) for s in strata(values))
        if cfg.name == "M0":
            oracle = [
                reliability(h, records[h["slot"]])
                for h in histories
                if h["panel"] == "B"
            ]
    table(
        out / "per_history.csv",
        [dict(method=m, **r) for m, values in results.items() for r in values],
    )
    table(out / "aggregate.csv", stats)
    table(out / "oracle_snapshot.csv", oracle)
    paired, cv = analysis(results)
    table(out / "paired.csv", paired)
    table(out / "folds.csv", cv)
    table(out / "frontier.csv", frontier(stats))

    def load_slots(name, slots):
        with gzip.open(
            out / "decisions" / (name + ".jsonl.gz"), "rt", encoding="utf-8"
        ) as f:
            return split_records(
                r for r in map(json.loads, f) if slots is None or r["slot"] in slots
            )

    write_lines(
        out / "failure_cases.jsonl.gz", examples(histories, results, load_slots, rows)
    )
    manifest = dict(
        run=out.name,
        commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        python=platform.python_version(),
        dependencies="standard library plus repository W1 score",
        start=start.isoformat(),
        end=now().isoformat(),
        seconds=(now() - start).total_seconds(),
        peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        platform=sys.platform,
        tests=dict(
            count=tests.testsRun,
            failures=len(tests.failures),
            errors=len(tests.errors),
            skipped=len(tests.skipped),
        ),
        config_count=len(configs),
        bootstrap_seed=33017,
        fold_seed=33017,
        bootstrap_draws=5000,
        code={
            str(p.resolve().relative_to(Path.cwd())): digest(p)
            for p in [*sorted(CODE.glob("*.py")), Path("src/mabmf/belief.py")]
        },
        input_manifests={
            s: digest(ROOT / s / "manifest.json") for s in ("development", "fixtures")
        },
        specification=digest(
            Path("docs/MA-BMF_Phase_3_3_Experimental_Specification.md")
        ),
        metrics="daily reads plus observable boundaries, known-time slot macro, 90-day truncated event deadline, report-level adoption",
        artifacts={
            str(p.relative_to(out)): digest(p)
            for p in sorted(out.rglob("*"))
            if p.is_file()
        },
    )
    write_json(out / "manifest.json", manifest)
    print(
        "Completed",
        len(configs),
        "configurations",
        len(histories),
        "histories",
        manifest["seconds"],
        "seconds",
        flush=True,
    )


def verify_code(manifest):
    """I05. Resolve historic absolute paths by their repository suffix and hash."""
    for path, sha in manifest["code"].items():
        p = Path(path)
        if p.is_absolute():
            require("experiments" in p.parts, "unrecognized historic module")
            p = Path(*p.parts[p.parts.index("experiments") :])
        require(not p.is_absolute() and ".." not in p.parts, "unsafe module path")
        if p.is_file() and digest(p) == sha:
            continue
        # Legacy results were committed before the Phase 3.4 fixes.
        if manifest["run"] not in (
            "20261231T184526.660858Z",
            "20261231T184253.665517Z",
        ):
            raise ValueError("code drift")
        blob = subprocess.check_output(["git", "show", "1e7fb55:" + str(p)])
        require(hashlib.sha256(blob).hexdigest() == sha, "historic code drift")


def rescore(out):
    manifest = json.loads((out / "manifest.json").read_text())
    require(
        all(digest(out / path) == sha for path, sha in manifest["artifacts"].items()),
        "artifact integrity",
    )
    verify_code(manifest)
    verify(ROOT / "development")
    stream, days, cache = inputs(ROOT / "development/visible")
    rows = {o.observation_id: o for o in stream if isinstance(o, Observation)}
    histories = list(read_rows(ROOT / "development/private/histories.jsonl"))
    with (out / "per_history.csv").open() as f:
        prior = {(r["method"], r["history"]): r for r in csv.DictReader(f)}
    require(
        manifest["input_manifests"]["development"]
        == digest(ROOT / "development/manifest.json"),
        "input drift",
    )
    counter = 0
    for cfg in configurations():
        logs = read_lines(out / "decisions" / (cfg.name + ".jsonl.gz"))
        records = split_records(logs)
        for h in histories:
            actual = score(h, records[h["slot"]], rows)
            expected = prior[cfg.name, h["history_id"]]
            require(
                all(
                    (str(v) if v is not None else "") == expected[k]
                    for k, v in actual.items()
                    if k in expected
                ),
                "metric mismatch",
            )
            counter += 1
        if cfg.name in ("M0", "M1", "decay_0.25", "unit_discard"):
            fresh = decisions(stream, days, cache, cfg)

            def canonical(records):
                return [
                    {
                        k: v
                        for k, v in r.items()
                        if k not in ("cost_ns", "run")
                        and (k not in ("path", "entry_cause") or "path" in logs[0])
                    }
                    for r in records
                ]

            require(canonical(logs) == canonical(fresh), "replay mismatch")
    print(
        "Verified hashes and",
        counter,
        "history metrics, repeated four deterministic replays",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if args.verify:
        require(
            args.verify.resolve().parent == OUTPUT.resolve(),
            "development run directory required",
        )
        rescore(args.verify)
    else:
        run()
