"""Shared helpers for the experiment scripts."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]


def load_settings() -> None:
    load_dotenv(REPO_ROOT / ".env")
    # Neither framework may phone home during experiments.
    os.environ.setdefault("GRAPHITI_TELEMETRY_ENABLED", "false")
    os.environ.setdefault("MEM0_TELEMETRY", "false")


@dataclass
class Episode:
    id: str
    published: datetime
    text: str
    slot: str
    claim: str
    case: str
    true_at_publication: bool
    question: str | None = None  # HoH streams: asked after the document (search only, nothing is written)


def load_stream(path: Path) -> list[Episode]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    out = []
    for e in data["episodes"]:
        out.append(
            Episode(
                id=e["id"],
                published=datetime.fromisoformat(e["published"]).replace(tzinfo=timezone.utc),
                text=e["text"],
                slot=e["slot"],
                claim=e["claim"],
                case=e["case"],
                true_at_publication=e["true_at_publication"],
                question=e.get("question"),
            )
        )
    return out


def load_variant(variants_file: Path, name: str) -> dict:
    variants = json.loads(Path(variants_file).read_text(encoding="utf-8"))
    if name not in variants:
        known = ", ".join(k for k in variants if not k.startswith("_"))
        raise SystemExit(f"unknown variant {name!r}; known: {known}")
    return {"name": name, **variants[name]}


def write_run_info(out_dir: Path, variant: dict, extra: dict) -> None:
    """Store what was run next to its results: the variant entry, installed
    versions and the time of the run."""
    import importlib.metadata as md
    import platform

    pkgs = {}
    for p in ("graphiti-core", "mem0ai", "neo4j", "qdrant-client", "sentence-transformers"):
        try:
            pkgs[p] = md.version(p)
        except md.PackageNotFoundError:
            pass
    info = {"variant": variant, "packages": pkgs, "python": platform.python_version(),
            "started": datetime.now(timezone.utc).isoformat(), **extra}
    (out_dir / "run_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")


def iso(v) -> str | None:
    """Neo4j / Python datetimes to ISO text (None stays None)."""
    if v is None:
        return None
    if hasattr(v, "to_native"):
        v = v.to_native()
    if isinstance(v, datetime):
        return v.isoformat()
    return str(v)


def mem0_restored(graph: dict, state: dict) -> list:
    """Keys of relations in ``state`` that this document switched back on.

    When Mem0 1.0.11 stores a relation it had ended before, it sets the same relation to
    valid again. The runner's snapshot difference ("added", "invalidated") does not show
    that; Mem0's own reply ("relations_returned") does. Keys are (source, relationship, target).
    """
    returned = (graph.get("relations_returned") or {}).get("added_entities") or []
    stored = {(r["source"], r["relationship"], r["target"]) for group in returned for r in group}
    return [k for k in state if k in stored]
