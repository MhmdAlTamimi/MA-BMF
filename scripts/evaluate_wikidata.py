"""Step 2 metrics on the Wikidata streams (v6 §5.4).

Usage: python scripts/evaluate_wikidata.py wikidata-synthetic-v2/dev

Reads every run of the dataset's methods (src/mabmf/methods.py) in
results/<dataset>/<method>/ and writes results/<dataset>/metrics.md and metrics.json.

Truth comes from data/processed/<dataset>/timelines.json (Wikidata periods, [start, end)).
System output names (Graphiti entity names) are matched to Wikidata labels after
lower-casing and removing accents and punctuation; a name also matches when all
its words occur in the label or the other way round ("Kuchma" ~ "Leonid Kuchma").

0. Conflict metrics (added 2026-12-19, NOTES.md §4): detection and change acceptance
   (precision, recall, F1) on documents labelled as clashes, and final value per fact.
   Definitions in `conflict_metrics`.

1. Current-value accuracy (all variants). After each document, the system is asked
   for the current value of the fact the document is about, at the latest
   publication date seen so far for that fact.
   * Graphiti: edges of that relation touching the subject, valid at that date
     (valid_at <= date < invalid_at). A relation name counts for a fact when it
     contains the keywords in RELATION_WORDS and none of PAST_OR_EVENT.
   * MA-BMF: the accepted value (component 8 returns accepted values only).
   Score: correct (exactly the true value), missing, several (more than one
   value given as current), wrong (one value, never true for this fact),
   outdated (one value, true earlier). Outdated-answer rate = outdated / all.

2. Conflict decisions (all variants). A document "challenges" the system when,
   just before it, the system's current answer for that fact is a single value
   that differs from the document's claim. The system "accepts" when its answer
   right after the document is exactly the claimed value. The claim should be
   accepted iff it is true at publication (label in the stream). Precision,
   recall and F1 of accepting, plus accuracy.

3. Belief quality (MA-BMF only). Every conflict MA-BMF judged, with the belief it
   had when first judged. Label: the new value is the true value at the conflict
   time. Brier score, expected calibration error (10 equal-width bins), and
   P/R/F1 of "belief >= t" for t in 0.25, 0.5, 0.75 (applied to the beliefs of
   this run; a run with another threshold may judge later conflicts differently,
   because earlier decisions change what is compared).

4. History accuracy (Graphiti and MA-BMF). The final record is asked for the value
   on each checkpoint date (per fact, the publication dates of its documents).

5. Latency: mean seconds per document (ingestion, including LLM calls).
"""

from __future__ import annotations

import csv
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mabmf.methods import REPO_ROOT, get_dataset, get_method  # noqa: E402

PREDICATE = {"P169": "CEO_OF", "P19": "BORN_IN", "P286": "HEAD_COACH_OF", "P488": "CHAIRPERSON_OF",
             "P6": "HEAD_OF_GOVERNMENT_OF", "P35": "HEAD_OF_STATE_OF", "P36": "CAPITAL_OF"}
# a free relation name counts for a fact if it contains one of these
RELATION_WORDS = {
    "P169": ("CEO", "CHIEF_EXECUTIVE"),
    "P19": ("BORN",),
    "P286": ("COACH",),
    "P488": ("CHAIR",),
    "P6": ("HEAD_OF_GOVERNMENT", "PRIME_MINISTER", "PREMIER"),
    "P35": ("HEAD_OF_STATE", "PRESIDENT", "MONARCH", "KING", "QUEEN", "EMIR", "SULTAN"),
    "P36": ("CAPITAL",),
}
PAST_OR_EVENT = ("FORMER", "WAS_", "REMOVED", "NAMED", "APPOINTED", "RESIGNED", "REPLACED", "SUCCEED", "PREVIOUS")
THRESHOLDS = (0.25, 0.5, 0.75)


def d(s) -> date | None:
    return date.fromisoformat(str(s)[:10]) if s else None


def norm(s: str | None) -> tuple[str, ...]:
    if not s:
        return ()
    s = unicodedata.normalize("NFKD", s.replace("_", " "))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return tuple(re.findall(r"[a-z0-9]+", s))


