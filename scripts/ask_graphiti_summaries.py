"""Final questions on a finished Graphiti run, with entity summaries (a side check).

The runner asks with Graphiti's basic search, which returns facts (edges) only. Graphiti
also keeps a summary per entity, and a value of a single thing (e.g. "135 stations") can
end up only there. The Zep paper's retrieval context holds facts and entity summaries,
so this asks every question again on the final graph with both: the basic search
(10 facts) plus Graphiti's node search recipe NODE_HYBRID_SEARCH_RRF (10 entities).
Reads only; no LLM call. Writes <run>/final_retrieval_summaries.jsonl, which
scripts/evaluate_hoh.py scores as an extra row.

Usage:
    .venv/Scripts/python scripts/ask_graphiti_summaries.py --dataset hoh-edited/dev --method graphiti-0.32.1-default
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mabmf.common import load_settings, load_stream  # noqa: E402
from mabmf.methods import get_dataset  # noqa: E402

load_settings()

from graphiti_core import Graphiti  # noqa: E402
from graphiti_core.search.search_config_recipes import NODE_HYBRID_SEARCH_RRF  # noqa: E402

from mabmf.frameworks.graphiti import ClaudeCliGraphitiClient, LocalEmbedder, NoRerank  # noqa: E402
from mabmf.frameworks.llm import ClaudeCLI  # noqa: E402
from run_graphiti import ask  # noqa: E402


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--method", required=True)
    args = ap.parse_args()
    ds = get_dataset(args.dataset)
    group = ds["group"] + "-" + re.sub(r"[^A-Za-z0-9_-]", "-", args.method)
    out = ds["results"] / args.method
    cli = ClaudeCLI.from_env(cache_path=out / "llm_cache.jsonl")  # not called by search
    graphiti = Graphiti(os.environ["NEO4J_URI"], os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"],
                        llm_client=ClaudeCliGraphitiClient(cli),
                        embedder=LocalEmbedder(os.getenv("MABMF_EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")),
                        cross_encoder=NoRerank())
    try:
        questions = list(dict.fromkeys(ep.question for ep in load_stream(ds["stream"]) if ep.question))
        with (out / "final_retrieval_summaries.jsonl").open("w", encoding="utf-8") as f:
            for q in questions:
                nodes = (await graphiti.search_(q, config=NODE_HYBRID_SEARCH_RRF, group_ids=[group])).nodes
                f.write(json.dumps({"question": q, "retrieved": await ask(graphiti, group, q),
                                    "entities": [{"name": n.name, "summary": n.summary} for n in nodes]},
                                   ensure_ascii=False) + "\n")
        print(f"{len(questions)} questions; live LLM calls: {cli.stats()['live_calls']}")
    finally:
        await graphiti.close()


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    asyncio.run(main())
