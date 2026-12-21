"""Build the step-1 record (handwritten-ceo) from every method that has been run.

Writes results/handwritten-ceo/record.md:
  1. a list of the variants (baseline / edited, and what differs),
  2. a comparison table: one row per document, one column per variant, showing
     what happened to the fact the document is about,
  3. the full per-document detail of each variant.

Usage:
    .venv/Scripts/python scripts/summarize_handwritten.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from mabmf.methods import get_dataset, get_method  # noqa: E402

DATASET = get_dataset("handwritten-ceo")
RES = DATASET["results"]


def d(v: str | None) -> str:
    return v[:10] if v else "none"


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def norm(s: str | None) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def subject_of(label: dict) -> str:
    return norm(label["slot"].split("|")[0])


def mentions(text: str | None, subject: str) -> bool:
    return subject in norm(text)


def short(text: str, n: int = 70) -> str:
    text = text.replace("|", "/")
    return text if len(text) <= n else text[: n - 1] + "…"


# ------------------------------------------------------------------ graphiti
def mabmf_parts(r: dict) -> list[str]:
    m = r.get("mabmf") or {}
    parts = []
    for c in m.get("conflicts", []):
        verdict = "**accept new**" if c["decision"] == "accept_new" else "**keep old**"
        parts.append(f"conflict {c['old_value']} → {c['new_value']}: belief {c['belief']:.2f} ⇒ {verdict}")
    for c in m.get("recomputed", []):
        flip = " (flipped)" if c["decision"] != c["previous"] else ""
        parts.append(f"recomputed {c['old_value']} → {c['new_value']}: {c['belief']:.2f} ⇒ {c['decision']}{flip}")
    return parts


def graphiti_cell(r: dict) -> str:
    subj = subject_of(r["label"])
    parts = mabmf_parts(r)
    for e in r["created"]:
        if mentions(e["source"], subj) or mentions(e["target"], subj):
            closed = f" [closed {d(e['invalid_at'])}]" if e["invalid_at"] else ""
            parts.append(f"+ {e['source']} {e['relation']} {e['target']}{closed}")
    for c in r["changed"]:
        e = c["edge"]
        if "invalid_at" in c["changes"] or "expired_at" in c["changes"]:
            parts.append(f"**closed** {e['source']} {e['relation']} {e['target']} at {d(e['invalid_at'])}")
    return "<br>".join(short(p) for p in parts) or "no change"


def graphiti_detail(trace: list[dict]) -> list[str]:
    out = []
    for r in trace:
        lab = r["label"]
        truth = "true" if lab["true_at_publication"] else "FALSE"
        out.append(f"#### {r['episode']} · {r['published']} · {lab['case']} (claim {truth} when published)")
        out.append(f"> {r['text']}")
        out.append("")
        m = r.get("mabmf") or {}
        for o in m.get("observations", []):
            out.append(f"- MA-BMF observation: ({o['subject_name']}, {o['predicate']}) = {o['value_name']}: {o['kind']}")
        for c in m.get("conflicts", []):
            i = c["inputs"] if isinstance(c["inputs"], dict) else json.loads(c["inputs"])
            out.append(f"- **MA-BMF conflict** {c['old_value']} → {c['new_value']}: belief {c['belief']:.3f} "
                       f"(threshold {c['threshold']}) ⇒ {c['decision']}. Inputs: initial mutability "
                       f"{i['initial_mutability']:.2f}, refined {i['refined_mutability']:.2f}, past changes {i['past_changes']}, "
                       f"years since change {i['years_since_change']:.2f}, years since old value seen {i['years_since_old_seen']:.2f}")
        for c in m.get("recomputed", []):
            out.append(f"- **MA-BMF recomputed** {c['old_value']} → {c['new_value']}: belief {c['belief']:.3f} ⇒ "
                       f"{c['decision']} (was {c['previous']})")
        for n in m.get("notes", []):
            out.append(f"- MA-BMF note: {n['what']}")
        for e in r["created"]:
            inv = f", invalid {d(e['invalid_at'])}" if e["invalid_at"] else ""
            out.append(f"- new `{e['source']} -[{e['relation']}]-> {e['target']}` valid {d(e['valid_at'])}{inv}")
        for c in r["changed"]:
            e = c["edge"]
            parts = [f"{k} {d(a)} → {d(b)}" for k, (a, b) in c["changes"].items() if k in ("valid_at", "invalid_at")]
            out.append(f"- **changed** `{e['source']} -[{e['relation']}]-> {e['target']}`: " + ("; ".join(parts) or "expired"))
        for e in r["removed"]:
            out.append(f"- **removed** `{e['source']} -[{e['relation']}]-> {e['target']}`")
        if not (r["created"] or r["changed"] or r["removed"]):
            out.append("- no change")
        out.append("")
    return out


# ---------------------------------------------------------------------- mem0
def mem0_cell(r: dict) -> str:
    parts = []
    for e in r["events"] or []:
        ev = e.get("event", "?")
        txt = e.get("memory", "")
        if ev == "UPDATE" and e.get("previous_memory"):
            parts.append(f"**UPDATE** {short(e['previous_memory'], 35)} → {short(txt, 35)}")
        elif ev == "DELETE":
            parts.append(f"**DELETE** {short(txt, 60)}")
        else:
            parts.append(f"{ev} {short(txt, 60)}")
    g = r.get("graph") or {}
    for x in g.get("invalidated", []):
        parts.append(f"**graph invalid** {x['source']} {x['relationship']} {x['target']}")
    for x in g.get("removed", []):
        parts.append(f"**graph removed** {x['source']} {x['relationship']} {x['target']}")
    subj = subject_of(r["label"])
    for x in g.get("added", []):
        if mentions(x["source"], subj) or mentions(x["target"], subj):
            parts.append(f"graph + {x['source']} {x['relationship']} {x['target']}")
    return "<br>".join(parts) or "nothing stored"


def mem0_detail(trace: list[dict]) -> list[str]:
    out = []
    for r in trace:
        lab = r["label"]
        truth = "true" if lab["true_at_publication"] else "FALSE"
        out.append(f"#### {r['episode']} · {r['published']} · {lab['case']} (claim {truth} when published)")
        for e in r["events"] or []:
            prev = f" (was: {e['previous_memory']})" if e.get("previous_memory") else ""
            out.append(f"- {e.get('event')}: {e.get('memory')}{prev}")
        g = r.get("graph") or {}
        for x in g.get("added", []):
            out.append(f"- graph new: `{x['source']} -[{x['relationship']}]-> {x['target']}`")
        for x in g.get("invalidated", []):
            out.append(f"- **graph invalidated**: `{x['source']} -[{x['relationship']}]-> {x['target']}`")
        for x in g.get("removed", []):
            out.append(f"- **graph removed**: `{x['source']} -[{x['relationship']}]-> {x['target']}`")
        if not (r["events"] or g.get("added") or g.get("invalidated") or g.get("removed")):
            out.append("- nothing stored")
        out.append("")
    return out


def main() -> None:
    variants = {n: get_method(n, DATASET["name"]) for n in DATASET["methods"]}
    runs = []
    for name, v in variants.items():
        trace = load(RES / name / "trace.jsonl")
        if trace:
            runs.append((name, v, trace))

    lines = ["# Step 1 record: how the unmodified frameworks detect and settle conflicts", "",
             "Generated by `scripts/summarize_handwritten.py`. Methods and their differences are "
             "defined in `src/mabmf/methods.py`; each run folder has `run_info.json`.", "",
             "## Variants", "", "| Variant | Kind | Documents | Changes from the shipped framework |", "|---|---|---|---|"]
    for name, v, trace in runs:
        lines.append(f"| `{name}` | {v['kind']} | {len(trace)} | {'; '.join(v['changes']) or 'none'} |")

    lines += ["", "## Comparison by document", "",
              "Each cell shows what the variant did that concerns the document's fact. "
              "**Bold** marks an old fact being closed, updated, deleted or marked invalid.", ""]
    stream = json.loads(DATASET["stream"].read_text(encoding="utf-8"))["episodes"]
    header = "| Document | Case | Claim (true when published?) | " + " | ".join(f"`{n}`" for n, _, _ in runs) + " |"
    lines += [header, "|" + "---|" * (3 + len(runs))]
    by_run = [{r["episode"]: r for r in trace} for _, _, trace in runs]
    for ep in stream:
        cells = []
        for (name, v, _), idx in zip(runs, by_run):
            r = idx.get(ep["id"])
            if r is None:
                cells.append("not run")
            elif v["framework"] == "graphiti":
                cells.append(graphiti_cell(r))
            else:
                cells.append(mem0_cell(r))
        truth = "yes" if ep["true_at_publication"] else "**no**"
        lines.append(f"| {ep['id']} {ep['published']} | {ep['case']} | {ep['slot'].split('|')[0]}: {ep['claim']} ({truth}) | "
                     + " | ".join(cells) + " |")

    lines += ["", "## Detail per variant", ""]
    for name, v, trace in runs:
        lines += [f"### `{name}` ({v['kind']})", ""]
        lines += graphiti_detail(trace) if v["framework"] == "graphiti" else mem0_detail(trace)

    (RES / "record.md").write_text("\n".join(lines), encoding="utf-8")
    print("wrote", RES / "record.md", "with", len(runs), "variants")


if __name__ == "__main__":
    main()
