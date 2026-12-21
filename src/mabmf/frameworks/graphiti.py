"""Adapters that let Graphiti and Mem0 run on the Claude CLI and a local embedder.

Nothing here changes how either framework detects or settles conflicts. The
adapters only replace the model providers (LLM, embedder, reranker), which is
what step 1 ("check the base framework, unmodified") needs.
"""

from __future__ import annotations

import asyncio
import json
import threading
from functools import lru_cache
from typing import Any

from graphiti_core.cross_encoder.client import CrossEncoderClient
from graphiti_core.embedder.client import EmbedderClient
from graphiti_core.llm_client.client import LLMClient
from graphiti_core.llm_client.config import LLMConfig, ModelSize
from graphiti_core.prompts.models import Message
from pydantic import BaseModel

from mabmf.frameworks.llm import ClaudeCLI


# --------------------------------------------------------------------- embedder
@lru_cache(maxsize=2)
def _sentence_model(name: str):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(name, device="cpu")


class LocalEmbedder(EmbedderClient):
    """Graphiti embedder backed by a local sentence-transformers model."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        self._model = _sentence_model(model_name)
        self._lock = threading.Lock()

    def _encode(self, texts: list[str]) -> list[list[float]]:
        with self._lock:
            vecs = self._model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        return [v.tolist() for v in vecs]

    async def create(self, input_data) -> list[float]:
        text = input_data if isinstance(input_data, str) else " ".join(map(str, input_data))
        return (await asyncio.to_thread(self._encode, [text]))[0]

    async def create_batch(self, input_data_list: list[str]) -> list[list[float]]:
        return await asyncio.to_thread(self._encode, list(input_data_list))


class NoRerank(CrossEncoderClient):
    """Keeps the search order. Graphiti's ingestion path does not rerank;
    this only stops Graphiti from creating its default OpenAI reranker."""

    async def rank(self, query: str, passages: list[str]) -> list[tuple[str, float]]:
        n = len(passages)
        return [(p, 1.0 - i / max(n, 1)) for i, p in enumerate(passages)]


# ---------------------------------------------------------------- graphiti LLM
def _split_messages(messages: list[Message]) -> tuple[str, str]:
    system = "\n\n".join(m.content for m in messages if m.role == "system")
    rest = [m for m in messages if m.role != "system"]
    if len(rest) == 1:
        user = rest[0].content
    else:
        user = "\n\n".join(f"[{m.role}]\n{m.content}" for m in rest)
    return system, user


def _strip_titles(schema: Any) -> Any:
    """Pydantic adds 'title' keys everywhere; they are noise for the model."""
    if isinstance(schema, dict):
        return {k: _strip_titles(v) for k, v in schema.items() if k != "title"}
    if isinstance(schema, list):
        return [_strip_titles(v) for v in schema]
    return schema


class ClaudeCliGraphitiClient(LLMClient):
    """Graphiti LLMClient that sends each request through ``claude -p``."""

    def __init__(self, cli: ClaudeCLI):
        super().__init__(LLMConfig(model=cli.model, small_model=cli.model), cache=False)
        self.cli = cli

    async def _generate_response(
        self,
        messages: list[Message],
        response_model: type[BaseModel] | None = None,
        max_tokens: int = 0,
        model_size: ModelSize = ModelSize.medium,
        *,
        model: str | None = None,
    ) -> dict[str, Any]:
        system, user = _split_messages(messages)
        if response_model is not None:
            schema = _strip_titles(response_model.model_json_schema())
            tag = f"graphiti:{response_model.__name__}"
        else:
            schema = {"type": "object"}
            tag = "graphiti:free"
        out = await self.cli.complete(system, user, schema, tag=tag)
        if isinstance(out, str):
            out = json.loads(out)
        return out