def level(a: str | None, b: str | None) -> int:
    """2 = same name, 1 = all words of one occur in the other, 0 = no match."""
    x, y = norm(a), norm(b)
    if not x or not y:
        return 0
    if x == y:
        return 2
    sx, sy = set(x), set(y)
    return 1 if sx <= sy or sy <= sx else 0


def same(a: str | None, b: str | None) -> bool:
    return level(a, b) > 0


def relation_matches(rel: str, prop: str) -> bool:
    r = (rel or "").upper()
    if r == PREDICATE[prop]:
        return True
    return any(k in r for k in RELATION_WORDS[prop]) and not any(k in r for k in PAST_OR_EVENT)


class Truth:
    def __init__(self, timelines: dict):
        self.tl = timelines

    def at(self, slot: str, when: date) -> str | None:
        t = self.tl[slot]
        if t["relation"] == "P19":
            return t["periods"][0]["value_label"]
        for p in t["periods"]:
            if d(p["start"]) <= when and (p["end"] is None or when < d(p["end"])):
                return p["value_label"]
        return None

    def labels(self, slot: str) -> list[str]:
        return [p["value_label"] for p in self.tl[slot]["periods"]]

    def canon(self, slot: str, name: str) -> str:
        """Map a system name to the Wikidata label of a value of this fact, if it matches one."""
        for lab in self.labels(slot):
            if same(name, lab):
                return lab
        return " ".join(norm(name))  # a value never true for this fact: compare normalized ("kolonia" = "Kolonia")

    def score(self, slot: str, answer: set[str], when: date) -> str:
        truth = self.at(slot, when)
        if answer == {truth}:
            return "correct"
        if not answer:
            return "missing"
        if len(answer) > 1:  # more than one current value (fixed 2026-12-14: was unreachable before)
            return "several"
        if answer - set(self.labels(slot)):
            return "wrong"
        return "outdated"


# ------------------------------------------------------------------ answers
def graphiti_answer(edges, slot: str, truth: Truth, when: date) -> set[str]:
    t = truth.tl[slot]
    prop, subject = t["relation"], t["subject_label"]
    out = set()
    for e in edges:
        if not relation_matches(e["relation"], prop):
            continue
        # the endpoint that matches the subject better is the subject ("Sweden" is the
        # subject in "Carl XVI Gustaf of Sweden -> Sweden")
        ls, lt = level(e["source"], subject), level(e["target"], subject)
        if lt > ls:
            value = e["source"]
        elif ls > lt:
            value = e["target"]
        else:
            continue
        va, ia = d(e.get("valid_at")), d(e.get("invalid_at"))
        if (va and va > when) or (ia and ia <= when):
            continue
        out.add(truth.canon(slot, value))
    return out


def mabmf_answer(rec, slot: str, truth: Truth) -> set[str]:
    t = truth.tl[slot]
    pred = PREDICATE[t["relation"]]
    acc = (rec.get("mabmf") or {}).get("accepted")
    if acc is None:
        raise ValueError("trace has no accepted values")
    rows = [a for a in acc if a["predicate"] == pred and a["value_name"]]
    best = max((level(a["subject_name"], t["subject_label"]) for a in rows), default=0)
    return {truth.canon(slot, a["value_name"]) for a in rows
            if best and level(a["subject_name"], t["subject_label"]) == best}


def graphiti_states(trace):
    state = {}
    for rec in trace:
        for e in rec.get("created", []):
            state[e["uuid"]] = e
        for c in rec.get("changed", []):
            e = c.get("edge") or c
            state[e["uuid"]] = e
        for e in rec.get("removed", []):
            state.pop(e["uuid"], None)
        yield rec, list(state.values())


def mem0_graph_states(trace):
    """Mem0 graph memory after each document: relations still marked valid (Mem0 stores no event dates)."""
    state = {}
    key = lambda e: (e["source"], e["relationship"], e["target"])  # noqa: E731
    for rec in trace:
        g = rec.get("graph") or {}
        for e in g.get("added", []) + g.get("invalidated", []):
            state[key(e)] = e
        for e in g.get("removed", []):
            state.pop(key(e), None)
        yield rec, [{"source": e["source"], "relation": e["relationship"], "target": e["target"]}
                    for e in state.values() if str(e.get("valid", True)).lower() != "false"]


