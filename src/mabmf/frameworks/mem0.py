"""Mem0 adapter: lets Mem0 use the Claude CLI as its LLM.

Kept separate from the Graphiti adapters so that other Mem0 versions can run
in their own environment without graphiti-core installed.

Mem0 asks for JSON in its prompts but relies on the provider's "json_object"
mode, which does not fix the shape. To get the shape Mem0's own prompt asks
for, each call type is matched to the output format written in that prompt:

* 2.2.1 additive extraction  -> {"memory": [{id, text, attributed_to, linked_memory_ids}]}
* 1.0.x fact extraction      -> {"facts": [str]}
* 1.0.x memory update        -> {"memory": [{id, text, event, old_memory}]}
* 1.0.x graph tool calls     -> {"tool_calls": [{name, arguments}]}, the shape
  Mem0's OpenAI provider returns (mem0/llms/openai.py)
"""

from __future__ import annotations

import asyncio
import json

from mabmf.frameworks.llm import ClaudeCLI

# 2.2.1: ADDITIVE_EXTRACTION_PROMPT, "# OUTPUT FORMAT"
MEM0_EXTRACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "memory": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "text": {"type": "string"},
                    "attributed_to": {"type": "string"},
                    "linked_memory_ids": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["id", "text", "attributed_to"],
            },
        }
    },
    "required": ["memory"],
}

# 1.0.x: FACT_RETRIEVAL_PROMPT ('{"facts" : [...]}')
MEM0_FACTS_SCHEMA = {
    "type": "object",
    "properties": {"facts": {"type": "array", "items": {"type": "string"}}},
    "required": ["facts"],
}

# 1.0.x: DEFAULT_UPDATE_MEMORY_PROMPT / get_update_memory_messages
MEM0_UPDATE_SCHEMA = {
    "type": "object",
    "properties": {
        "memory": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "text": {"type": "string"},
                    "event": {"type": "string", "enum": ["ADD", "UPDATE", "DELETE", "NONE"]},
                    "old_memory": {"type": "string"},
                },
                "required": ["id", "text", "event"],
            },
        }
    },
    "required": ["memory"],
}


def _pick_schema(system: str, user: str) -> dict:
    text = system + "\n" + user
    if "linked_memory_ids" in text:
        return MEM0_EXTRACTION_SCHEMA
    if "smart memory manager" in text or '"event"' in text:
        return MEM0_UPDATE_SCHEMA
    if '"facts"' in text:
        return MEM0_FACTS_SCHEMA
    return {"type": "object"}


def _tool_call_schema(tools: list[dict]) -> dict:
    options = []
    for t in tools:
        fn = t["function"]
        options.append({
            "type": "object",
            "properties": {"name": {"type": "string", "enum": [fn["name"]]}, "arguments": fn["parameters"]},
            "required": ["name", "arguments"],
        })
    item = options[0] if len(options) == 1 else {"anyOf": options}
    return {"type": "object", "properties": {"tool_calls": {"type": "array", "items": item}}, "required": ["tool_calls"]}


def _tool_instructions(tools: list[dict]) -> str:
    lines = ["\n\nYou can call these functions. Put each call in tool_calls as {name, arguments}; "
             "use an empty list if no call is needed."]
    for t in tools:
        fn = t["function"]
        lines.append(f"- {fn['name']}: {fn.get('description', '')}")
    return "\n".join(lines)


class ClaudeCliMem0LLM:
    """Duck-typed stand-in for a Mem0 LLM (mem0.llms.base.LLMBase).

    Mem0 calls ``generate_response(messages, response_format=..., tools=...)``:
    it expects a string for JSON calls and a dict with "tool_calls" when tools
    are given. Mem0 is synchronous, so each CLI call runs in a private event loop.
    """

    def __init__(self, cli: ClaudeCLI):
        self.cli = cli
        self.config = None

    def generate_response(self, messages, response_format=None, tools=None, tool_choice="auto", **kwargs):
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        rest = [m for m in messages if m["role"] != "system"]
        user = rest[0]["content"] if len(rest) == 1 else "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in rest)

        if tools:
            schema = _tool_call_schema(tools)
            out = asyncio.run(self.cli.complete(system + _tool_instructions(tools), user, schema, tag="mem0:tools"))
            calls = out.get("tool_calls", []) if isinstance(out, dict) else []
            return {"content": None, "tool_calls": [{"name": c["name"], "arguments": c.get("arguments", {})} for c in calls]}

        wants_json = bool(response_format) and response_format.get("type") in ("json_object", "json_schema")
        schema = _pick_schema(system, user) if wants_json else None
        out = asyncio.run(self.cli.complete(system, user, schema, tag="mem0"))
        return json.dumps(out) if not isinstance(out, str) else out
