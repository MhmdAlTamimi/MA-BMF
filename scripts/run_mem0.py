"""Run one Mem0 method on one dataset and record what Mem0 stores after each
document. One script serves every Mem0 method in src/mabmf/methods.py; each
method names the Python environment that has its Mem0 version installed.

Behaviour checked in the installed source:
* 2.2.1: add() runs one LLM extraction call and only ever emits ADD; nothing
  stored is updated or deleted during ingestion. No graph store.
* 1.0.11: add() extracts facts, retrieves similar memories, and an LLM decides
  ADD / UPDATE / DELETE / NONE (DELETE removes the memory). With graph memory
  (Neo4j), conflicting relations are marked valid=false, not removed.
* Neither version accepts a document date (2.2.1 refuses add(timestamp=...);
  1.0.11 has no such argument), so the date is written into the message text
  ("Published on YYYY-MM-DD.").

Usage:
    .venv/Scripts/python scripts/run_mem0.py --dataset handwritten-ceo --method mem0-2.2.1-default
    .venvs/mem0-1.0.11/Scripts/python scripts/run_mem0.py --dataset handwritten-ceo --method mem0-1.0.11-vector
    .venvs/mem0-1.0.11/Scripts/python scripts/run_mem0.py --dataset handwritten-ceo --method mem0-1.0.11-graph
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import os
import shutil
import sys
import time
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from mabmf.common import load_settings, load_stream, write_run_info  # noqa: E402
from mabmf.methods import get_dataset, get_method  # noqa: E402

load_settings()

from mem0 import Memory  # noqa: E402
from mem0.utils.factory import LlmFactory  # noqa: E402

from mabmf.frameworks.mem0 import ClaudeCliMem0LLM  # noqa: E402
from mabmf.frameworks.llm import ClaudeCLI  # noqa: E402

# Mem0 user id. Kept as "step1" (the name from before the restructure): Mem0's graph prompts
# include it, so changing it would invalidate the recorded LLM replies.
USER = "step1"


@contextmanager
def llm_override(llm):
    """Mem0 only accepts LLM providers from a fixed list. While the Memory
    object is built, hand it our Claude-CLI LLM instead of a provider client."""
    original = LlmFactory.create
    LlmFactory.create = classmethod(lambda cls, *a, **k: llm)
    try:
        yield
    finally:
        LlmFactory.create = original


def snapshot(m: Memory) -> dict[str, dict]:
    try:  # 2.x API
        res = m.get_all(filters={"user_id": USER}, top_k=1000)
    except TypeError:  # 1.0.x API
        res = m.get_all(user_id=USER, limit=1000)
    items = res.get("results", res) if isinstance(res, dict) else res
    return {it["id"]: {"id": it["id"], "memory": it["memory"], "metadata": it.get("metadata"),
                       "created_at": it.get("created_at"), "updated_at": it.get("updated_at")}
            for it in items}


GRAPH_QUERY = """
MATCH (n:`__Entity__` {user_id: $user})-[r]->(m:`__Entity__` {user_id: $user})
RETURN elementId(r) AS id, n.name AS source, type(r) AS relationship, m.name AS target,
       coalesce(r.valid, true) AS valid, toString(r.invalidated_at) AS invalidated_at,
       toString(r.created_at) AS created_at
