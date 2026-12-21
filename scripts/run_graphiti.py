"""Run one Graphiti-based method (a Graphiti baseline or MA-BMF) on one dataset.

After every document the script reads all fact edges from Neo4j and compares
them with the previous snapshot, so the record shows exactly which edges were
created and which were invalidated (invalid_at / expired_at set), and when.
Datasets and methods are defined in src/mabmf/methods.py; the run goes to
<dataset results>/<method>/.

Usage:
    .venv/Scripts/python scripts/run_graphiti.py --dataset handwritten-ceo --method graphiti-0.32.1-default
    .venv/Scripts/python scripts/run_graphiti.py --dataset wikidata-synthetic-v2/dev --method mabmf-graphiti-E4-W1-t0.50
    [--limit N] [--keep]
"""

from __future__ import annotations

import argparse
import dataclasses
import asyncio
import csv
import json
import logging
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from mabmf.common import iso, load_settings, load_stream, write_run_info  # noqa: E402
from mabmf.methods import get_dataset, get_method  # noqa: E402

load_settings()

from graphiti_core import Graphiti  # noqa: E402
from graphiti_core.nodes import EpisodeType  # noqa: E402
from graphiti_core.utils.maintenance.graph_data_operations import clear_data  # noqa: E402

from graphiti_core.utils.maintenance import edge_operations  # noqa: E402

from mabmf.belief import CONFIGS, WEIGHT_SETS  # noqa: E402
from mabmf.frameworks.graphiti import ClaudeCliGraphitiClient, LocalEmbedder, NoRerank  # noqa: E402
from mabmf.graphiti_policy import MabmfPolicy  # noqa: E402
from mabmf.store import FactStore  # noqa: E402
from mabmf.frameworks.llm import ClaudeCLI  # noqa: E402

from pydantic import BaseModel  # noqa: E402



# Declared relation types (Graphiti shows their docstrings to the LLM): src/mabmf/fact_types.py
from mabmf.fact_types import EDGE_TYPES  # noqa: E402

EDGE_QUERY = """
MATCH (s:Entity)-[e:RELATES_TO]->(t:Entity)
WHERE e.group_id = $group
RETURN e.uuid AS uuid, s.name AS source, e.name AS relation, t.name AS target,
       e.fact AS fact, e.valid_at AS valid_at, e.invalid_at AS invalid_at,
       e.expired_at AS expired_at, e.created_at AS created_at, e.episodes AS episodes
"""


async def snapshot(graphiti: Graphiti, group: str) -> dict[str, dict]:
    records, _, _ = await graphiti.driver.execute_query(EDGE_QUERY, group=group)
    snap = {}
    for r in records:
        d = dict(r)
        for k in ("valid_at", "invalid_at", "expired_at", "created_at"):
            d[k] = iso(d[k])
        snap[d["uuid"]] = d
    return snap


def diff(before: dict, after: dict) -> dict:
    created = [after[u] for u in after if u not in before]
    changed = []
    for u in after:
        if u in before:
            fields = {k: (before[u][k], after[u][k]) for k in ("valid_at", "invalid_at", "expired_at", "fact")
                      if before[u][k] != after[u][k]}
            if fields:
                changed.append({"edge": after[u], "changes": fields})
    removed = [before[u] for u in before if u not in after]
    return {"created": created, "changed": changed, "removed": removed}


async def ask(graphiti: Graphiti, group: str, question: str) -> list[dict]:
    """Graphiti's own search (default settings, 10 facts) for a question; reads only.
    Used by streams whose documents carry a question (HoH)."""
    edges = await graphiti.search(question, group_ids=[group])
    return [{"uuid": e.uuid, "fact": e.fact, "relation": e.name, "valid_at": iso(e.valid_at),
             "invalid_at": iso(e.invalid_at), "expired_at": iso(e.expired_at)} for e in edges]


