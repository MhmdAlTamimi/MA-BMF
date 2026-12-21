"""Step 1 metric: current-value accuracy after each document.

After each document, every system is asked who currently holds the role the
document is about (e.g. "who is the CEO of Microsoft?"; for E16, Tesla and
SpaceX). The answer is the set of values the system presents as current:

* Graphiti (default, edgetypes): CEO edges between that person and company
  that are valid at the evaluation date (valid_at <= date < invalid_at).
* MA-BMF: the accepted value of the fact (component 8: retrieval returns
  accepted values only).
* Mem0 graph memory: relations between that person and company still marked
  valid (Mem0 has no event dates).
* Mem0 vector memory (1.0.11, 2.2.1): not scored. It has no notion of a
  current value; every stored memory is returned as it is.

A relation counts as "CEO" if its name contains CEO or CHIEF_EXECUTIVE and
does not mark the past or an event (FORMER, WAS_, REMOVED, NAMED, APPOINTED,
RESIGNED, REPLACED, SUCCEED). Place of birth: the name contains BORN.

Truth: the Wikidata timeline in stream.json, taken at the latest publication
date seen so far for that company (so a late or out-of-order document does not
move the clock back).

Score per (document, company): correct if the answer is exactly the true value.
Otherwise one of: missing (no value), outdated (includes a value that was true
earlier), wrong (includes a value that was never true), or several (the true
value plus others).

Second metric, history accuracy (systems with event dates only: Graphiti and
MA-BMF): the final record is asked who held the role on each checkpoint date,
where the checkpoints are, per company, the publication dates of its documents
(dates the stream gives no information about are not asked). Graphiti: edges valid on that date. MA-BMF: the
accepted value on that date, from its first value and its active changes.

Usage: python scripts/evaluate_handwritten.py
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mabmf.methods import get_dataset, get_method  # noqa: E402

DATASET = get_dataset("handwritten-ceo")
RESULTS = DATASET["results"]

# Wikidata timelines as recorded in stream.json (wikidata_basis), [start, end).
TRUTH = {
    "Microsoft": [("2000-01-01", "2014-02-04", "Steve Ballmer"), ("2014-02-04", None, "Satya Nadella")],
    "Google": [("2011-04-04", "2015-08-10", "Larry Page"), ("2015-08-10", None, "Sundar Pichai")],
    "OpenAI": [("2019-03-01", "2023-11-17", "Sam Altman"), ("2023-11-17", "2023-11-19", "Mira Murati"),
               ("2023-11-19", "2023-11-21", "Emmett Shear"), ("2023-11-22", None, "Sam Altman")],
    "Apple": [("1997-09-01", "2011-08-24", "Steve Jobs"), ("2011-08-24", "2026-09-01", "Tim Cook"),
              ("2026-09-01", None, "John Ternus")],
    "Tesla": [("2008-10-01", None, "Elon Musk")],
    "SpaceX": [("2002-01-01", None, "Elon Musk")],
    "Nadella birthplace": [("1967-08-19", None, "Hyderabad")],
}
SLOT_SUBJECTS = {
    "Microsoft|CEO": ["Microsoft"], "Google|CEO": ["Google"], "OpenAI|CEO": ["OpenAI"], "Apple|CEO": ["Apple"],
    "Elon Musk|CEO of": ["Tesla", "SpaceX"], "SpaceX|CEO": ["SpaceX"],
    "Satya Nadella|place of birth": ["Nadella birthplace"],
}
PEOPLE = {"ballmer": "Steve Ballmer", "nadella": "Satya Nadella", "pichai": "Sundar Pichai", "page": "Larry Page",
          "altman": "Sam Altman", "murati": "Mira Murati", "shear": "Emmett Shear", "cook": "Tim Cook",
          "ternus": "John Ternus", "jobs": "Steve Jobs", "musk": "Elon Musk"}
COMPANIES = {"microsoft": "Microsoft", "google": "Google", "openai": "OpenAI", "apple": "Apple",
             "tesla": "Tesla", "spacex": "SpaceX"}
PAST_OR_EVENT = ("FORMER", "WAS_", "REMOVED", "NAMED", "APPOINTED", "RESIGNED", "REPLACED", "SUCCEED")
GROUPS = {  # report groups by the document's labelled case
    "genuine change": ("genuine change", "change back"),
    "wrong or outdated claim": ("outdated restatement", "wrong value"),
}


def group_of(case: str) -> str:
    for g, keys in GROUPS.items():
        if case.startswith(keys):
            return g
    return "other (first value, confirmation, past period, no change)"


def d(s) -> date | None:
    return date.fromisoformat(str(s)[:10]) if s else None


def truth_at(subject: str, when: date) -> str | None:
    for start, end, value in TRUTH[subject]:
        if d(start) <= when and (end is None or when < d(end)):
            return value
    return None


def ever_true(subject: str) -> set[str]:
    return {v for _, _, v in TRUTH[subject]}


def person(name: str) -> str | None:
    toks = re.split(r"[\s_]+", name.lower())
    return next((PEOPLE[t] for t in toks if t in PEOPLE), None)


def company(name: str) -> str | None:
    n = name.lower().replace("_", " ")
    if n.replace(" ", "") in COMPANIES:
        return COMPANIES[n.replace(" ", "")]
    return next((COMPANIES[t] for t in n.split() if t in COMPANIES), None)


def is_ceo(rel: str) -> bool:
    r = rel.upper()
    return ("CEO" in r or "CHIEF_EXECUTIVE" in r) and not any(k in r for k in PAST_OR_EVENT)


def answer_from_edges(edges, subject: str, when: date, dated: bool) -> set[str]:
    """Values a graph presents as current for the subject. edges: dicts with source, relation, target,
    and valid_at/invalid_at (Graphiti) or valid (Mem0)."""
    out = set()
    for e in edges:
        rel, s, t = e["relation"], e["source"], e["target"]
        if subject == "Nadella birthplace":
            if "BORN" not in rel.upper() or person(s) != "Satya Nadella":
                continue
            # "India" is true at a coarser level, so it counts as the same answer.
            value = "Hyderabad" if any(k in t.lower() for k in ("hyderabad", "india")) else t
        else:
            if not is_ceo(rel):
                continue
            pair = {company(s), company(t)}
            if subject not in pair:
                continue
            value = person(t) if company(s) == subject else person(s)
            if value is None:
                continue
        if dated:
            va, ia = d(e.get("valid_at")), d(e.get("invalid_at"))
            if (va and va > when) or (ia and ia <= when):
                continue
        elif not e.get("valid", True):
            continue
        out.add(value)
    return out


def score(answer: set[str], subject: str, when: date) -> str:
    truth = truth_at(subject, when)
    if answer == {truth}:
        return "correct"
    if not answer:
        return "missing"
    if answer - ever_true(subject):
        return "wrong"
    if answer - {truth}:
        return "outdated"
    return "several"


# ------------------------------------------------------------------ readers
def graphiti_states(trace):
    state = {}
    for rec in trace:
        for e in rec.get("created", []):
            state[e["uuid"]] = e
        for c in rec.get("changed", []):
            e = c.get("after") or c.get("edge") or c
            state[e["uuid"]] = e
        for e in rec.get("removed", []):
            state.pop(e["uuid"], None)
        yield rec, list(state.values())


def mem0_graph_states(trace):
    state = {}
    key = lambda e: (e["source"], e["relationship"], e["target"])
    for rec in trace:
        g = rec.get("graph") or {}
        for e in g.get("added", []) + g.get("invalidated", []):
            state[key(e)] = e
        for e in g.get("removed", []):
            state.pop(key(e), None)
        edges = [{"source": e["source"], "relation": e["relationship"], "target": e["target"],
                  "valid": str(e.get("valid", True)).lower() != "false"} for e in state.values()]
        yield rec, edges


def mabmf_answer(rec, subject: str) -> set[str]:
    acc = (rec.get("mabmf") or {}).get("accepted")
    if acc is None:
        raise ValueError("trace has no accepted values; re-run the variant")
    pred = "BORN_IN" if subject == "Nadella birthplace" else "CEO_OF"
    out = set()
    for a in acc:
        if a["predicate"] != pred or not a["value_name"]:
            continue
        if pred == "BORN_IN":
            if person(a["subject_name"] or "") == "Satya Nadella":
                out.add("Hyderabad" if any(k in a["value_name"].lower() for k in ("hyderabad", "india"))
                        else a["value_name"])
        elif company(a["subject_name"] or "") == subject:
            out.add(person(a["value_name"]) or a["value_name"])
    return out


def evaluate_variant(name: str, variant: dict) -> list[dict] | None:
    path = RESULTS / name / "trace.jsonl"
    if not path.exists():
        return None
    trace = [json.loads(line) for line in path.open(encoding="utf-8")]
    fw, opts = variant["framework"], variant.get("options", {})
    if fw == "graphiti" and opts.get("mabmf"):
        states = ((rec, None) for rec in trace)
        mode = "mabmf"
    elif fw == "graphiti":
        states, mode = graphiti_states(trace), "graphiti"
    elif fw == "mem0" and opts.get("graph"):
        states, mode = mem0_graph_states(trace), "mem0-graph"
    else:
        return None
    now: dict[str, date] = {}
    rows = []
    for rec, edges in states:
        label = rec["label"]
        for subject in SLOT_SUBJECTS[label["slot"]]:
            pub = d(rec["published"])
            now[subject] = max(now.get(subject, pub), pub)
            when = now[subject]
            if mode == "mabmf":
                ans = mabmf_answer(rec, subject)
            else:
                ans = answer_from_edges(edges, subject, when, dated=(mode == "graphiti"))
            rows.append({"episode": rec["episode"], "subject": subject, "date": when.isoformat(),
                         "case": label["case"], "group": group_of(label["case"]), "truth": truth_at(subject, when),
                         "answer": sorted(ans), "score": score(ans, subject, when)})
    return rows


def checkpoints(stream) -> dict[str, list[date]]:
    docs = defaultdict(list)
    for ep in stream["episodes"]:
        for subject in SLOT_SUBJECTS[ep["slot"]]:
            docs[subject].append(d(ep["published"]))
    out = {}
    for subject, ds in docs.items():
        out[subject] = sorted(p for p in set(ds) if truth_at(subject, p) is not None)
    return out


def history_rows(name: str, variant: dict, points) -> list[dict] | None:
    import csv
    import sqlite3
    run = RESULTS / name
    opts = variant.get("options", {})
    if variant["framework"] != "graphiti" or not (run / "edges_final.csv").exists():
        return None
    if opts.get("mabmf"):
        db = sqlite3.connect(str(run / "mabmf.db"))
        db.row_factory = sqlite3.Row
        timeline = {}
        for f in db.execute("SELECT * FROM facts"):
            first = db.execute("SELECT value_name FROM observations WHERE fact_id=? AND kind='first value' "
                               "ORDER BY id LIMIT 1", (f["fact_id"],)).fetchone()
            ch = db.execute("SELECT time, to_value FROM changes WHERE fact_id=? AND active=1 ORDER BY time",
                            (f["fact_id"],)).fetchall()
            timeline[(f["subject_name"], f["predicate"])] = ([first["value_name"]] if first else [None],
                                                             [(d(c["time"]), c["to_value"]) for c in ch])

        def answer(subject, when):
            out = set()
            for (subj, pred), (first, changes) in timeline.items():
                if subject == "Nadella birthplace":
                    if pred != "BORN_IN" or person(subj or "") != "Satya Nadella":
                        continue
                elif pred != "CEO_OF" or company(subj or "") != subject:
                    continue
                value = first[0]
                for t, v in changes:
                    if t <= when:
                        value = v
                if value:
                    out.add(("Hyderabad" if any(k in value.lower() for k in ("hyderabad", "india")) else value)
                            if pred == "BORN_IN" else (person(value) or value))
            return out
    else:
        with (run / "edges_final.csv").open(encoding="utf-8") as fh:
            edges = [{**r, "relation": r["relation"]} for r in csv.DictReader(fh)]

        def answer(subject, when):
            return answer_from_edges(edges, subject, when, dated=True)
    rows = []
    for subject, pts in points.items():
        for p in pts:
            ans = answer(subject, p)
            rows.append({"subject": subject, "date": p.isoformat(), "truth": truth_at(subject, p),
                         "answer": sorted(ans), "score": score(ans, subject, p)})
    return rows


def main() -> None:
    variants = {n: get_method(n, DATASET["name"]) for n in DATASET["methods"]}
    results, skipped = {}, []
    for name, v in variants.items():
        try:
            rows = evaluate_variant(name, v)
        except ValueError as e:
            print(f"skipped {name}: {e}")
            continue
        if rows is None:
            skipped.append(name)
        else:
            results[name] = rows
    stream = json.loads(DATASET["stream"].read_text(encoding="utf-8"))
    points = checkpoints(stream)
    history = {}
    for name in results:
        h = history_rows(name, variants[name], points)
        if h is not None:
            history[name] = h
    (RESULTS / "metrics.json").write_text(json.dumps({"current_value": results, "history": history}, indent=1,
                                                     ensure_ascii=False), encoding="utf-8")

    groups = list(GROUPS) + ["other (first value, confirmation, past period, no change)"]
    lines = ["# Step 1: current-value accuracy", "",
             "Generated by `scripts/evaluate_handwritten.py`; the metric is defined in its docstring.",
             "After each document, the system is asked who currently holds the role the document is about; "
             "correct = exactly the true (Wikidata) value. One run per variant on 20 documents, so these are "
             "counts from a sanity check, not a statistical result.", "",
             "| Variant | Kind | Current value correct | " + " | ".join(groups)
             + " | Outdated | Wrong | Several | Missing | History correct |",
             "|---|---|---|" + "---|" * len(groups) + "---|---|---|---|---|"]
    for name, rows in results.items():
        c = Counter(r["score"] for r in rows)
        per = []
        for g in groups:
            gr = [r for r in rows if r["group"] == g]
            per.append(f"{sum(r['score'] == 'correct' for r in gr)}/{len(gr)}")
        lines.append(f"| `{name}` | {variants[name]['kind']} | **{c['correct']}/{len(rows)}** | " + " | ".join(per)
                     + f" | {c['outdated']} | {c['wrong']} | {c['several']} | {c['missing']} | "
                     + (f"{sum(r['score'] == 'correct' for r in history[name])}/{len(history[name])}"
                        if name in history else "n/a (no dates)") + " |")
    lines += ["", "Not scored (no notion of a current value): " + ", ".join(f"`{s}`" for s in skipped), ""]

    # per-document detail for the baselines and the main MA-BMF variant
    show = [n for n in results if not n.startswith("mabmf")] + [n for n in ("mabmf-graphiti-E4-W1-t0.50",) if n in results]
    lines += ["## Per document", "", "| Doc | Company | Case | Truth | " + " | ".join(f"`{n}`" for n in show) + " |",
              "|---|---|---|---|" + "---|" * len(show)]
    ref = results[show[0]]
    for i, r in enumerate(ref):
        cells = []
        for n in show:
            x = results[n][i]
            cells.append("✓" if x["score"] == "correct" else f"{x['score']}: {', '.join(x['answer']) or '-'}")
        lines.append(f"| {r['episode']} | {r['subject']} | {r['case']} | {r['truth']} | " + " | ".join(cells) + " |")
    hshow = [n for n in show if n in history]
    lines += ["", "## History: errors in the final record", "",
              "| Variant | Date | Company | Truth | Answer |", "|---|---|---|---|---|"]
    for n in hshow:
        for r in history[n]:
            if r["score"] != "correct":
                lines.append(f"| `{n}` | {r['date']} | {r['subject']} | {r['truth']} | "
                             f"{r['score']}: {', '.join(r['answer']) or '-'} |")
    (RESULTS / "metrics.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {RESULTS / 'metrics.md'} ({len(results)} variants scored, {len(skipped)} not scored)")


if __name__ == "__main__":
    main()