# ------------------------------------------------------------------ metrics
def prf(pairs) -> dict:
    """pairs: (predicted accept, should accept)."""
    tp = sum(p and y for p, y in pairs)
    fp = sum(p and not y for p, y in pairs)
    fn = sum((not p) and y for p, y in pairs)
    tn = sum((not p) and not y for p, y in pairs)
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    f1 = 2 * prec * rec / (prec + rec) if prec and rec else (0.0 if prec is not None and rec is not None else None)
    return {"n": len(pairs), "tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": prec, "recall": rec, "f1": f1,
            "accuracy": (tp + tn) / len(pairs) if pairs else None}


def brier(ps, ys) -> float | None:
    return sum((p - y) ** 2 for p, y in zip(ps, ys)) / len(ps) if ps else None


def ece(ps, ys, bins: int = 10) -> float | None:
    if not ps:
        return None
    total = 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        idx = [i for i, p in enumerate(ps) if lo <= p < hi or (b == bins - 1 and p == 1.0)]
        if idx:
            total += len(idx) / len(ps) * abs(sum(ps[i] for i in idx) / len(idx) - sum(ys[i] for i in idx) / len(idx))
    return total


CLASH_CASES = ("genuine change", "wrong value", "outdated restatement")


def flagged_by_graphiti(run: Path) -> dict[str, list[list[str]]]:
    """NEW FACT (normalized) -> for each recorded Claude reply about it, the candidate facts marked contradicted."""
    out: dict[str, list[list[str]]] = defaultdict(list)
    path = run / "llm_cache.jsonl"
    if not path.exists():
        return out
    for line in path.open(encoding="utf-8"):
        r = json.loads(line)
        if r.get("tag") != "graphiti:EdgeDuplicate":
            continue
        u = r["user"]

        def block(tag):
            i, j = u.find(f"<{tag}>"), u.find(f"</{tag}>")
            return u[i + len(tag) + 2:j].strip() if i >= 0 and j > i else ""
        facts = re.findall(r"'fact': (?:'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\")",
                           block("EXISTING FACTS") + "\n" + block("FACT INVALIDATION CANDIDATES"))
        facts = [a or b for a, b in facts]
        idx = (r.get("output") or {}).get("contradicted_facts") or []
        out[" ".join(norm(block("NEW FACT")))].append([facts[i] for i in idx if 0 <= i < len(facts)])
    return out


