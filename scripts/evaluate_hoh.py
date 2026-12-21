"""Evaluate the runs on a hoh-edited stream (HoH plus documents added by us): conflict metrics and question answering.

HoH facts are free text, so "what does the system hold now?" is asked as a question,
as in the HoH paper (Ouyang et al., ACL 2025, generative QA with dates): after every
document the runner searched the system's memory with that document's question (its
own search, default settings; trace field "retrieved"), and once more for every
question at the end (final_retrieval.jsonl). Here:

1. Answer. Claude answers the question from the retrieved memory only, told the
   current date (the document's date; 2024-12-01 at the end) and, for Graphiti, each
   fact's valid dates. "unknown" if the memory does not answer it.
2. Judge. Claude maps the answer to one of the question's versions (shown in a
   seeded random order), or "several", "none" (no answer) or "other". An answer equal
   to exactly one version, or "unknown", is mapped without a call.
Both steps use effort low and are cached in <run>/qa_cache.jsonl.

Metrics (same definitions as wikidata, NOTES.md §4):
* Clash documents: genuine change, outdated restatement (HoH has no wrong values).
* Conflict detection P/R/F1. Detected = the document made the system end or remove a
  fact created by an earlier document of the same question:
  - Graphiti: in Claude's recorded reply about a fact the document created, a
    contradicted fact is one an earlier document of the same question created.
  - Mem0 graph: a relation added by an earlier document of the same question was
    invalidated or removed; or such a memory was deleted or updated.
  Also counted: contradictions against facts of *other* questions (false clashes).
* Change acceptance P/R/F1 on clash documents, genuine change positive. Accepted =
  the answer right after the document is the document's version, and the answer after
  the question's previous document was not.
* Current value correct per document: the answer after the document is the version
  true at that date.
* Final answer per question at the end, and HoH's score: perfect (current version),
  missing (no answer), harmful (anything else); score = perfect% - harmful%.

Usage:
    .venv/Scripts/python scripts/evaluate_hoh.py hoh-edited/dev
"""

from __future__ import annotations

import asyncio
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE))

from mabmf.common import load_settings  # noqa: E402
from mabmf.frameworks.llm import ClaudeCLI  # noqa: E402
from mabmf.methods import get_dataset, get_method  # noqa: E402
from evaluate_wikidata import flagged_by_graphiti, norm, prf  # noqa: E402

load_settings()

CLASH = ("genuine change", "outdated restatement")
END_DATE = "2024-12-01"
LETTERS = "ABCDEFGH"

ANSWER_SYSTEM = (
    "You answer a question using only the memory given below. The memory was built from documents "
    "published at different times, so it may hold both old and new information. Give the answer that is "
    "true on the current date, in a few words. If the memory does not answer the question, reply exactly: unknown")
JUDGE_SYSTEM = "You compare a system's answer to a question with a list of reference answers."
JUDGE_SCHEMA = {"type": "object", "properties": {"verdict": {"type": "string"}}, "required": ["verdict"]}


def memory_text(kind: str, retrieved) -> str:
    lines = []
    if kind == "graphiti":
        entities = []
        if isinstance(retrieved, dict):  # side check: facts plus entity summaries
            retrieved, entities = retrieved["edges"], retrieved["entities"]
        for e in retrieved:
            start = (e["valid_at"] or "unknown")[:10]
            end = (e["invalid_at"] or "present")[:10]
            lines.append(f"- {e['fact']} (valid from {start} to {end})")
        for n in entities:
            lines.append(f"- Entity {n['name']}: {n['summary']}")
    else:
        for m in retrieved.get("memories") or []:
            lines.append(f"- {m['memory']}")
        for r in retrieved.get("relations") or []:
            lines.append(f"- {r.get('source')} -- {r.get('relationship')} -- {r.get('destination')}")
    return "\n".join(lines) or "(empty)"


async def answer(cli: ClaudeCLI, kind: str, question: str, when: str, retrieved) -> str:
    user = f"Current date: {when}\n\nMemory:\n{memory_text(kind, retrieved)}\n\nQuestion: {question}\nAnswer:"
    out = await cli.complete(ANSWER_SYSTEM, user, tag="hoh:answer")
    return str(out).strip()


