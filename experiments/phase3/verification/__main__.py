"""Run the fixed Phase 3.5 audit, or independently verify an approved checkout."""
import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from ..refinement.runner import TESTS, now
from ..resolver.__main__ import digest, write_json
from ..schemas import require
from .provenance import START, ARCHIVE, ROOT, check_archive, snapshot
from .recognition import summaries, timelines, SEED, DRAWS
from .replay import regression

DESTINATION = Path("results/phase3/pre_freeze_verification")
SUITES = [*TESTS, "experiments.phase3.verification.test_verification"]
COMMAND = "python3.11 -m experiments.phase3.verification"


def protect_data(event, args):
    if (
        event not in ("open", "os.listdir", "os.scandir")
        or not args
        or not isinstance(args[0], (str, bytes))
    ):
        return
    path = Path(os.path.abspath(os.fsdecode(args[0])))
    if path.is_relative_to(DATA_ROOT):
        relative = path.relative_to(DATA_ROOT)
        if not relative.parts or relative.parts[0] not in ("development", "fixtures"):
            raise PermissionError("Phase 3.5 input outside the allowed splits")
        if event == "open" and args[2] & (
            os.O_RDWR | os.O_WRONLY | os.O_CREAT | os.O_TRUNC
        ):
            raise PermissionError("frozen input")


DATA_ROOT = ROOT.absolute()


def verify_output(base, identity):
    require(base.resolve().parent == DESTINATION.resolve(), "verification directory")
    manifest = json.loads((base / "manifest.json").read_text())
    require(
        manifest["code"] == identity["code"],
        "source hashes differ from reviewed implementation",
    )
    for key, value in manifest["artifacts"].items():
        require(
            (base / key).resolve().parent == base.resolve()
            and digest(base / key) == value,
            key,
        )
    return manifest


def execute(out, identity):
    start = now()
    archived = check_archive()
    with (out / "tests.log").open("w") as stream:
        tests = unittest.TextTestRunner(stream=stream, verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromNames(SUITES)
        )
    require(tests.wasSuccessful() and not tests.skipped, "test failure")
    print("Tests passed", tests.testsRun, flush=True)
    differences = regression(out)
    print("Replay complete", differences, "changed metric cells", flush=True)
    timelines(out)
    summaries(out)
    require(
        all(digest(Path(path)) == sha for path, sha in identity["code"].items()),
        "source changed during run",
    )
    manifest = dict(
        **identity,
        baseline_commit=START,
        archived_run=str(ARCHIVE),
        archive_manifest_sha256=digest(ARCHIVE / "manifest.json"),
        config_sha256=archived["config_sha256"],
        configurations=80,
        inputs=archived["inputs"],
        specification=archived["specification"],
        start=start.isoformat(),
        end=now().isoformat(),
        seeds=dict(paired=SEED, folds=SEED),
        bootstrap_draws=DRAWS,
        tests=dict(suites=SUITES, count=tests.testsRun, failed=0, skipped=0),
        artifacts={p.name: digest(p) for p in sorted(out.iterdir()) if p.is_file()},
    )
    write_json(out / "manifest.json", manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify", type=Path, help="replay and compare with a saved Phase 3.5 audit"
    )
    parser.add_argument("--require-clean", action="store_true")
    args = parser.parse_args()
    sys.addaudithook(protect_data)
    identity = snapshot(" ".join([COMMAND, *sys.argv[1:]]))
    if args.require_clean:
        require(identity["executed_commit"], "clean Git checkout required")
    if args.verify:
        saved = verify_output(args.verify, identity)
        with TemporaryDirectory() as folder:
            fresh = execute(Path(folder), identity)
            for key in (
                "config_sha256",
                "inputs",
                "specification",
                "seeds",
                "bootstrap_draws",
                "configurations",
                "tests",
                "archive_manifest_sha256",
            ):
                require(fresh[key] == saved[key], "manifest drift: " + key)
            require(
                fresh["artifacts"].keys() == saved["artifacts"].keys(), "artifact set"
            )
            for key, sha in fresh["artifacts"].items():
                if key != "tests.log":
                    require(saved["artifacts"].get(key) == sha, "audit drift: " + key)
            print(
                "Verified all deterministic outputs",
                identity["executed_commit"] or "uncommitted sources",
            )
    else:
        out = DESTINATION / now().strftime("%Y%m%dT%H%M%S.%fZ")
        out.mkdir(parents=True)
        print(out, flush=True)
        execute(out, identity)


if __name__ == "__main__":
    main()
