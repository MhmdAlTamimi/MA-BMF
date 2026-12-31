"""Run from the repository root with python3.11 -m experiments.phase3."""
import argparse
import json
import os
import platform
import secrets
from dataclasses import asdict, replace
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from . import adapters, audit, validation
from .fixtures import fixtures, stress
from .generator import CONFIG, HORIZON, at, matched, process, rng
from .schemas import (
    encode,
    load_observations,
    load_disclosures,
    read_rows,
    require,
    timestamp,
)

HOME = Path(__file__).resolve().parent
BASE = Path("data/phase3/v1")
DEV = BASE / "development"
FIX = BASE / "fixtures"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def dump(path, data):
    path.write_text(
        json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    )


def lines(path, data):
    path.write_text("".join(encode(item) + "\n" for item in data))


def build(seed, split):
    if split == "fixtures":
        groups = list(fixtures(seed))
    else:
        offset = 7 if split == "evaluation" else 0
        groups = [*matched(seed, offset), *process(seed, offset), *stress(seed, offset)]
    rng(seed, "tie").shuffle(groups)
    rows = [o for h, _ in groups for o in h.rows]
    rows.sort(key=lambda o: o.arrival_at)
    rows = [replace(o, sequence=i + 1) for i, o in enumerate(rows)]
    updates = sorted(
        [u for h, _ in groups for u in h.updates], key=lambda u: u.learned_at
    )
    histories = [item for _, truth in groups for item in truth]
    histories.sort(key=lambda h: h["history_id"])
    return rows, histories, updates


def visible(rows, updates):
    return {
        "observations.jsonl": [asdict(o) for o in rows],
        "disclosures.jsonl": [asdict(u) for u in updates],
    }


def inventory(folder):
    return {
        str(p.relative_to(folder)): digest(p)
        for p in sorted(folder.rglob("*"))
        if p.is_file() and p.name != "manifest.json"
    }


def code_hashes():
    return {
        p.name: digest(p) for p in sorted(HOME.glob("*.py")) if p.name != "test_data.py"
    }


def read(folder):
    rows = load_observations(folder / "visible/observations.jsonl")
    updates = load_disclosures(folder / "visible/disclosures.jsonl", rows)
    histories = list(read_rows(folder / "private/histories.jsonl"))
    return rows, histories, updates


def generate(folder, split, seed):
    require(not folder.exists(), "choose a fresh output directory")
    folder.mkdir(mode=0o700, parents=True)
    (folder / "private").mkdir(mode=0o700)
    (folder / "visible").mkdir()
    rows, histories, updates = build(seed, split)
    for name, data in visible(rows, updates).items():
        lines(folder / "visible" / name, data)
    dump(
        folder / "visible/schedule.json",
        dict(start=at(0), end=at(HORIZON), query_days=CONFIG["query_days"]),
    )
    estimates = CONFIG["annual_estimates"]
    noisy = dict(estimates)
    noisy["P35"], noisy["P6"] = noisy["P6"], noisy["P35"]
    dump(
        folder / "visible/mutability.json",
        dict(
            annual=estimates,
            high=CONFIG["high"],
            noisy=noisy,
            neutral={key: 0.5 for key in estimates},
        ),
    )
    lines(folder / "private/histories.jsonl", histories)
    if split == "evaluation":
        dump(folder / "private/seed.json", dict(seed=seed))
    saved = read(folder)
    require(saved == (rows, histories, updates), "round trip")
    counts = validation.validate(*saved, fixture=split == "fixtures")
    checks = {}
    if split != "fixtures":
        slots = adapters.benchmark(histories)
        dump(folder / "visible/benchmark.json", slots)
        payloads = adapters.export(rows, slots)
        lines(folder / "visible/baselines.jsonl", payloads)
        adapters.validate_export(
            rows, slots, list(read_rows(folder / "visible/baselines.jsonl"))
        )
        checks["benchmark"] = dict(slots=len(slots), documents=len(payloads))
        if split == "evaluation":
            checks["development"] = validation.disjoint(read(DEV), saved)
            checks["fixtures"] = validation.disjoint(read(FIX), saved)
        else:
            checks["fixtures"] = validation.disjoint(read(FIX), saved)
    summary = audit.audit(rows, histories)
    dump(folder / "private/audit.json", summary)
    if split != "fixtures":
        for category in ("incorrect", "outdated", "genuine"):
            require(
                summary["by_panel"]["B"]["repeats"][category]["independent"] > 0,
                "repeat coverage",
            )
        for key in (
            "returns",
            "silent_transitions",
            "initial_errors",
            "copies",
            "historical",
            "unknown_origin",
        ):
            require(
                summary["by_panel"]["B"]["counts"][key] > 0, "process coverage " + key
            )
        checks["panel_documents"] = {
            k: len(
                {
                    l["observation_id"]
                    for h in histories
                    if h["panel"] == k
                    for l in h["labels"]
                }
            )
            for k in counts
        }
    checks.update(
        panels=counts,
        observations=len(rows),
        slots=len({o.slot for o in rows}),
        disclosures=len(updates),
        status="passed",
    )
    dump(folder / "private/validation.json", checks)
    manifest = dict(
        version=CONFIG["version"],
        split=split,
        configuration=CONFIG,
        configuration_sha256=digest(HOME / "config.json"),
        generator_sha256=code_hashes(),
        created_at=timestamp(datetime.now(timezone.utc)),
        python=platform.python_version(),
        dependencies="Python standard library",
        source="Synthetic, authored for MA-BMF",
        limitations=[
            "single-valued slots",
            "simulated source behavior",
            "shared predicate vocabulary",
        ],
        seed_commitment=sha256(str(seed).encode()).hexdigest(),
        files=inventory(folder),
        validation=checks,
    )
    if split != "evaluation":
        manifest["seed"] = seed
    dump(folder / "manifest.json", manifest)
    print(split, checks if split != "evaluation" else "validated and sealed")


