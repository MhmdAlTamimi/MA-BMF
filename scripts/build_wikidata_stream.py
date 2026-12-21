"""Step 2b: build the dated Wikidata claim streams (development and test).

Input: data/raw/wikidata/<SNAPSHOT>/<P>.json from fetch_wikidata.py.
Output: data/processed/wikidata-synthetic-v2/{dev,test}/stream.json (documents in date
order), .../{dev,test}/timelines.json (the true timeline of every fact in the
split) and data/processed/wikidata-synthetic-v2/summary.json.

Decisions (2026-12-14, with the user):
* Relations: head coach (P286), CEO (P169), chairperson (P488), head of
  government (P6, countries), head of state (P35, countries), capital (P36,
  countries); place of birth (P19) as a control that never changes.
* Claims that are not genuine changes are added at documented rates (RATES).
* Documents are template sentences; the publication date is passed separately
  (as in step 1), so the wording carries no hint about the label.
* About 600 claims in total (TARGET_CLAIMS per split).

Cleaning (one fact = subject + relation):
* periods with a start date coarser than a year are dropped;
* consecutive periods with the same value are merged;
* a missing end date is set to the next period's start;
* an overlap of up to OVERLAP_DAYS is cut at the next start; facts with longer
  overlaps (two values at once, e.g. co-CEOs) are dropped, because the method
  assumes one value at a time;
* values without an English label are dropped.

Generation, per fact, inside WINDOW (documents are only dated inside it):
* first value: the value holding when the fact enters the window, claimed once
  within FIRST_CLAIM_DAYS of that point;
* genuine change: each later value, claimed within CHANGE_DELAY_DAYS of its
  start date;
* confirmation: the current value restated, Poisson(CONFIRM_PER_YEAR * years)
  per period, at uniform dates inside the period (no cap, so the number of
  documents about a fact grows with time, not with its number of changes);
* outdated restatement: after a change, with probability RATES["outdated"],
  the previous value claimed STALE_DAYS after the change;
* wrong value: for every true document (first value, change, confirmation),
  with probability RATES["wrong_per_document"], one extra document with a value
  of the same relation that was never true for this subject, at a uniform date
  between the fact's first claim and the end of its last period in the window;
* place of birth: 1-3 mentions per person and the same per-document rate.

Facts are split into development and test per relation, alternating within
facts with and without a change, so both splits have the same mix. Within a
split, facts are taken in random order until the relation's share of claims is
reached, so each relation keeps its natural share of facts with changes.

Version 2 (2026-12-14, with the user). Version 1 oversampled changing facts
(half of each relation's facts had a change) and drew wrong values per value
period. Together these made the chance that a conflict is a real change about
the same for every relation, so mutability could not separate true from false
conflicts by construction (dev v1: AUC of the LLM's mutability estimate 0.29).
Version 2 samples facts at their natural change rate and makes errors depend on
the number of documents, i.e. on time, not on the number of changes. Version 1
is kept in data/processed/wikidata-v1 (built by the earlier version of this
script; the backup of that code is in ../MA-BMF_backups). Each split is a separate
stream, replayed on its own.

Usage: python scripts/build_wikidata_stream.py
"""

from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_wikidata import SNAPSHOT  # noqa: E402

RAW = ROOT / "data" / "raw" / "wikidata" / SNAPSHOT
OUT = ROOT / "data" / "processed" / "wikidata-synthetic-v2"

SEED = 20261214
WINDOW = (date(2000, 1, 1), date(2025, 12, 31))  # end before today: Wikidata lags behind recent changes
TARGET_CLAIMS = 300          # per split
CONTROL_SHARE = 0.08         # share of each split's claims for the place-of-birth control
OVERLAP_DAYS = 31
FIRST_CLAIM_DAYS = 180
CHANGE_DELAY_DAYS = 30
CONFIRM_PER_YEAR = 0.25
STALE_DAYS = (30, 3 * 365)
RATES = {"outdated": 0.30, "wrong_per_document": 0.05}
VERSION = 2

RELATIONS = {
    "P286": {"name": "head coach", "template": "{v} is the head coach of {s}."},
    "P169": {"name": "chief executive officer", "template": "{v} is the chief executive officer of {s}."},
    "P488": {"name": "chairperson", "template": "{v} is the chairperson of {s}."},
    "P6": {"name": "head of government", "template": "{v} is the head of government of {s}."},
    "P35": {"name": "head of state", "template": "{v} is the head of state of {s}."},
    "P36": {"name": "capital", "template": "{v} is the capital of {s}."},
}
PERSON_RELATIONS = ("P169", "P6", "P488")  # their values are people, used for the place-of-birth control
BIRTH_TEMPLATE = "{s} was born in {v}."