async def judge(cli: ClaudeCLI, slot: str, question: str, versions: list[dict], ans: str) -> str:
    """Returns a version index as text ('0', '1', ...) or 'several' / 'none' / 'other'."""
    a = " ".join(norm(ans))
    if a in ("unknown", ""):
        return "none"
    hits = [i for i, v in enumerate(versions) if " ".join(norm(v["answer"])) == a]
    if len({" ".join(norm(versions[i]["answer"])) for i in hits}) == 1:
        return str(hits[-1])
    order = list(range(len(versions)))
    random.Random(slot).shuffle(order)
    refs = "\n".join(f"{LETTERS[k]}: {versions[i]['answer']}" for k, i in enumerate(order))
    user = (f"Question: {question}\n\nReference answers:\n{refs}\n\nSystem answer: {ans}\n\n"
            "Which reference answer does the system answer give? Reply with its letter. Reply 'several' if it "
            "gives two or more of them as the answer, 'none' if it gives no answer or says it does not know, "
            "and 'other' if its answer matches none of them.")
    out = await cli.complete(JUDGE_SYSTEM, user, schema=JUDGE_SCHEMA, tag="hoh:judge")
    v = str((out or {}).get("verdict", "")).strip().strip(".").lower()
    if len(v) == 1 and v.upper() in LETTERS[:len(order)]:
        return str(order[LETTERS.index(v.upper())])
    return v if v in ("several", "none", "other") else "other"


def version_of(ep: dict, versions: list[dict]) -> int:
    """Index of the version a document states."""
    if ep["case"] == "confirmation":
        return len(versions) - 1
    if ep["case"] == "outdated restatement":
        return max(i for i, v in enumerate(versions) if v["answer"] == ep["claim"] and v["date"] < ep["published"])
    return next(i for i, v in enumerate(versions) if v["answer"] == ep["claim"] and v["date"] == ep["published"])


def true_version(versions: list[dict], when: str) -> int:
    return max(i for i, v in enumerate(versions) if v["date"] <= when)


def detections(kind: str, run: Path, trace: list[dict], slot_of: dict[str, str]) -> dict[str, tuple[bool, bool]]:
    """episode -> (detected against an earlier fact of the same question, flagged a fact of another question)."""
    out = {}
    if kind == "graphiti":
        flags = flagged_by_graphiti(run)
        made_by: dict[str, set[str]] = defaultdict(set)  # normalized fact sentence -> questions whose documents made it
        seen: set[str] = set()
        for rec in trace:
            slot = slot_of[rec["episode"]]
            sentences = {" ".join(norm(e["fact"])) for e in rec.get("created", [])}
            replies = [rep for s in sentences - seen for rep in flags.get(s, [])]
            hit = {q for rep in replies for f in rep for q in made_by.get(" ".join(norm(f)), set())}
            out[rec["episode"]] = (slot in hit, bool(hit - {slot}))
            seen |= sentences
            for s in sentences:
                made_by[s].add(slot)
    else:
        rel_slot, mem_slot = {}, {}
        for rec in trace:
            slot = slot_of[rec["episode"]]
            g = rec.get("graph") or {}
            gone = [rel_slot.get(x["id"]) for x in g.get("invalidated", []) + g.get("removed", [])]
            for e in rec.get("events", []):
                if e.get("event") in ("DELETE", "UPDATE"):
                    gone.append(mem_slot.get(e.get("id")))
            gone = {s for s in gone if s}
            out[rec["episode"]] = (slot in gone, bool(gone - {slot}))
            for x in g.get("added", []):
                rel_slot.setdefault(x["id"], slot)
            for m in rec.get("added", []):
                mem_slot.setdefault(m["id"], slot)
    return out