"""


def graph_driver():
    from neo4j import GraphDatabase
    return GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))


def graph_snapshot(driver) -> dict[str, dict]:
    records, _, _ = driver.execute_query(GRAPH_QUERY, user=USER)
    return {r["id"]: dict(r) for r in records}


def ask(m: Memory, question: str) -> dict:
    """Mem0's own search (default settings) for a question; reads only. With graph
    memory Mem0 makes one LLM call here to find the entities in the question.
    Used by streams whose documents carry a question (HoH)."""
    res = m.search(question, user_id=USER)
    items = res.get("results", []) if isinstance(res, dict) else res
    return {"memories": [{"id": it.get("id"), "memory": it.get("memory"), "score": it.get("score"),
                          "metadata": it.get("metadata"), "created_at": it.get("created_at"),
                          "updated_at": it.get("updated_at")} for it in items],
            "relations": res.get("relations") if isinstance(res, dict) else None}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, help="dataset name in src/mabmf/methods.py")
    ap.add_argument("--method", required=True, help="method name in src/mabmf/methods.py")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    dataset = get_dataset(args.dataset)
    variant = get_method(args.method, args.dataset)
    if variant["framework"] != "mem0":
        raise SystemExit(f"{args.method} is not a Mem0 method")
    import importlib.metadata as md
    installed = md.version("mem0ai")
    if installed != variant["version"]:
        raise SystemExit(f"{args.method} needs mem0ai {variant['version']} but this environment has {installed}; "
                         f"run it with {variant['python_env']}")
    OUT = dataset["results"] / args.method
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

    if OUT.exists():
        for p in ("qdrant", "history.db"):
            q = OUT / p
            shutil.rmtree(q, ignore_errors=True) if q.is_dir() else q.unlink(missing_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    stream = load_stream(dataset["stream"])[: args.limit]
    write_run_info(OUT, variant, {"documents": len(stream), "dataset": args.dataset,
                                  "llm": {"backend": os.getenv("MABMF_LLM"), "model": os.getenv("MABMF_CLAUDE_MODEL"),
                                          "effort": os.getenv("MABMF_CLAUDE_EFFORT")}})

    cli = ClaudeCLI.from_env(cache_path=OUT / "llm_cache.jsonl")
    config = {
        "llm": {"provider": "anthropic", "config": {}},  # replaced by llm_override
        "embedder": {"provider": "huggingface",
                     "config": {"model": os.getenv("MABMF_EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
                                "embedding_dims": 384}},
        "vector_store": {"provider": "qdrant",
                         "config": {"collection_name": "step1", "path": str(OUT / "qdrant"),
                                    "on_disk": True, "embedding_model_dims": 384}},
        "history_db_path": str(OUT / "history.db"),
    }
    if variant["options"].get("fact_extraction_prompt"):
        config["custom_fact_extraction_prompt"] = variant["options"]["fact_extraction_prompt"]
    use_graph = variant["options"].get("graph", False)
    driver = None
    if use_graph:
        config["graph_store"] = {"provider": "neo4j",
                                 "config": {"url": os.environ["NEO4J_URI"], "username": os.environ["NEO4J_USER"],
                                            "password": os.environ["NEO4J_PASSWORD"], "base_label": True}}
        driver = graph_driver()
        # Remove only Mem0's own step-1 nodes (Graphiti's nodes have a different label).
        driver.execute_query("MATCH (n:`__Entity__` {user_id: $user}) DETACH DELETE n", user=USER)
    with llm_override(ClaudeCliMem0LLM(cli)):
        m = Memory.from_config(config)

    trace_path = OUT / "trace.jsonl"
    trace_path.write_text("", encoding="utf-8")
    before = snapshot(m)
    g_before = graph_snapshot(driver) if driver else {}
    for ep in stream:
        t0 = time.time()
        content = f"Published on {ep.published.date().isoformat()}. {ep.text}"
        res = m.add([{"role": "user", "content": content}], user_id=USER,
                    metadata={"episode": ep.id, "published": ep.published.date().isoformat()})
        after = snapshot(m)
        events = res.get("results", res) if isinstance(res, dict) else res
        graph = {}
        if driver:
            g_after = graph_snapshot(driver)
            graph = {
                "relations_returned": res.get("relations") if isinstance(res, dict) else None,
                "added": [g_after[k] for k in g_after if k not in g_before],
                "invalidated": [g_after[k] for k in g_after if k in g_before and g_before[k]["valid"] and not g_after[k]["valid"]],
                "removed": [g_before[k] for k in g_before if k not in g_after],
            }
            g_before = g_after
        rec = {
            "episode": ep.id, "published": ep.published.date().isoformat(), "text": ep.text,
            "label": {"slot": ep.slot, "claim": ep.claim, "case": ep.case,
                      "true_at_publication": ep.true_at_publication},
            "events": events,
            "added": [after[u] for u in after if u not in before],
            "removed": [before[u] for u in before if u not in after],
            "changed": [{"before": before[u], "after": after[u]} for u in after
                        if u in before and before[u]["memory"] != after[u]["memory"]],
            "graph": graph,
            "seconds": round(time.time() - t0, 1),
        }
        if ep.question:
            rec["question"] = ep.question
            rec["retrieved"] = ask(m, ep.question)
        with trace_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
        print(f"{ep.id} {ep.published.date()} +{len(rec['added'])} added, {len(rec['removed'])} removed, "
              f"{len(rec['changed'])} changed, {rec['seconds']}s  {cli.stats()}", flush=True)
        before = after

    with (OUT / "memories_final.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["episode", "published", "memory", "id"])
        for it in sorted(before.values(), key=lambda x: (x["metadata"] or {}).get("published", "")):
            md = it["metadata"] or {}
            w.writerow([md.get("episode"), md.get("published"), it["memory"], it["id"]])
    questions = list(dict.fromkeys(ep.question for ep in stream if ep.question))
    if questions:  # every question once more at the end of the stream
        with (OUT / "final_retrieval.jsonl").open("w", encoding="utf-8") as f:
            for q in questions:
                f.write(json.dumps({"question": q, "retrieved": ask(m, q)}, ensure_ascii=False, default=str) + "\n")
    if driver:
        with (OUT / "graph_final.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["source", "relationship", "target", "valid", "invalidated_at", "created_at"])
            for r in sorted(g_before.values(), key=lambda x: (x["source"], x["relationship"])):
                w.writerow([r["source"], r["relationship"], r["target"], r["valid"], r["invalidated_at"], r["created_at"]])
        driver.close()
    print("done", cli.stats())


if __name__ == "__main__":
    main()
