"""Datasets and methods: what can be run, on what, and how each method differs.

This file replaces the two variants.json files (step 1 and step 2). It is the
single place to look up a method's settings; NOTES.md explains why each exists.

Kinds of method:
* baseline: the framework as shipped; only model providers are swapped.
* edited:   a baseline plus one documented change (the framework's own options).
* mabmf:    our pipeline on top of a framework.
"deviations" lists anything that differs from how the framework is normally run.

A method's "edge_types" option is "dataset": it declares the relation types the
dataset uses (DATASETS[...]["declared_types"]), so one method works on every dataset.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

# --------------------------------------------------------------------- datasets
DATASETS: dict[str, dict] = {
    "handwritten-ceo": {
        "stream": "data/processed/handwritten-ceo/stream.json",
        "results": "results/handwritten-ceo",
        "declared_types": ["CEO_OF", "BORN_IN"],
        "source": "hand-written news-style sentence",
        "about": "20 hand-written dated documents about real CEOs, checked in Wikidata (step 1).",
    },
    "wikidata-v1/dev": {
        "stream": "data/processed/wikidata-v1/dev/stream.json",
        "timelines": "data/processed/wikidata-v1/dev/timelines.json",
        "results": "results/wikidata-v1/dev",
        "declared_types": ["CEO_OF", "BORN_IN", "HEAD_COACH_OF", "CHAIRPERSON_OF",
                           "HEAD_OF_GOVERNMENT_OF", "HEAD_OF_STATE_OF", "CAPITAL_OF"],
        "source": "news-style sentence",
        "about": "Superseded (changing facts oversampled, wrong values per period). Kept because reports cite it.",
    },
    "wikidata-synthetic-v2/dev": {
        "stream": "data/processed/wikidata-synthetic-v2/dev/stream.json",
        "timelines": "data/processed/wikidata-synthetic-v2/dev/timelines.json",
        "results": "results/wikidata-synthetic-v2/dev",
        "declared_types": ["CEO_OF", "BORN_IN", "HEAD_COACH_OF", "CHAIRPERSON_OF",
                           "HEAD_OF_GOVERNMENT_OF", "HEAD_OF_STATE_OF", "CAPITAL_OF"],
        "source": "news-style sentence",
        "about": "Current Wikidata stream, development split (settings are chosen here).",
    },
    "wikidata-synthetic-v2/test": {
        "stream": "data/processed/wikidata-synthetic-v2/test/stream.json",
        "timelines": "data/processed/wikidata-synthetic-v2/test/timelines.json",
        "results": "results/wikidata-synthetic-v2/test",
        "declared_types": ["CEO_OF", "BORN_IN", "HEAD_COACH_OF", "CHAIRPERSON_OF",
                           "HEAD_OF_GOVERNMENT_OF", "HEAD_OF_STATE_OF", "CAPITAL_OF"],
        "source": "news-style sentence",
        "about": "Current Wikidata stream, test split. Not run yet: only after settings are fixed on dev.",
    },
}

for _split, _about in (("dev", "HoH edited by us, development split."),
                       ("test", "HoH edited by us, test split. Not run yet.")):
    DATASETS[f"hoh-edited/{_split}"] = {
        "stream": f"data/processed/hoh-edited/{_split}/stream.json",
        "timelines": f"data/processed/hoh-edited/{_split}/timelines.json",
        "results": f"results/hoh-edited/{_split}",
        "declared_types": [],  # open-domain questions: no relation types to declare
        "source": "Wikipedia passage",
        "about": _about + " Wikipedia passages from HoH-QAs (monthly snapshots 2024-06 to 2024-12), plus confirmations "
                          "and outdated restatements added by us (each document's 'origin' says which); "
                          "each document carries its question. Built by scripts/build_hoh_stream.py.",
    }

# Edge cases: side investigation, everything for a case lives in edge-cases/<case>/ (see edge-cases/FINDINGS.md).
for _case, _about in {
    "A-late-older-news": "A late document reports an earlier period with an explicit date.",
    "B-late-unseen-name": "A late present-tense document names a value never seen before (outdated reprint).",
    "C-out-of-order": "The newer document is uploaded first, the older one second.",
    "D-unknown-dates": "Real dates unknown; both documents get the upload day as their date.",
    "E-ending-no-successor": "A document reports that the CEO left, naming no successor.",
}.items():
    DATASETS[f"edge-cases/{_case}"] = {
        "stream": f"edge-cases/{_case}/stream.json",
        "results": f"edge-cases/{_case}/results",
        "declared_types": ["CEO_OF"],
        "source": "news-style sentence",
        "about": _about,
        "methods": ["graphiti-0.32.1-default"],
    }

# ---------------------------------------------------------------------- methods
_PROVIDERS = "LLM is Claude via `claude -p`, embedder is local all-MiniLM-L6-v2, reranker disabled (not used during ingestion)."
_FACT_PROMPT = (
    "You are a Fact Organizer. Extract the factual statements in the input as short, standalone facts about "
    "people, organisations and places (for example roles, appointments, departures, places of birth). Keep every "
    "date the input gives, including its publication date. Do not add facts that the input does not state.\n\n"
    "Input: Hi.\nOutput: {\"facts\" : []}\n\n"
    "Input: Published on 2010-03-01. Jane Roe was appointed chief financial officer of Acme Corp.\n"
    "Output: {\"facts\" : [\"As of 2010-03-01, Jane Roe was appointed chief financial officer of Acme Corp\"]}\n\n"
    "Return the response in json with the key \"facts\" and a list of strings as its value. If there is nothing "
    "to extract, return an empty list.")

METHODS: dict[str, dict] = {
    # ---- Graphiti baselines
    "graphiti-0.32.1-default": {
        "framework": "graphiti", "version": "0.32.1", "kind": "baseline", "python_env": ".venv", "options": {},
        "changes": [], "deviations": [_PROVIDERS]},
    "graphiti-0.32.1-edgetypes": {
        "framework": "graphiti", "version": "0.32.1", "kind": "edited", "python_env": ".venv",
        "options": {"edge_types": "dataset"},
        "changes": ["Declares the dataset's relation types with Graphiti's own edge_types option (not strict); "
                    "definitions in src/mabmf/fact_types.py. Other relations are still extracted with free names."],
        "deviations": ["Same providers as graphiti-0.32.1-default."]},
    # ---- Mem0 baselines (all on handwritten-ceo; 1.0.11-graph also on wikidata-synthetic-v2)
    "mem0-2.2.1-default": {
        "framework": "mem0", "version": "2.2.1", "kind": "baseline", "python_env": ".venv",
        "options": {"graph": False}, "changes": [],
        "deviations": ["LLM is Claude via `claude -p`, held to the output format Mem0's prompt asks for; embedder is "
                       "local all-MiniLM-L6-v2 (Mem0 'huggingface' provider); vector store is local Qdrant.",
                       "Document date is written into the message text ('Published on YYYY-MM-DD.') because Mem0 "
                       "OSS 2.2.1 refuses add(timestamp=...)."]},
    "mem0-1.0.11-vector": {
        "framework": "mem0", "version": "1.0.11", "kind": "baseline", "python_env": ".venvs/mem0-1.0.11",
        "options": {"graph": False}, "changes": [],
        "deviations": ["Same providers and date handling as mem0-2.2.1-default.",
                       "Default fact-extraction prompt is for personal facts about the user; on news-style text it "
                       "is expected to extract little or nothing."]},
    "mem0-1.0.11-vector-factprompt": {
        "framework": "mem0", "version": "1.0.11", "kind": "edited", "python_env": ".venvs/mem0-1.0.11",
        "options": {"graph": False, "fact_extraction_prompt": _FACT_PROMPT},
        "changes": ["Replaces Mem0's personal-information fact-extraction prompt with a neutral fact prompt, using "
                    "Mem0's own custom_fact_extraction_prompt option. The add/update/delete step and its prompt are "
                    "unchanged."],
        "deviations": ["Same providers and date handling as mem0-2.2.1-default."]},
    "mem0-1.0.11-graph": {
        "framework": "mem0", "version": "1.0.11", "kind": "baseline", "python_env": ".venvs/mem0-1.0.11",
        "options": {"graph": True}, "changes": [],
        "deviations": ["Same as mem0-1.0.11-vector, plus Mem0's graph memory on the local Neo4j."]},
    "mem0-1.0.11-graph-factprompt": {
        "framework": "mem0", "version": "1.0.11", "kind": "edited", "python_env": ".venvs/mem0-1.0.11",
        "options": {"graph": True, "fact_extraction_prompt": _FACT_PROMPT},
        "changes": ["As mem0-1.0.11-vector-factprompt, plus Mem0's graph memory on the local Neo4j. Graph extraction "
                    "prompts are unchanged."],
        "deviations": ["Same providers and date handling as mem0-2.2.1-default. Graph tool calls are answered as JSON "
                       "in the shape Mem0's OpenAI provider returns."]},
}

# ---- MA-BMF (ours), always on top of graphiti-0.32.1-edgetypes
_MAIN = "mabmf-graphiti-E4-W1-t0.50"
_CONFIG_TEXT = {
    "E1": "Initial mutability only (LLM estimate, no history)",
    "E2": "Refined mutability only, no other belief inputs",
    "E4": "Full MABMF",
    "E5": "Full MABMF without the initial LLM estimate",
    "E6": "Full MABMF without the time inputs",
    "E6a": "Full MABMF without time since the last change",
    "E6b": "Full MABMF without time since the old value was last seen",
}


def _mabmf(config: str, threshold: float, counting: str = "belief_stated", start_count: float = 0.0,
           changes: list[str] | None = None, reuse: list[str] | None = None) -> dict:
    settings = {"config": config, "weights": "W1", "threshold": threshold, "counting": counting}
    if start_count:
        settings["start_count"] = start_count
    return {
        "framework": "graphiti", "version": "0.32.1", "kind": "mabmf", "python_env": ".venv",
        "options": {"edge_types": "dataset", "mabmf": settings,
                    "reuse_llm_cache_from": reuse or ["graphiti-0.32.1-edgetypes", _MAIN]},
        "changes": changes or [f"As {_MAIN}, but configuration {config} ({_CONFIG_TEXT[config]}) and threshold "
                               f"{threshold:g}."],
        "deviations": ["LLM replies recorded by earlier methods are reused for identical requests."],
    }


_COMMON = ["MA-BMF components 4-6 replace Graphiti's conflict rule for the declared facts; configuration E4 (full), "
           "weight set W1, threshold 0.5. Builds on graphiti-0.32.1-edgetypes.",
           "Initial mutability is estimated from the kind of fact only (no entity name), so all facts of one kind "
           "share one estimate."]
METHODS[_MAIN] = _mabmf(
    "E4", 0.5,
    changes=_COMMON + ["Past changes are counted as belief + stated: a change a document states (end date) counts 1, "
                       "a conflict counts with its current belief whatever the decision; each value's period is "
                       "counted once. For the fact being judged, conflicts away from its current value are left out."],
    reuse=["graphiti-0.32.1-edgetypes", "mabmf-graphiti-E4-W1-t0.50-entityprompt-accepted"])
METHODS[_MAIN]["deviations"] = ["Same providers as graphiti-0.32.1-default. LLM replies recorded by "
                                "graphiti-0.32.1-edgetypes are reused for identical requests, so differences come "
                                "from conflict settling, not LLM variance."]
METHODS[_MAIN + "-accepted"] = _mabmf(
    "E4", 0.5, counting="accepted",
    changes=_COMMON + ["Past changes are counted only when MA-BMF accepted them (first counting rule, kept for "
                       "comparison). Expected to feed back on itself: rejected changes are never counted."])
METHODS[_MAIN + "-start1"] = _mabmf(
    "E4", 0.5, counting="accepted", start_count=1.0,
    changes=_COMMON + ["Past changes counted only when accepted, but the count starts at 1 for every kind of fact "
                       "(smoothing). Comparison for the counting decision; expected side effect: unchanging facts "
                       "(birthplace) look changeable."])
for _cfg in _CONFIG_TEXT:
    for _t in (0.25, 0.5, 0.75):
        _name = f"mabmf-graphiti-{_cfg}-W1-t{_t:.2f}"
        METHODS.setdefault(_name, _mabmf(_cfg, _t))

# Which methods have been run on which dataset (evaluation reads these, in this order).
_STEP1_MABMF = [_MAIN, _MAIN + "-accepted", _MAIN + "-start1"] + [
    f"mabmf-graphiti-{c}-W1-t{t:.2f}" for c in _CONFIG_TEXT for t in (0.25, 0.5, 0.75)
    if f"mabmf-graphiti-{c}-W1-t{t:.2f}" != _MAIN]
DATASETS["handwritten-ceo"]["methods"] = [
    "graphiti-0.32.1-default", "graphiti-0.32.1-edgetypes", "mem0-2.2.1-default", "mem0-1.0.11-vector",
    "mem0-1.0.11-vector-factprompt", "mem0-1.0.11-graph", "mem0-1.0.11-graph-factprompt", *_STEP1_MABMF]
for _ds in ("wikidata-v1/dev", "wikidata-synthetic-v2/dev", "wikidata-synthetic-v2/test"):
    DATASETS[_ds]["methods"] = ["graphiti-0.32.1-default", "graphiti-0.32.1-edgetypes", _MAIN]
for _ds in ("wikidata-synthetic-v2/dev", "wikidata-synthetic-v2/test"):  # main-comparison Mem0 baseline (decided 2026-12-19)
    DATASETS[_ds]["methods"] += ["mem0-1.0.11-graph"]  # mem0-2.2.1-default dropped: never updates or deletes
for _ds in ("hoh-edited/dev", "hoh-edited/test"):  # main baselines only: edge types and MA-BMF need declared relation types
    DATASETS[_ds]["methods"] = ["graphiti-0.32.1-default", "mem0-1.0.11-graph"]


# ---------------------------------------------------------------------- helpers
def get_dataset(name: str) -> dict:
    if name not in DATASETS:
        raise SystemExit(f"unknown dataset {name!r}; known: {', '.join(DATASETS)}")
    d = dict(DATASETS[name], name=name)
    for k in ("stream", "timelines", "results"):
        if k in d:
            d[k] = REPO_ROOT / d[k]
    d["group"] = re.sub(r"[^A-Za-z0-9_-]", "-", name)  # Graphiti group id / Mem0 user id
    return d


def get_method(name: str, dataset: str | None = None) -> dict:
    """The method's entry, with 'edge_types': 'dataset' resolved for the given dataset."""
    if name not in METHODS:
        raise SystemExit(f"unknown method {name!r}; known: {', '.join(METHODS)}")
    m = {"name": name, **METHODS[name], "options": dict(METHODS[name]["options"])}
    if m["options"].get("edge_types") == "dataset":
        if dataset is None:
            raise SystemExit(f"{name} declares the dataset's relation types; give a dataset")
        m["options"]["edge_types"] = list(DATASETS[dataset]["declared_types"])
    return m