def check(folder):
    manifest = json.loads((folder / "manifest.json").read_text())
    require(manifest["files"] == inventory(folder), "artifact hashes")
    require(
        manifest["generator_sha256"] == code_hashes()
        and manifest["configuration_sha256"] == digest(HOME / "config.json"),
        "generator drift",
    )
    split = manifest["split"]
    seed = (
        manifest.get("seed")
        if split != "evaluation"
        else json.loads((folder / "private/seed.json").read_text())["seed"]
    )
    require(
        sha256(str(seed).encode()).hexdigest() == manifest["seed_commitment"],
        "seed commitment",
    )
    saved = read(folder)
    validation.validate(*saved, fixture=split == "fixtures")
    require(saved == build(seed, split), "reproduction")
    require(
        json.loads((folder / "private/audit.json").read_text())
        == audit.audit(*saved[:2]),
        "audit drift",
    )
    if split != "fixtures":
        slots = json.loads((folder / "visible/benchmark.json").read_text())
        require(slots == adapters.benchmark(saved[1]), "benchmark selection")
        adapters.validate_export(
            saved[0], slots, list(read_rows(folder / "visible/baselines.jsonl"))
        )
        validation.disjoint(read(FIX), saved)
    if split == "evaluation":
        validation.disjoint(read(DEV), saved)
    print(split, "hashes, round trip, regeneration and validation passed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command",
        choices=["fixtures", "development", "seal", "check", "audit", "export"],
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    command = args.command
    if command in ("fixtures", "development"):
        seed = CONFIG["development_seed"] + (command == "fixtures")
        generate(args.output or (FIX if command == "fixtures" else DEV), command, seed)
    elif command == "seal":
        require(
            args.output and not args.output.resolve().is_relative_to(Path.cwd()),
            "use a new directory outside the repo",
        )
        check(FIX)
        check(DEV)
        os.umask(0o077)
        generate(args.output, "evaluation", secrets.randbits(256))
        check(args.output)
        print("Public commitment", digest(args.output / "manifest.json"))
        print(json.loads((args.output / "private/validation.json").read_text()))
    elif command == "check":
        if not args.output:
            check(FIX)
        check(args.output or DEV)
    elif command == "audit":
        print(json.dumps(audit.audit(*read(args.output or DEV)[:2]), indent=2))
    elif command == "export":
        folder = args.output or DEV
        rows = load_observations(folder / "visible/observations.jsonl")
        slots = json.loads((folder / "visible/benchmark.json").read_text())
        payloads = adapters.export(rows, slots)
        adapters.validate_export(rows, slots, payloads)
        for payload in payloads:
            print(encode(payload))


if __name__ == "__main__":
    main()
