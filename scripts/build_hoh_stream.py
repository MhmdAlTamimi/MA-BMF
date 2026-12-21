"""Build the hoh-edited streams (data/processed/hoh-edited/{dev,test}/) from the raw HoH-QAs release.

"Edited" because this is NOT the original HoH benchmark. Every document has an "origin":
* "HoH":         the passage, its answer and its date are HoH's (first value, genuine change).
* "added by us": a copy of a HoH passage that we placed at a later date (confirmation,
                 outdated restatement). HoH has no such documents.
In all documents, and in the questions, we also put the article title in front.

HoH (Ouyang et al., ACL 2025) pairs a question with its answer and evidence passage
in the latest monthly English-Wikipedia snapshot, plus the earlier answers and
evidence for the same question ("outdated_infos"), each with its snapshot date.
Snapshots are monthly, 2024-06-01 to 2024-12-01.

One question is one fact (its "timeline"). Its versions, oldest first, are the
outdated_infos followed by the current answer. Documents (same document kinds as
wikidata-synthetic-v2):
* first value:    the oldest version's evidence, published on its snapshot date.
* genuine change: every later version's evidence, published on its snapshot date.
* confirmation:   the newest version's evidence again, at a later monthly snapshot
                  (each later snapshot up to 2024-12-01 with probability 0.3). This
                  assumes the passage is unchanged there, because HoH records no later
                  change for the question.
* outdated restatement: after a change, with probability 0.3 (as wikidata-synthetic-v2), the
                  previous version's evidence again, at a random later monthly snapshot
                  (skipped if there is none). Real text, placed late by us: HoH's own
                  premise is that outdated passages stay in the corpus.
There are no wrong values: HoH has no false claims, and we do not invent any.

Document text: 'From the Wikipedia article "<title>": <evidence>' (the evidence alone
often does not name its subject). Each episode carries its question (with the same
title prefix) so the runners can ask it after the document.

Selection (seeded): records where every version has a non-empty answer, an evidence
passage of at most 400 characters, and an answer and evidence that differ from the
previous version's (drops 1,825 records whose "outdated" answer equals the current
one); the question text is unique in the release. Articles are split by the parity of
their Wikipedia page id (even: dev, odd: test), then 80 questions are sampled per split
at the natural rate of multi-version questions. Same-date documents are shuffled.

Usage:
    .venv/Scripts/python scripts/build_hoh_stream.py
"""

from __future__ import annotations

import collections
import json
import random
import sys
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/hoh/2026-12-20/hoh_qas_240601_241201.parquet"
OUT = ROOT / "data/processed/hoh-edited"
SEED = 20261220
PER_SPLIT = 80
P_CONFIRM = 0.3
P_OUTDATED = 0.3
MAX_EVIDENCE = 400
SNAPSHOTS = ["2024-06-01", "2024-07-01", "2024-08-01", "2024-09-01", "2024-10-01", "2024-11-01", "2024-12-01"]


def norm(s: str) -> str:
    return " ".join(s.lower().split()).strip(" .")


def versions(r: dict) -> list[dict]:
    vs = [{"answer": o["answer"], "evidence": o["evidence"], "date": o["last_modified_time"]}
          for o in r["outdated_infos"]]
    vs.append({"answer": r["answer"], "evidence": r["evidence"], "date": str(r["last_modified_time"].date())})
    return vs


def usable(vs: list[dict]) -> bool:
    for i, v in enumerate(vs):
        if not v["answer"].strip() or not v["evidence"].strip() or len(v["evidence"]) > MAX_EVIDENCE:
            return False
        if v["date"] not in SNAPSHOTS:
            return False
        if i and (norm(v["answer"]) == norm(vs[i - 1]["answer"]) or v["evidence"] == vs[i - 1]["evidence"]
                  or v["date"] <= vs[i - 1]["date"]):
            return False
    return True


def build(rows: list[dict], rng: random.Random, prefix: str) -> tuple[list[dict], dict]:
    timelines, docs = {}, []
    for r in rows:
        art, title = r["document"]["id"], r["document"]["title"]
        slot = f"hoh:{art}:{len([s for s in timelines if s.startswith(f'hoh:{art}:')])}"
        vs = versions(r)
        q = f'About "{title}": {r["question"]}'
        timelines[slot] = {"question": q, "hoh_question": r["question"], "title": title, "article_id": art,
                           "versions": vs}

        def doc(v, case, date, true):
            docs.append({"published": date, "slot": slot, "claim": v["answer"], "case": case,
                         "origin": "HoH" if case in ("first value", "genuine change") else "added by us",
                         "true_at_publication": true, "question": q,
                         "text": f'From the Wikipedia article "{title}": {v["evidence"]}'})

        for i, v in enumerate(vs):
            doc(v, "first value" if i == 0 else "genuine change", v["date"], True)
            if i and rng.random() < P_OUTDATED:
                later = [s for s in SNAPSHOTS if s > v["date"]]
                if later:
                    doc(vs[i - 1], "outdated restatement", rng.choice(later), False)
        for s in SNAPSHOTS:
            if s > vs[-1]["date"] and rng.random() < P_CONFIRM:
                doc(vs[-1], "confirmation", s, True)
    rng.shuffle(docs)
    docs.sort(key=lambda d: d["published"])  # stable: same-date documents stay shuffled
    for n, d in enumerate(docs, 1):
        d["id"] = f"{prefix}{n:04d}"
    return [{"id": d.pop("id"), **d} for d in docs], timelines


def main() -> None:
    rows = pq.read_table(RAW).to_pylist()
    qcount = collections.Counter(r["question"] for r in rows)
    pool = [r for r in rows if qcount[r["question"]] == 1 and usable(versions(r))]
    print(f"{len(rows)} records, {len(pool)} usable")
    rng = random.Random(SEED)
    for split, parity, prefix in (("dev", 0, "HD"), ("test", 1, "HT")):
        cand = sorted((r for r in pool if int(r["document"]["id"]) % 2 == parity), key=lambda r: r["question"])
        chosen = rng.sample(cand, PER_SPLIT)
        episodes, timelines = build(chosen, rng, prefix)
        d = OUT / split
        d.mkdir(parents=True, exist_ok=True)
        (d / "stream.json").write_text(json.dumps(
            {"description": f"hoh-edited, {split} split: NOT the original HoH benchmark. Wikipedia passages from HoH-QAs in "
                            "date order, plus documents we added (copies of HoH passages at later dates; see each "
                            "document's 'origin'). Article titles added to every passage and question. "
                            "Built by scripts/build_hoh_stream.py; rules in its docstring.",
             "episodes": episodes}, indent=1, ensure_ascii=False), encoding="utf-8")
        (d / "timelines.json").write_text(json.dumps(timelines, indent=1, ensure_ascii=False), encoding="utf-8")
        cases = collections.Counter(e["case"] for e in episodes)
        multi = sum(len(t["versions"]) > 2 for t in timelines.values())
        print(f"{split}: {len(episodes)} documents, {len(timelines)} questions ({multi} with 2+ changes): "
              f"{dict(cases)}")


if __name__ == "__main__":
    sys.exit(main())