async def evaluate_run(name: str, run: Path, kind: str, episodes: list[dict], timelines: dict) -> dict:
    trace = [json.loads(l) for l in (run / "trace.jsonl").open(encoding="utf-8") if l.strip()]
    final = [json.loads(l) for l in (run / "final_retrieval.jsonl").open(encoding="utf-8") if l.strip()]
    by_id = {e["id"]: e for e in episodes}
    slot_of = {e["id"]: e["slot"] for e in episodes}
    if len(trace) != len(episodes):
        print(f"  {name}: trace has {len(trace)} of {len(episodes)} documents (incomplete run)")
    cli = ClaudeCLI.from_env(cache_path=run / "qa_cache.jsonl")

    async def probe(slot, when, retrieved):
        t = timelines[slot]
        ans = await answer(cli, kind, t["question"], when, retrieved)
        return ans, await judge(cli, slot, t["question"], t["versions"], ans)

    doc_res = await asyncio.gather(*(probe(slot_of[r["episode"]], r["published"], r["retrieved"]) for r in trace))
    q_slot = {t["question"]: s for s, t in timelines.items()}
    fin_res = await asyncio.gather(*(probe(q_slot[f["question"]], END_DATE, f["retrieved"]) for f in final))
    det = detections(kind, run, trace, slot_of)

    rows, prev = [], {}
    for rec, (ans, verdict) in zip(trace, doc_res):
        ep = by_id[rec["episode"]]
        vs = timelines[ep["slot"]]["versions"]
        claim, truth = str(version_of(ep, vs)), str(true_version(vs, ep["published"]))
        before = prev.get(ep["slot"])
        prev[ep["slot"]] = verdict
        rows.append({"episode": ep["id"], "slot": ep["slot"], "case": ep["case"], "clash": ep["case"] in CLASH,
                     "genuine": ep["case"] == "genuine change", "detected": det[ep["id"]][0],
                     "flagged_other_question": det[ep["id"]][1], "answer": ans, "verdict": verdict,
                     "before": before, "claim_version": claim, "true_version": truth,
                     "accepted": same(verdict, claim, vs) and not same(before, claim, vs),
                     "outcome": category(verdict, truth, vs)})
    finals = []
    for f, (ans, verdict) in zip(final, fin_res):
        slot = q_slot[f["question"]]
        truth = str(len(timelines[slot]["versions"]) - 1)
        finals.append({"slot": slot, "answer": ans, "verdict": verdict,
                       "outcome": category(verdict, truth, timelines[slot]["versions"])})
    clash = [r for r in rows if r["clash"]]
    fc = Counter(f["outcome"] for f in finals)
    n = len(finals)
    perfect, missing = fc["correct"], fc["missing"]
    harmful = n - perfect - missing
    print(f"  {name}: {cli.stats()}")
    return {
        "documents": len(rows),
        "detection": prf([(r["detected"], r["clash"]) for r in rows]),
        "detected_by_case": by_case(rows, "detected"),
        "flagged_other_question_by_case": by_case(rows, "flagged_other_question"),
        "acceptance": prf([(r["accepted"], r["genuine"]) for r in clash]),
        "accepted_by_case": by_case(clash, "accepted"),
        "per_document": dict(Counter(r["outcome"] for r in rows)),
        "final": dict(fc), "final_n": n,
        "hoh_score": {"perfect": perfect / n, "missing": missing / n, "harmful": harmful / n,
                      "score": (perfect - harmful) / n} if n else None,
        "rows": rows, "finals": finals,
    }


async def final_only(run: Path, timelines: dict) -> dict:
    """Side check on Graphiti: final answers with entity summaries (scripts/ask_graphiti_summaries.py)."""
    cli = ClaudeCLI.from_env(cache_path=run / "qa_cache.jsonl")
    final = [json.loads(l) for l in (run / "final_retrieval_summaries.jsonl").open(encoding="utf-8") if l.strip()]
    q_slot = {t["question"]: s for s, t in timelines.items()}
    finals = []
    for f in final:
        slot = q_slot[f["question"]]
        t = timelines[slot]
        ans = await answer(cli, "graphiti", t["question"], END_DATE, {"edges": f["retrieved"], "entities": f["entities"]})
        verdict = await judge(cli, slot, t["question"], t["versions"], ans)
        finals.append({"slot": slot, "answer": ans, "verdict": verdict,
                       "outcome": category(verdict, str(len(t["versions"]) - 1), t["versions"])})
    fc = Counter(f["outcome"] for f in finals)
    n = len(finals)
    harmful = n - fc["correct"] - fc["missing"]
    print(f"  summaries side check: {cli.stats()}")
    return {"final": dict(fc), "final_n": n, "finals": finals,
            "hoh_score": {"perfect": fc["correct"] / n, "missing": fc["missing"] / n, "harmful": harmful / n,
                          "score": (fc["correct"] - harmful) / n}}


def category(verdict: str, truth: str, versions: list[dict]) -> str:
    # a value can come back (A, B, A): the same answer text as the true version counts as correct
    if same(verdict, truth, versions):
        return "correct"
    if verdict.isdigit():
        return "outdated" if int(verdict) < int(truth) else "not yet true"
    return {"none": "missing"}.get(verdict, verdict)  # several / other


def same(verdict: str | None, version: str, versions: list[dict]) -> bool:
    return bool(verdict) and verdict.isdigit() and norm(versions[int(verdict)]["answer"]) == norm(versions[int(version)]["answer"])


def by_case(rows, key) -> dict:
    return {k: [sum(r[key] for r in rows if r["case"] == k), sum(r["case"] == k for r in rows)]
            for k in ("first value", "confirmation", "genuine change", "outdated restatement")
            if any(r["case"] == k for r in rows)}


def fmt(x) -> str:
    return "-" if x is None else f"{x:.3f}"


def frac(p) -> str:
    return f"{p[0]}/{p[1]}"


