"""LLM access for the experiments.

Two backends, chosen with the MABMF_LLM setting:

* ``claude-cli``: runs the Claude Code CLI in headless mode (``claude -p``).
  It uses the Claude subscription that Claude Code is logged in with, so no
  API key is needed. Each call is isolated: no tools, no MCP servers, no
  settings, no session saved, and it runs from an empty working folder so no
  CLAUDE.md or project memory is loaded.
* ``replay``: answers only from the response cache. A run that was done once
  with ``claude-cli`` can be repeated exactly, offline and at no cost.

Every live call is written to a JSONL cache keyed by a hash of the request,
so the same request is never sent twice and every run can be audited.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


class LLMUnavailable(RuntimeError):
    """Raised when no response can be produced (CLI failure or replay miss)."""


@dataclass
class ClaudeCLI:
    model: str = "claude-opus-5-5"
    effort: str = "low"
    cache_path: Path = Path("results/llm_cache.jsonl")
    mode: str = "claude-cli"  # or "replay"
    timeout_s: float = 300.0
    max_concurrency: int = 4
    seed_caches: tuple = ()  # read-only caches from earlier runs, reused for identical requests
    calls_live: int = field(default=0, init=False)
    calls_cached: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        self.cache_path = Path(self.cache_path)
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self._cache: dict[str, Any] = {}
        for path in [*map(Path, self.seed_caches), self.cache_path]:
            if path.exists():
                with path.open(encoding="utf-8") as f:
                    for line in f:
                        if line.strip():
                            rec = json.loads(line)
                            self._cache[rec["key"]] = rec["output"]
        self._sem = asyncio.Semaphore(self.max_concurrency)
        self._lock = asyncio.Lock()
        self._exe = shutil.which("claude")
        self._cwd = Path(tempfile.mkdtemp(prefix="mabmf_claude_cwd_"))

    @classmethod
    def from_env(cls, cache_path: Path, seed_caches: tuple = ()) -> "ClaudeCLI":
        return cls(
            seed_caches=tuple(seed_caches),
            model=os.getenv("MABMF_CLAUDE_MODEL", "claude-opus-5-5"),
            effort=os.getenv("MABMF_CLAUDE_EFFORT", "low"),
            mode=os.getenv("MABMF_LLM", "claude-cli"),
            cache_path=cache_path,
        )

    def _key(self, system: str, user: str, schema: dict | None) -> str:
        blob = json.dumps(
            {"model": self.model, "effort": self.effort, "system": system, "user": user, "schema": schema},
            sort_keys=True,
            ensure_ascii=False,
        )
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    async def complete(self, system: str, user: str, schema: dict | None = None, tag: str = "") -> Any:
        """Return parsed JSON when ``schema`` is given, otherwise the text reply."""
        key = self._key(system, user, schema)
        if key in self._cache:
            self.calls_cached += 1
            return self._cache[key]
        if self.mode == "replay":
            raise LLMUnavailable(f"replay mode: no cached response for request {key[:12]} ({tag})")
        if not self._exe:
            raise LLMUnavailable("the `claude` CLI was not found on PATH")

        async with self._sem:
            output = await self._run_cli(system, user, schema)
        self.calls_live += 1
        async with self._lock:
            self._cache[key] = output
            with self.cache_path.open("a", encoding="utf-8") as f:
                rec = {"key": key, "tag": tag, "model": self.model, "system": system,
                       "user": user, "schema": schema, "output": output}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return output

    async def _run_cli(self, system: str, user: str, schema: dict | None) -> Any:
        sys_file = self._cwd / f"sys_{hashlib.md5(system.encode()).hexdigest()}.txt"
        if not sys_file.exists():
            sys_file.write_text(system, encoding="utf-8")
        args = [
            self._exe, "-p",
            "--model", self.model,
            "--effort", self.effort,
            "--tools", "",
            "--strict-mcp-config",
            "--disable-slash-commands",
            "--setting-sources", "",
            "--no-session-persistence",
            "--system-prompt-file", str(sys_file),
            "--output-format", "json",
        ]
        if schema is not None:
            args += ["--json-schema", json.dumps(schema)]

        last_err = ""
        for attempt in range(3):
            proc = await asyncio.create_subprocess_exec(
                *args,
                cwd=str(self._cwd),
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            try:
                out, err = await asyncio.wait_for(proc.communicate(user.encode("utf-8")), self.timeout_s)
            except asyncio.TimeoutError:
                proc.kill()
                last_err = "timeout"
                continue
            try:
                payload = json.loads(out.decode("utf-8"))
            except json.JSONDecodeError:
                last_err = (err or out).decode("utf-8", "replace")[:500]
                continue
            if payload.get("is_error"):
                last_err = str(payload.get("result"))[:500]
                continue
            if schema is not None:
                if payload.get("structured_output") is not None:
                    return payload["structured_output"]
                try:
                    return json.loads(payload.get("result", ""))
                except json.JSONDecodeError:
                    last_err = "no structured output in reply"
                    continue
            return payload.get("result", "")
        raise LLMUnavailable(f"claude CLI failed after 3 attempts: {last_err}")

    def stats(self) -> dict[str, int]:
        return {"live_calls": self.calls_live, "cached_calls": self.calls_cached}