def dump_store(store: FactStore, path: Path) -> None:
    """The fact store as readable JSON (the SQLite file stays the source)."""
    out = {}
    for t in ("facts", "accepted", "changes", "conflicts", "observations"):
        rows = [dict(r) for r in store.db.execute(f"SELECT * FROM {t}").fetchall()]
        for r in rows:
            for k in ("inputs", "recomputations"):
                if k in r and isinstance(r[k], str):
                    r[k] = json.loads(r[k])
        out[t] = rows
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, help="dataset name in src/mabmf/methods.py, e.g. wikidata-synthetic-v2/dev")
    ap.add_argument("--method", required=True, help="method name in src/mabmf/methods.py")
    ap.add_argument("--limit", type=int, default=None, help="only the first N documents")
    ap.add_argument("--keep", action="store_true", help="do not clear earlier data of this group first")
    args = ap.parse_args()
    dataset = get_dataset(args.dataset)
    variant = get_method(args.method, args.dataset)
    if variant["framework"] != "graphiti":
        raise SystemExit(f"{args.method} is not a Graphiti method")
    # Graphiti group id, cleared before the run; one per dataset and method, so runs can go in parallel
    GROUP = dataset["group"] + "-" + re.sub(r"[^A-Za-z0-9_-]", "-", args.method)
    RESULTS = dataset["results"]
    OUT = RESULTS / args.method
    wanted = variant["options"].get("edge_types")
    episode_kwargs = {}
    if wanted:
        episode_kwargs["edge_types"] = {k: EDGE_TYPES[k] for k in wanted}

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    # Neo4j notices about deprecated procedures and not-yet-used properties are noise here.
    logging.getLogger("neo4j.notifications").setLevel(logging.ERROR)
    OUT.mkdir(parents=True, exist_ok=True)
    stream = load_stream(dataset["stream"])[: args.limit]
    write_run_info(OUT, variant, {"documents": len(stream), "dataset": args.dataset, "stream": str(dataset["stream"]),
                                  "group": GROUP,
                                  "llm": {"backend": os.getenv("MABMF_LLM"), "model": os.getenv("MABMF_CLAUDE_MODEL"),
                                          "effort": os.getenv("MABMF_CLAUDE_EFFORT")}})

    seeds = [RESULTS / v / "llm_cache.jsonl" for v in variant["options"].get("reuse_llm_cache_from", [])]
    cli = ClaudeCLI.from_env(cache_path=OUT / "llm_cache.jsonl", seed_caches=seeds)

    policy = None
    mab = variant["options"].get("mabmf")
    if mab:
        db_path = OUT / "mabmf.db"
        db_path.unlink(missing_ok=True)
        mut_seeds = [RESULTS / v / "mutability_cache.jsonl"
                     for v in variant["options"].get("reuse_llm_cache_from", [])]
        policy = MabmfPolicy(
            store=FactStore(db_path),
            cfg=dataclasses.replace(CONFIGS[mab["config"]], counting=mab.get("counting", "belief_stated"),
                                    start_count=float(mab.get("start_count", 0.0))),
            weights=WEIGHT_SETS[mab["weights"]],
            threshold=float(mab["threshold"]),
            mutability_cli=ClaudeCLI.from_env(cache_path=OUT / "mutability_cache.jsonl", seed_caches=mut_seeds),
            original_rule=edge_operations._apply_temporal_invalidation)
        # Components 4-6 take the place of Graphiti's conflict rule (see mabmf/graphiti_policy.py).
        edge_operations._apply_temporal_invalidation = policy.hook

    graphiti = Graphiti(
        os.environ["NEO4J_URI"], os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"],
        llm_client=ClaudeCliGraphitiClient(cli),
        embedder=LocalEmbedder(os.getenv("MABMF_EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")),
        cross_encoder=NoRerank(),
    )
    try:
        await graphiti.build_indices_and_constraints()
        if not args.keep:
            await clear_data(graphiti.driver, group_ids=[GROUP])

        trace_path = OUT / "trace.jsonl"
        trace_path.write_text("", encoding="utf-8")
        before = await snapshot(graphiti, GROUP)
        for ep in stream:
            t0 = time.time()
            if policy:
                policy.start_episode(ep.id, ep.published)
            res = await graphiti.add_episode(
                name=ep.id,
                episode_body=ep.text,
                source=EpisodeType.text,
                source_description=dataset["source"],
                reference_time=ep.published,
                group_id=GROUP,
                **episode_kwargs,
            )
            mab_rec = None
            if policy:
                await policy.after_episode(res, graphiti.driver)
                obs = policy.store.db.execute(
                    "SELECT o.fact_id, f.subject_name, f.predicate, o.value_name, o.kind FROM observations o "
                    "JOIN facts f ON o.fact_id=f.fact_id WHERE o.episode=?", (ep.id,)).fetchall()
                mab_rec = {"conflicts": policy.store.conflicts_for_episode(ep.id),
                           "recomputed": policy.store.recomputed_in_episode(ep.id),
                           "observations": [dict(o) for o in obs], "notes": policy.notes,
                           # what retrieval returns after this document (component 8: accepted values only)
                           "accepted": [dict(r) for r in policy.store.db.execute(
                               "SELECT f.subject_name, f.predicate, a.value_name, a.edge_uuid FROM accepted a "
                               "JOIN facts f ON a.fact_id=f.fact_id").fetchall()]}
            after = await snapshot(graphiti, GROUP)
            d = diff(before, after)
            rec = {
                "episode": ep.id, "published": ep.published.date().isoformat(), "text": ep.text,
                "label": {"slot": ep.slot, "claim": ep.claim, "case": ep.case,
                          "true_at_publication": ep.true_at_publication},
                "episode_edges": [e.uuid for e in res.edges],
                "nodes": [n.name for n in res.nodes],
                **d,
                "mabmf": mab_rec,
                "seconds": round(time.time() - t0, 1),
            }
            if ep.question:
                rec["question"] = ep.question
                rec["retrieved"] = await ask(graphiti, GROUP, ep.question)
            with trace_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            print(f"{ep.id} {ep.published.date()} +{len(d['created'])} edges, "
                  f"{len(d['changed'])} changed, {rec['seconds']}s  {cli.stats()}", flush=True)
            before = after

        with (OUT / "edges_final.csv").open("w", newline="", encoding="utf-8") as f:
            cols = ["source", "relation", "target", "fact", "valid_at", "invalid_at", "expired_at", "created_at", "uuid"]
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for e in sorted(before.values(), key=lambda x: (x["source"] or "", x["relation"] or "", x["valid_at"] or "")):
                w.writerow(e)
        if policy:
            dump_store(policy.store, OUT / "mabmf_facts.json")
        questions = list(dict.fromkeys(ep.question for ep in stream if ep.question))
        if questions:  # every question once more at the end of the stream
            with (OUT / "final_retrieval.jsonl").open("w", encoding="utf-8") as f:
                for q in questions:
                    f.write(json.dumps({"question": q, "retrieved": await ask(graphiti, GROUP, q)},
                                       ensure_ascii=False) + "\n")
        print("done", cli.stats())
    finally:
        await graphiti.close()


if __name__ == "__main__":
    asyncio.run(main())