def conflict_metrics(run: Path, trace, labels, current, truth: Truth, kind: str) -> dict:
    """Conflict metrics on clash documents (NOTES.md §4, Evaluation metrics).

    Clash: the document is labelled genuine change, wrong value or outdated restatement
    (its value differs from the fact's true value as last established in the stream).
    Detected:
    * Graphiti - Claude marked as contradicted a fact that names the subject or a value of
      this fact, in the recorded reply about a fact the document created. A document whose
      facts were attached to existing ones (e.g. by the exact-sentence shortcut) has no
      reply of its own and is not detected.
    * MA-BMF - the document raised a conflict about the claimed value.
    * Mem0 - the document invalidated or removed a graph relation of this kind of fact about
      the subject, deleted a memory naming the subject, or updated a memory so that a value
      of this fact named before is no longer named (an UPDATE that only adds a date is not
      a clash).
    Accepted: right after the document the current value is exactly the claim, and it was
    not exactly the claim just before.
    """
    flags = flagged_by_graphiti(run) if kind == "graphiti" else {}
    by_ep = {c["episode"]: c for c in current}
    rows, ambiguous, seen = [], 0, set()
    for rec in trace:
        ep = labels[rec["episode"]]
        slot, claim = ep["slot"], truth.canon(ep["slot"], ep["value_label"])
        t = truth.tl[slot]
        names = [t["subject_label"], *truth.labels(slot)]
        if kind == "mem0":
            g = rec.get("graph") or {}
            values = [v for v in [*truth.labels(slot), ep["value_label"]] if norm(v)]
            has = lambda text, n: set(norm(n)) <= set(norm(text or ""))  # noqa: E731
            # a graph relation of this kind of fact, about this subject, invalidated or removed
            detected = any(relation_matches(x["relationship"], t["relation"])
                           and (has(x["source"], t["subject_label"]) or has(x["target"], t["subject_label"]))
                           for x in g.get("invalidated", []) + g.get("removed", []))
            for e in rec.get("events", []):
                old, new = e.get("previous_memory") or e.get("memory"), e.get("memory")
                if e.get("event") == "DELETE" and has(old, t["subject_label"]):
                    detected = True
                # an UPDATE that replaces a value of this fact (not one that only adds a date)
                if e.get("event") == "UPDATE" and any(has(old, v) and not has(new, v) for v in values):
                    detected = True
        elif kind == "mabmf":
            detected = any(c.get("episode") == rec["episode"] and same(c["new_value"], claim)
                           for c in (rec.get("mabmf") or {}).get("conflicts", []))
        else:
            # a sentence already stored as a fact takes the exact-sentence shortcut (no Claude reply);
            # otherwise the replies about the sentences of the facts this document created
            sentences = {" ".join(norm(e["fact"])) for e in rec.get("created", [])} - seen
            replies = [rep for s in sentences for rep in flags.get(s, [])]
            ambiguous += len(replies) > 1
            detected = any(set(norm(n)) <= set(norm(f)) for rep in replies for f in rep for n in names if norm(n))
            seen |= sentences
        c = by_ep.get(ep["id"], {"answer": [], "before": []})
        after, before = set(c["answer"]), set(c["before"])
        rows.append({"episode": ep["id"], "case": ep["case"], "clash": ep["case"] in CLASH_CASES,
                     "detected": detected, "accepted": after == {claim} and before != {claim},
                     "genuine": ep["case"] == "genuine change"})
    clash = [r for r in rows if r["clash"]]
    if not current:  # no current value (Mem0 vector memory): detection only
        return {"detection": prf([(r["detected"], r["clash"]) for r in rows]), "acceptance": None,
                "accepted_by_case": None, "final_accuracy": None,
                "detected_by_case": {k: [sum(r["detected"] for r in rows if r["case"] == k),
                                         sum(r["case"] == k for r in rows)] for k in sorted({r["case"] for r in rows})},
                "documents_with_several_replies": 0, "rows": rows}
    last = {}
    for c in current:
        last[c["slot"]] = c
    return {
        "detection": prf([(r["detected"], r["clash"]) for r in rows]),
        "acceptance": prf([(r["accepted"], r["genuine"]) for r in clash]),
        "accepted_by_case": {k: [sum(r["accepted"] for r in clash if r["case"] == k),
                                 sum(r["case"] == k for r in clash)] for k in CLASH_CASES},
        "detected_by_case": {k: [sum(r["detected"] for r in rows if r["case"] == k),
                                 sum(r["case"] == k for r in rows)] for k in sorted({r["case"] for r in rows})},
        "final_accuracy": [sum(c["score"] == "correct" for c in last.values()), len(last)],
        "documents_with_several_replies": ambiguous,
        "rows": rows,
    }