# ------------------------------------------------------------------ cleaning
def parse_day(t: str | None) -> date | None:
    if not t:
        return None
    m = re.match(r"^\+?(\d{4})-(\d{2})-(\d{2})", t)
    if not m:
        return None
    y, mo, d = (int(x) for x in m.groups())
    return date(y, max(mo, 1), max(d, 1))


def is_label(s: str | None) -> bool:
    return bool(s) and not re.fullmatch(r"Q\d+", s)


def clean(rows: list[dict]) -> tuple[dict, Counter]:
    by_fact = defaultdict(list)
    for r in rows:
        by_fact[(r["s"], r["s_label"])].append(r)
    facts, why = {}, Counter()
    for (s, s_label), rs in by_fact.items():
        if not is_label(s_label):
            why["subject without label"] += 1
            continue
        periods = []
        for r in rs:
            start = parse_day(r["start"])
            if start is None or (r["start_prec"] or 0) < 9 or not is_label(r["v_label"]):
                continue
            end = parse_day(r["end"]) if (r["end_prec"] or 0) >= 9 else None
            periods.append({"v": r["v"], "v_label": r["v_label"], "start": start, "end": end,
                            "start_prec": r["start_prec"]})
        if not periods:
            why["no usable period"] += 1
            continue
        periods.sort(key=lambda p: (p["start"], p["end"] or date.max))
        merged = []
        for p in periods:
            if merged and merged[-1]["v"] == p["v"]:
                last = merged[-1]
                last["end"] = None if (last["end"] is None or p["end"] is None) else max(last["end"], p["end"])
            else:
                merged.append(dict(p))
        ok = True
        for a, b in zip(merged, merged[1:]):
            if a["end"] is None or a["end"] > b["start"]:
                overlap = (a["end"] or date.max) - b["start"] if a["end"] else None
                if a["end"] is not None and overlap.days > OVERLAP_DAYS:
                    ok = False
                    break
                a["end"] = b["start"]
            if a["start"] >= b["start"]:
                ok = False
                break
        if not ok:
            why["two values at once"] += 1
            continue
        facts[s] = {"s": s, "s_label": s_label, "periods": merged}
    return facts, why


# ---------------------------------------------------------------- generation
def rnd_date(rng: random.Random, a: date, b: date) -> date:
    if b <= a:
        return a
    return a + timedelta(days=rng.randint(0, (b - a).days))


def poisson(rng: random.Random, lam: float) -> int:
    l, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= l:
            return k
        k += 1


def in_window(fact: dict) -> list[dict]:
    w0, w1 = WINDOW
    out = []
    for p in fact["periods"]:
        start, end = p["start"], p["end"] or w1
        if end <= w0 or start >= w1:
            continue
        out.append({**p, "a": max(start, w0), "b": min(end, w1)})
    return out


def claims_for_fact(fact: dict, rel: str, pool: list[tuple[str, str]], rng: random.Random) -> list[dict]:
    periods = in_window(fact)
    ever = {p["v"] for p in fact["periods"]}
    out = []

    def claim(day, v, v_label, case, true, within=None):
        if within is not None and not (within["a"] <= day < within["b"]):
            return  # the date fell outside the period it was meant for
        if (truth_at(fact, day) == v) != true:
            return  # e.g. an "outdated" value that has come back by then: the label would be wrong
        out.append({"published": day, "subject": fact["s"], "subject_label": fact["s_label"], "relation": rel,
                    "value": v, "value_label": v_label, "case": case, "true_at_publication": true})

    for i, p in enumerate(periods):
        if (p["b"] - p["a"]).days < 2:
            continue
        if i == 0:
            first = rnd_date(rng, p["a"], min(p["a"] + timedelta(days=FIRST_CLAIM_DAYS), p["b"] - timedelta(days=1)))
            claim(first, p["v"], p["v_label"], "first value", True, within=p)
        else:
            first = rnd_date(rng, p["a"], min(p["a"] + timedelta(days=CHANGE_DELAY_DAYS), p["b"] - timedelta(days=1)))
            claim(first, p["v"], p["v_label"], "genuine change", True, within=p)
            prev = periods[i - 1]
            if rng.random() < RATES["outdated"]:
                day = p["a"] + timedelta(days=rng.randint(*STALE_DAYS))
                if day < WINDOW[1]:
                    # the previous value restated after the change; false whichever value holds then
                    claim(day, prev["v"], prev["v_label"], "outdated restatement", False)
        years = (p["b"] - first).days / 365.25
        for _ in range(poisson(rng, CONFIRM_PER_YEAR * years)):
            claim(rnd_date(rng, first + timedelta(days=1), p["b"] - timedelta(days=1)), p["v"], p["v_label"],
                  "confirmation", True, within=p)
    true_docs = [c for c in out if c["true_at_publication"]]
    if true_docs:
        start = min(c["published"] for c in true_docs) + timedelta(days=1)
        end = periods[-1]["b"] - timedelta(days=1)
        choices = [x for x in pool if x[0] not in ever]
        for _ in true_docs:
            if rng.random() < RATES["wrong_per_document"] and choices and end > start:
                v, v_label = rng.choice(choices)
                claim(rnd_date(rng, start, end), v, v_label, "wrong value", False)
    return out


