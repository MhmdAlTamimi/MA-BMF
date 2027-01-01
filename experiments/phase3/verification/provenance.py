"""Identify the code that actually ran, even when HEAD predates local edits."""
import hashlib
import json
import platform
from pathlib import Path
import subprocess

from ..resolver.__main__ import digest
from ..schemas import require

START = "036e8a4e72e1999aa240d6d6125c8132a010bdff"
ARCHIVE = Path("results/phase3/refinement_development/20261231T220027.989625Z")
ROOT = Path("data/phase3/v1")


def git(*args):
    return subprocess.check_output(["git", *args], text=True).rstrip()


def snapshot(command):
    head = git("rev-parse", "HEAD")
    status = git("status", "--porcelain=v1", "--untracked-files=all").splitlines()
    sources = sorted(Path("experiments/phase3").rglob("*.py")) + [
        Path("src/mabmf/belief.py")
    ]
    return dict(
        starting_commit=head,
        executed_commit=None if status else head,
        implementation="uncommitted" if status else "clean commit",
        working_tree=status,
        branch=git("branch", "--show-current"),
        code={str(p): digest(p) for p in sources},
        commands=[command],
        dependencies={"python_standard_library": platform.python_version()},
        python=platform.python_version(),
        platform=platform.platform(),
    )


def check_archive():
    manifest = ARCHIVE / "manifest.json"
    require(
        digest(manifest)
        == "188f68737b301f456972615b6683cacd26f9c820fd82bd7c3fc061c3d70075a9",
        "archive manifest",
    )
    data = json.loads(manifest.read_text())
    for path, sha in data["code"].items():
        source = subprocess.check_output(["git", "show", START + ":" + path])
        require(hashlib.sha256(source).hexdigest() == sha, "committed source: " + path)
    for base, items in ((ARCHIVE, data["artifacts"]), (Path(), data["inputs"])):
        for path, sha in items.items():
            require(digest(base / path) == sha, "archived input/output: " + path)
    require(
        digest(ARCHIVE / "configurations.json") == data["config_sha256"],
        "configuration",
    )
    spec = data["specification"]
    require(
        digest(Path(spec["specification"])) == spec["sha256"], "study specification"
    )
    return data