def evaluate_run(run: Path, variant: dict, stream: dict, truth: Truth) -> dict | None:
    path = run / "trace.jsonl"
    if not path.exists():
        return None
    trace = [json.loads(line) for line in path.open(encoding="utf-8")]
    labels = {e["id"]: e for e in stream["episodes"]}
    is_mabmf = bool(variant.get("options", {}).get("mabmf"))
    kind = "mabmf" if is_mabmf else variant.get("framework", "graphiti")
    if kind == "mem0" and not variant.get("options", {}).get("graph"):
        # vector memory only: memories are returned as stored, there is no current value to score
        return {"current": None, "decisions": None, "documents": len(trace),
                "seconds_per_document": sum(r.get("seconds", 0) for r in trace) / len(trace) if trace else None,
                "conflict": conflict_metrics(run, trace, labels, [], truth, kind)}
    if is_mabmf:
        states = ((rec, None) for rec in trace)
    elif kind == "mem0":
        states = mem0_graph_states(trace)
    else:
        states = graphiti_states(trace)

    now: dict[str, date] = {}
    prev: dict[str, set[str]] = {}
    current, decisions = [], []
    for rec, edges in states:
        ep = labels[rec["episode"]]
        slot = ep["slot"]
        pub = d(ep["published"])
        now[slot] = max(now.get(slot, pub), pub)
        when = now[slot]
        ans = mabmf_answer(rec, slot, truth) if is_mabmf else graphiti_answer(edges, slot, truth, when)
        sc = truth.score(slot, ans, when)
        before = prev.get(slot, set())
        current.append({"episode": ep["id"], "slot": slot, "relation": ep["relation"], "case": ep["case"],
                        "date": when.isoformat(), "truth": truth.at(slot, when), "answer": sorted(ans), "score": sc,
                        "before": sorted(before)})
        claim = truth.canon(slot, ep["value_label"])
        if len(before) == 1 and claim not in before:
            decisions.append({"episode": ep["id"], "relation": ep["relation"], "case": ep["case"],
                              "before": sorted(before), "claim": claim, "after": sorted(ans),
                              "accepted": ans == {claim}, "should_accept": ep["true_at_publication"]})
        prev[slot] = ans

    out = {"current": current, "decisions": decisions,
           "seconds_per_document": sum(r.get("seconds", 0) for r in trace) / len(trace) if trace else None,
           "documents": len(trace)}
    out["conflict"] = conflict_metrics(run, trace, labels, current, truth, kind)

    if is_mabmf:
        conflicts = []
        for rec in trace:
            for c in (rec.get("mabmf") or {}).get("conflicts", []):
                ep = labels[rec["episode"]]
                # the fact the conflict is about: normally the document's own fact; otherwise
                # (a recompute on another fact) a fact of that kind holding one of the two values
                pred = c["fact_id"].split("|")[-1]
                slot = ep["slot"]
                if PREDICATE[truth.tl[slot]["relation"]] != pred:
                    cand = [s for s, t in truth.tl.items() if PREDICATE[t["relation"]] == pred
                            and any(same(c["new_value"], v) or same(c["old_value"], v) for v in truth.labels(s))]
                    slot = cand[0] if cand else slot
                when = d(c["time"])
                new = truth.canon(slot, c["new_value"])
                conflicts.append({"id": c["id"], "episode": rec["episode"], "slot": slot, "case": ep["case"],
                                  "time": when.isoformat(), "old": c["old_value"], "new": c["new_value"],
                                  "belief": c["belief"], "decision": c["decision"],
                                  "label": int(new == truth.at(slot, when))})
        ps = [c["belief"] for c in conflicts]
        ys = [c["label"] for c in conflicts]
        out["conflicts"] = conflicts
        out["belief"] = {"n": len(ps), "positives": sum(ys), "brier": brier(ps, ys), "ece": ece(ps, ys),
                         "at_threshold": {str(t): prf([(p >= t, bool(y)) for p, y in zip(ps, ys)])
                                          for t in THRESHOLDS}}
    return out