def truth_at(fact: dict, day: date) -> str | None:
    for p in fact["periods"]:
        if p["start"] <= day and (p["end"] is None or day < p["end"]):
            return p["v"]
    return None


# --------------------------------------------------------------------- build
def main() -> None:
    rng = random.Random(SEED)
    facts_by_rel, cleaning = {}, {}
    for rel in RELATIONS:
        raw = json.loads((RAW / f"{rel}.json").read_text(encoding="utf-8"))
        rows = raw["rows"]
        if "labelled_subjects" in raw:  # large relations: only the labelled sample (see fetch_wikidata.py)
            sample = set(raw["labelled_subjects"])
            rows = [r for r in rows if r["s"] in sample]
        facts, why = clean(rows)
        facts = {s: f for s, f in facts.items() if in_window(f)}
        facts_by_rel[rel] = facts
        cleaning[rel] = {"retrieved": raw["retrieved"], "statements": len(raw["rows"]),
                         "statements_of_labelled_subjects": len(rows),
                         "facts_kept": len(facts), "dropped": dict(why)}

    per_rel_target = TARGET_CLAIMS * (1 - CONTROL_SHARE) / len(RELATIONS)
    splits = {"dev": defaultdict(list), "test": defaultdict(list)}  # rel -> facts
    claims = {"dev": [], "test": []}
    for rel, facts in facts_by_rel.items():
        pool = sorted({(p["v"], p["v_label"]) for f in facts.values() for p in f["periods"]})
        order = sorted(facts)
        rng.shuffle(order)
        changing = [s for s in order if len(in_window(facts[s])) > 1]
        stable = [s for s in order if len(in_window(facts[s])) == 1]
        # alternate dev/test within each group (same mix in both splits); then, per
        # split, take facts in the shuffled order: natural share of changes (version 2)
        queue = {}
        for split, k0 in (("dev", 0), ("test", 1)):
            mine = set(changing[k0::2]) | set(stable[k0::2])
            queue[split] = [s for s in order if s in mine]
        for split in ("dev", "test"):
            q = queue[split]
            n = 0
            for s in q:
                if n >= per_rel_target:
                    break
                cs = claims_for_fact(facts[s], rel, pool, rng)
                if not cs:
                    continue
                splits[split][rel].append(s)
                claims[split] += cs
                n += len(cs)

    # place-of-birth control: people who appear as values in the person relations of the split
    people = sorted({p["v"] for split in splits.values() for rel in PERSON_RELATIONS
                     for s in split[rel] for p in facts_by_rel[rel][s]["periods"]})
    births = json.loads((RAW / "P19_people.json").read_text(encoding="utf-8")) if (RAW / "P19_people.json").exists() else None
    if births is None or births.get("people") != people:  # fetched for another selection of facts
        from fetch_wikidata import fetch_birthplaces  # noqa: E402
        births = fetch_birthplaces(people)
    place_pool = sorted({(r["v"], r["v_label"]) for r in births["rows"] if is_label(r["v_label"])})
    born = defaultdict(set)
    for r in births["rows"]:
        if is_label(r["v_label"]) and is_label(r["s_label"]):
            born[(r["s"], r["s_label"])].add((r["v"], r["v_label"]))
    controls = {}
    for split in ("dev", "test"):
        people = sorted({(p["v"], p["v_label"]) for rel in PERSON_RELATIONS for s in splits[split][rel]
                         for p in facts_by_rel[rel][s]["periods"]})
        people = [x for x in people if len(born.get(x, ())) == 1]  # one recorded birthplace only
        rng.shuffle(people)
        target, n, chosen = TARGET_CLAIMS * CONTROL_SHARE, 0, []
        for (s, s_label) in people:
            if n >= target:
                break
            (v, v_label), = born[(s, s_label)]
            fact = {"s": s, "s_label": s_label, "periods": [{"v": v, "v_label": v_label, "start": date(1, 1, 1),
                                                             "end": None}]}
            k = rng.randint(1, 3)
            for j in range(k):
                claims[split].append({"published": rnd_date(rng, *WINDOW), "subject": s, "subject_label": s_label,
                                      "relation": "P19", "value": v, "value_label": v_label,
                                      "case": "first value" if j == 0 else "confirmation",
                                      "true_at_publication": True})
            for _ in range(k):
                w = [x for x in place_pool if x[0] != v]
                if rng.random() < RATES["wrong_per_document"] and w:
                    wv, wl = rng.choice(w)
                    claims[split].append({"published": rnd_date(rng, *WINDOW), "subject": s,
                                          "subject_label": s_label, "relation": "P19", "value": wv,
                                          "value_label": wl, "case": "wrong value", "true_at_publication": False})
            chosen.append(fact)
            n += k
        controls[split] = chosen

    summary = {"version": VERSION, "seed": SEED, "window": [d.isoformat() for d in WINDOW], "rates": RATES, "cleaning": cleaning,
               "splits": {}}
    for split in ("dev", "test"):
        cs = claims[split]
        # date order; the first claim of a fact always precedes its later claims
        cs.sort(key=lambda c: (c["published"], c["subject"], c["case"] != "first value"))
        fixed = []
        seen_first = set()
        for c in cs:
            key = (c["subject"], c["relation"])
            if c["case"] != "first value" and key not in seen_first:
                continue  # cannot happen by construction, kept as a guard
            seen_first.add(key)
            fixed.append(c)
        docs = []
        for n, c in enumerate(fixed, 1):
            tpl = BIRTH_TEMPLATE if c["relation"] == "P19" else RELATIONS[c["relation"]]["template"]
            docs.append({"id": f"{split.upper()}{n:04d}", "published": c["published"].isoformat(),
                         "slot": f"{c['subject']}|{c['relation']}", "claim": c["value_label"],
                         "case": c["case"], "true_at_publication": c["true_at_publication"],
                         "text": tpl.format(v=c["value_label"], s=c["subject_label"]),
                         "subject": c["subject"], "subject_label": c["subject_label"], "relation": c["relation"],
                         "value": c["value"], "value_label": c["value_label"]})
        timelines = {}
        for rel in RELATIONS:
            for s in splits[split][rel]:
                f = facts_by_rel[rel][s]
                timelines[f"{s}|{rel}"] = {"subject_label": f["s_label"], "relation": rel, "periods": [
                    {"value": p["v"], "value_label": p["v_label"], "start": p["start"].isoformat(),
                     "end": p["end"].isoformat() if p["end"] else None} for p in f["periods"]]}
        for f in controls[split]:
            p = f["periods"][0]
            timelines[f"{f['s']}|P19"] = {"subject_label": f["s_label"], "relation": "P19", "periods": [
                {"value": p["v"], "value_label": p["v_label"], "start": None, "end": None}]}
        d = OUT / split
        d.mkdir(parents=True, exist_ok=True)
        (d / "stream.json").write_text(json.dumps({
            "description": f"Step-2 {split} stream: template sentences from Wikidata histories, in date order. "
                           "Built by scripts/build_wikidata_stream.py; rules in its docstring.",
            "episodes": docs}, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "timelines.json").write_text(json.dumps(timelines, ensure_ascii=False, indent=1), encoding="utf-8")
        summary["splits"][split] = {
            "documents": len(docs), "facts": len(timelines),
            "by_relation": dict(Counter(x["relation"] for x in docs)),
            "by_case": dict(Counter(x["case"] for x in docs)),
            "facts_with_change": sum(1 for k, t in timelines.items() if len(t["periods"]) > 1 and
                                     len([p for p in t["periods"] if p["start"] and
                                          WINDOW[0].isoformat() <= p["start"] <= WINDOW[1].isoformat()]) > 0),
        }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary["splits"], indent=1))
    print(json.dumps(cleaning, indent=1))


if __name__ == "__main__":
    main()