async def main(name: str) -> None:
    ds = get_dataset(name)
    episodes = json.loads(ds["stream"].read_text(encoding="utf-8"))["episodes"]
    timelines = json.loads(ds["timelines"].read_text(encoding="utf-8"))
    results = {}
    for method in ds["methods"]:
        run = ds["results"] / method
        done = (run / "trace.jsonl").exists() and sum(1 for _ in (run / "trace.jsonl").open(encoding="utf-8")) \
            == len(episodes) and (run / "final_retrieval.jsonl").exists()
        if not done:
            print(f"  {method}: no finished run, skipped")
            continue
        kind = "graphiti" if get_method(method, name)["framework"] == "graphiti" else "mem0"
        results[method] = await evaluate_run(method, run, kind, episodes, timelines)
        if (run / "final_retrieval_summaries.jsonl").exists():
            results[method]["with_entity_summaries"] = await final_only(run, timelines)

    cases = Counter(e["case"] for e in episodes)
    origin = Counter(e["origin"] for e in episodes)
    out = [f"# Metrics: {name}", "",
           "**This is not the original HoH benchmark, and these are not HoH benchmark results.** "
           f"{origin['HoH']} of the {len(episodes)} documents are HoH passages at HoH's dates; "
           f"{origin['added by us']} were added by us (copies of HoH passages at later dates). We also put the "
           "article title in front of every passage and question.", "",
           "| Kind of document | Count | Origin |", "|---|---|---|",
           *(f"| {k} | {v} | {next(e['origin'] for e in episodes if e['case'] == k)} |" for k, v in cases.items()),
           "", "Measures that use added documents: detection (all three numbers), acceptance precision and F1, outdated "
           "accepted. Only on HoH documents: changes accepted (= acceptance recall). The answers were still given with "
           "the added documents in memory.", "",
           f"Generated by `scripts/evaluate_hoh.py {name}`; definitions in its docstring and NOTES.md §4.", "",
           f"Stream: {len(episodes)} documents, {len(timelines)} questions; " +
           ", ".join(f"{k} {v}" for k, v in cases.items()) + ".", "",
           "## Conflict metrics", "",
           "| Method | Detection P / R / F1 | Acceptance P / R / F1 | Changes accepted (HoH) | Outdated accepted (added) | "
           "Final answer correct | HoH-style score (perfect / missing / harmful) |",
           "|---|---|---|---|---|---|---|"]
    for m, r in results.items():
        dt, ac, h = r["detection"], r["acceptance"], r["hoh_score"]
        out.append(f"| {m} | {fmt(dt['precision'])} / {fmt(dt['recall'])} / {fmt(dt['f1'])} | "
                   f"{fmt(ac['precision'])} / {fmt(ac['recall'])} / {fmt(ac['f1'])} | "
                   f"{frac(r['accepted_by_case'].get('genuine change', [0, 0]))} | "
                   f"{frac(r['accepted_by_case'].get('outdated restatement', [0, 0]))} | "
                   f"{r['final'].get('correct', 0)}/{r['final_n']} | "
                   f"{fmt(h['score'])} ({h['perfect']:.2f} / {h['missing']:.2f} / {h['harmful']:.2f}) |")
    out += ["", "## Detected by case (same question / another question's fact)", ""]
    for m, r in results.items():
        out.append(f"- {m}: " + "; ".join(
            f"{k} {frac(v)} / {frac(r['flagged_other_question_by_case'][k])}" for k, v in r["detected_by_case"].items()))
    out += ["", "## Answer after each document", "",
            "| Method | " + " | ".join(("correct", "outdated", "several", "missing", "other", "not yet true")) + " |",
            "|---|---|---|---|---|---|---|"]
    for m, r in results.items():
        out.append(f"| {m} | " + " | ".join(str(r["per_document"].get(k, 0)) for k in
                                           ("correct", "outdated", "several", "missing", "other", "not yet true")) + " |")
    out += ["", "## Final answer per question", "",
            "| Method | " + " | ".join(("correct", "outdated", "several", "missing", "other")) + " |",
            "|---|---|---|---|---|---|"]
    for m, r in results.items():
        out.append(f"| {m} | " + " | ".join(str(r["final"].get(k, 0)) for k in
                                           ("correct", "outdated", "several", "missing", "other")) + " |")
        if "with_entity_summaries" in r:
            x = r["with_entity_summaries"]
            out.append(f"| {m}, side check: facts + entity summaries (HoH-style score {fmt(x['hoh_score']['score'])}) | " +
                       " | ".join(str(x["final"].get(k, 0)) for k in
                                  ("correct", "outdated", "several", "missing", "other")) + " |")
    (ds["results"] / "metrics.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    (ds["results"] / "metrics.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "hoh-edited/dev"))