def history(run: Path, variant: dict, stream: dict, truth: Truth) -> list[dict] | None:
    points = defaultdict(set)
    for ep in stream["episodes"]:
        points[ep["slot"]].add(d(ep["published"]))
    if variant.get("options", {}).get("mabmf"):
        if not (run / "mabmf.db").exists():
            return None
        db = sqlite3.connect(str(run / "mabmf.db"))
        db.row_factory = sqlite3.Row
        facts = []
        for f in db.execute("SELECT * FROM facts"):
            first = db.execute("SELECT value_name FROM observations WHERE fact_id=? AND kind='first value' "
                               "ORDER BY id LIMIT 1", (f["fact_id"],)).fetchone()
            ch = db.execute("SELECT time, to_value FROM changes WHERE fact_id=? AND active=1 ORDER BY time",
                            (f["fact_id"],)).fetchall()
            facts.append((f["subject_name"], f["predicate"], first["value_name"] if first else None,
                          [(d(c["time"]), c["to_value"]) for c in ch]))

        def answer(slot, when):
            t = truth.tl[slot]
            out = set()
            mine = [f for f in facts if f[1] == PREDICATE[t["relation"]]]
            best = max((level(f[0], t["subject_label"]) for f in mine), default=0)
            for subj, pred, first, changes in mine:
                if not best or level(subj, t["subject_label"]) != best:
                    continue
                v = first
                for ct, cv in changes:
                    if ct <= when:
                        v = cv
                if v:
                    out.add(truth.canon(slot, v))
            return out
    else:
        if not (run / "edges_final.csv").exists():
            return None
        with (run / "edges_final.csv").open(encoding="utf-8") as fh:
            edges = list(csv.DictReader(fh))

        def answer(slot, when):
            return graphiti_answer(edges, slot, truth, when)
    rows = []
    for slot, pts in points.items():
        for p in sorted(pts):
            if truth.at(slot, p) is None:
                continue
            a = answer(slot, p)
            rows.append({"slot": slot, "date": p.isoformat(), "truth": truth.at(slot, p), "answer": sorted(a),
                         "score": truth.score(slot, a, p)})
    return rows


def fmt(x, pct=False) -> str:
    if x is None:
        return "n/a"
    return f"{x:.3f}"


def main(name: str) -> None:
    ds = get_dataset(name)
    stream = json.loads(ds["stream"].read_text(encoding="utf-8"))
    truth = Truth(json.loads(ds["timelines"].read_text(encoding="utf-8")))
    variants = {m: get_method(m, name) for m in ds["methods"]}
    res_root = ds["results"]
    results = {}
    for name, v in variants.items():
        r = evaluate_run(res_root / name, v, stream, truth)
        if r is None:
            continue
        r["history"] = history(res_root / name, v, stream, truth)
        results[name] = r
    (res_root / "metrics.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")

    L = [f"# {ds['name']}: metrics", "",
         "Generated by `scripts/evaluate_wikidata.py`; definitions in its docstring. "
         f"Stream: {ds['stream'].relative_to(REPO_ROOT).as_posix()} ({len(stream['episodes'])} documents). "
         "One run per method.", "",
         "## Conflict metrics (definitions in NOTES.md §4 and `conflict_metrics`)", "",
         "Clash documents: labelled genuine change, wrong value or outdated restatement. "
         "Detection is scored on all documents (positive = clash); acceptance on clash documents "
         "(positive = genuine change).", "",
         "| Variant | Detection P / R / F1 | Acceptance P / R / F1 | Genuine changes accepted "
         "| Wrong values accepted | Outdated accepted | Final value correct (per fact) |",
         "|---|---|---|---|---|---|---|"]
    for n, r in results.items():
        cm = r["conflict"]
        de, ac, by = cm["detection"], cm["acceptance"], cm["accepted_by_case"]
        if ac is None:  # no current value to score
            L.append(f"| `{n}` | {fmt(de['precision'])} / {fmt(de['recall'])} / {fmt(de['f1'])} "
                     "| n/a | n/a | n/a | n/a | n/a |")
            continue
        L.append(f"| `{n}` | {fmt(de['precision'])} / {fmt(de['recall'])} / {fmt(de['f1'])} "
                 f"| {fmt(ac['precision'])} / {fmt(ac['recall'])} / {fmt(ac['f1'])} | "
                 + " | ".join(f"{a}/{b}" for a, b in (by[k] for k in CLASH_CASES))
                 + f" | {cm['final_accuracy'][0]}/{cm['final_accuracy'][1]} |")
    L += ["", "Detected by case (detected / documents):", "",
          "| Variant | " + " | ".join(next(iter(results.values()))["conflict"]["detected_by_case"]) + " |",
          "|---|" + "---|" * len(next(iter(results.values()))["conflict"]["detected_by_case"])]
    for n, r in results.items():
        L.append(f"| `{n}` | " + " | ".join(f"{a}/{b}" for a, b in r["conflict"]["detected_by_case"].values()) + " |")
    amb = {n: r["conflict"]["documents_with_several_replies"] for n, r in results.items()}
    if any(amb.values()):
        L += ["", "Documents whose sentence matched more than one recorded Claude reply (counted as detected if any "
              "reply flagged the fact): " + ", ".join(f"`{n}` {k}" for n, k in amb.items() if k) + "."]
    novalue = [n for n, r in results.items() if r["current"] is None]
    if novalue:
        L += ["", "n/a: " + ", ".join(f"`{n}`" for n in novalue) + " keeps vector memories only and never updates "
              "or deletes them, so it has no current value to score; it is left out of the sections below."]
    results = {n: r for n, r in results.items() if r["current"] is not None}
    L += ["", "## Current value and history", "",
         "| Variant | Kind | Current correct | Outdated | Wrong | Several | Missing | Outdated-answer rate "
         "| History correct | s/doc |", "|---|---|---|---|---|---|---|---|---|---|"]
    for n, r in results.items():
        c = Counter(x["score"] for x in r["current"])
        k = len(r["current"])
        h = r["history"]
        L.append(f"| `{n}` | {variants[n]['kind']} | **{c['correct']}/{k}** ({c['correct'] / k:.1%}) | {c['outdated']} "
                 f"| {c['wrong']} | {c['several']} | {c['missing']} | {c['outdated'] / k:.1%} | "
                 + (f"{sum(x['score'] == 'correct' for x in h)}/{len(h)}" if h else "n/a")
                 + f" | {r['seconds_per_document']:.1f} |")
    L += ["", "### Current value by case of the document", "",
          "| Variant | " + " | ".join(sorted({x['case'] for r in results.values() for x in r['current']})) + " |"]
    cases = sorted({x['case'] for r in results.values() for x in r['current']})
    L.append("|---|" + "---|" * len(cases))
    for n, r in results.items():
        cells = []
        for cs in cases:
            g = [x for x in r["current"] if x["case"] == cs]
            cells.append(f"{sum(x['score'] == 'correct' for x in g)}/{len(g)}")
        L.append(f"| `{n}` | " + " | ".join(cells) + " |")
    L += ["", "## Conflict decisions, earlier definition (documents that challenge the system's current answer; "
          "cited in reports/step2-*)", "",
          "| Variant | Challenges | Should accept | Accepted | Precision | Recall | F1 | Accuracy |",
          "|---|---|---|---|---|---|---|---|"]
    for n, r in results.items():
        m = prf([(x["accepted"], x["should_accept"]) for x in r["decisions"]])
        L.append(f"| `{n}` | {m['n']} | {m['tp'] + m['fn']} | {m['tp'] + m['fp']} | {fmt(m['precision'])} | "
                 f"{fmt(m['recall'])} | {fmt(m['f1'])} | {fmt(m['accuracy'])} |")
    L += ["", "By case (accepted / challenges):", "", "| Variant | " + " | ".join(cases) + " |",
          "|---|" + "---|" * len(cases)]
    for n, r in results.items():
        cells = []
        for cs in cases:
            g = [x for x in r["decisions"] if x["case"] == cs]
            cells.append(f"{sum(x['accepted'] for x in g)}/{len(g)}" if g else "-")
        L.append(f"| `{n}` | " + " | ".join(cells) + " |")
    mab = {n: r for n, r in results.items() if "belief" in r}
    if mab:
        L += ["", "## Belief quality (MA-BMF conflicts, belief when first judged)", "",
              "| Variant | Conflicts | New value true | Brier | ECE | " + " | ".join(
                  f"P/R/F1 at {t}" for t in THRESHOLDS) + " |", "|---|---|---|---|---|" + "---|" * len(THRESHOLDS)]
        for n, r in mab.items():
            b = r["belief"]
            cells = [f"{fmt(m['precision'])} / {fmt(m['recall'])} / {fmt(m['f1'])}"
                     for m in (b["at_threshold"][str(t)] for t in THRESHOLDS)]
            L.append(f"| `{n}` | {b['n']} | {b['positives']} | {fmt(b['brier'])} | {fmt(b['ece'])} | "
                     + " | ".join(cells) + " |")
    (res_root / "metrics.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {res_root / 'metrics.md'} ({len(results)} runs)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "wikidata-synthetic-v2/dev")
