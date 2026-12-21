"""Step 2a: fetch dated value histories from the Wikidata Query Service.

For each candidate relation, every statement that has a start date (P580) is
fetched, with its end date (P582) when present and the precision of both dates
(9 = year, 10 = month, 11 = day). Deprecated statements are left out. Each
relation is saved to data/raw/wikidata/<snapshot>/<P>.json together with the
query and the retrieval time. Wikidata keeps changing, so each fetch goes into
its own dated snapshot folder; SNAPSHOT is the one the current streams use.

English labels are not taken from the query service (its label service makes
the larger queries exceed the 60 s limit). They are fetched afterwards from the
Wikidata API (wbgetentities, 50 items per request) for every subject that has a
statement touching 2000 or later, and for all values of those subjects. They are
cached in the snapshot folder (labels.json). Relations with more than MAX_LABELLED
such subjects are labelled for a seeded random sample of them only (the list is
saved as "labelled_subjects"); P169, P6 and P35 were fetched before this limit
existed and are labelled in full.

The query service may be rate-limited; the script waits between queries and
retries on HTTP 429/5xx/timeouts.

Usage: python scripts/fetch_wikidata.py [--snapshot YYYY-MM-DD] [P169 P6 ...]
(without --snapshot, missing files of the current SNAPSHOT are fetched)
"""

from __future__ import annotations

import json
import sys
import random
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "2026-12-14"  # raw snapshot used by build_wikidata_stream.py
OUT = ROOT / "data" / "raw" / "wikidata" / SNAPSHOT
ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "research-pipeline/0.1 (academic project)"
TMP = OUT / "_last_response.json"
WAIT_S = 65  # the service currently allows about one request per minute

COUNTRY = "?s wdt:P31 wd:Q6256 ."
RELATIONS = {
    "P169": {"label": "chief executive officer", "restrict": ""},
    "P6": {"label": "head of government", "restrict": COUNTRY},
    "P35": {"label": "head of state", "restrict": COUNTRY},
    "P488": {"label": "chairperson", "restrict": ""},
    "P286": {"label": "head coach", "restrict": ""},
    "P36": {"label": "capital", "restrict": COUNTRY},
}

QUERY = """SELECT ?s ?v ?start ?startPrec ?end ?endPrec WHERE {{
  {restrict}
  ?s p:{p} ?st . ?st ps:{p} ?v ; wikibase:rank ?rank .
  FILTER(?rank != wikibase:DeprecatedRank)
  ?st pqv:P580 ?sv . ?sv wikibase:timeValue ?start ; wikibase:timePrecision ?startPrec .
  OPTIONAL {{ ?st pqv:P582 ?ev . ?ev wikibase:timeValue ?end ; wikibase:timePrecision ?endPrec . }}
}}"""


def run(sparql: str, tries: int = 6) -> list[dict]:
    """Run one query with curl. During the current WDQS outage the service
    refuses Python's HTTP client with a shared 1 request/minute limit even at
    much lower rates; curl requests with the same User-Agent are accepted. The
    script still waits WAIT_S between queries, so it stays within that rate."""
    for i in range(tries):
        res = subprocess.run(
            ["curl", "-s", "--compressed", "-m", "300", "-G", ENDPOINT,
             "--data-urlencode", f"query={sparql}",
             "-H", "Accept: application/sparql-results+json", "-A", USER_AGENT,
             "-D", "-", "-o", str(TMP)],
            capture_output=True, text=True)
        status = re.findall(r"^HTTP/\S+ (\d+)", res.stdout, re.M)
        code = int(status[-1]) if status else None
        if res.returncode == 0 and code == 200:
            try:
                return json.loads(TMP.read_text(encoding="utf-8"))["results"]["bindings"]
            except (json.JSONDecodeError, KeyError) as e:  # e.g. a timeout message in the body
                code = type(e).__name__
        retry = re.search(r"^retry-after:\s*(\d+)", res.stdout, re.M | re.I)
        wait = int(retry.group(1)) if code == 429 and retry else WAIT_S
        print(f"  attempt {i + 1} failed ({code or 'curl exit ' + str(res.returncode)}); waiting {wait}s", flush=True)
        time.sleep(wait)
    raise RuntimeError("query failed after retries")


def simplify(b: dict) -> dict:
    val = lambda k: b[k]["value"] if k in b else None
    qid = lambda k: val(k).rsplit("/", 1)[-1] if val(k) else None
    return {"s": qid("s"), "s_label": None, "v": qid("v"), "v_label": None,
            "start": val("start"), "start_prec": int(val("startPrec")) if val("startPrec") else None,
            "end": val("end"), "end_prec": int(val("endPrec")) if val("endPrec") else None}


BIRTH_QUERY = """SELECT ?s ?v WHERE {{
  VALUES ?s {{ {ids} }}
  ?s p:P19 ?st . ?st ps:P19 ?v ; wikibase:rank ?rank . FILTER(?rank != wikibase:DeprecatedRank)
}}"""

API = "https://www.wikidata.org/w/api.php"
LABELS = OUT / "labels.json"
# Clients whose User-Agent has no contact details are allowed 10 API requests a
# minute (mediawiki.org/wiki/Wikimedia_APIs/Rate_limits, read 2026-12-14). The
# User-Agent stays generic, so requests are spaced 7 s apart.
API_WAIT_S = 7
MAX_LABELLED = 1500
SAMPLE_SEED = 20261214


def labels(qids) -> dict[str, str | None]:
    """English labels of the given items, from the cache or the Wikidata API."""
    cache = json.loads(LABELS.read_text(encoding="utf-8")) if LABELS.exists() else {}
    # "unknown value" statements return a blank node, not an item id; the API
    # would reject the whole batch, so only Q-ids are looked up
    todo = sorted({q for q in qids if q and re.fullmatch(r"Q\d+", q) and q not in cache})
    for i in range(0, len(todo), 50):
        batch = todo[i:i + 50]
        for attempt in range(8):
            res = subprocess.run(["curl", "-s", "--compressed", "-m", "60", "-G", API,
                                  "--data-urlencode", "action=wbgetentities",
                                  "--data-urlencode", "ids=" + "|".join(batch),
                                  "--data-urlencode", "props=labels", "--data-urlencode", "languages=en",
                                  "--data-urlencode", "format=json", "--data-urlencode", "maxlag=5",
                                  "-A", USER_AGENT, "-D", "-", "-o", str(TMP)],
                                 capture_output=True, text=True)
            try:
                ents = json.loads(TMP.read_text(encoding="utf-8"))["entities"]
                break
            except (json.JSONDecodeError, KeyError, FileNotFoundError):
                retry = re.search(r"^retry-after:\s*(\d+)", res.stdout, re.M | re.I)
                wait = int(retry.group(1)) if retry else 60
                print(f"  labels: attempt {attempt + 1} failed; waiting {wait}s", flush=True)
                time.sleep(wait)
        else:
            raise RuntimeError("label request failed after retries")
        for q in batch:
            cache[q] = ents.get(q, {}).get("labels", {}).get("en", {}).get("value")
        if (i // 50) % 20 == 19 or i + 50 >= len(todo):
            LABELS.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
            print(f"  labels: {min(i + 50, len(todo))}/{len(todo)}", flush=True)
        time.sleep(API_WAIT_S)
    return {q: cache.get(q) for q in qids if q}


def add_labels(rows: list[dict], rel: str) -> list[str]:
    """Fill s_label/v_label for subjects with a statement touching 2000 or later.

    A relation with more than MAX_LABELLED such subjects gets labels only for a
    random sample of MAX_LABELLED of them (fixed seed): the stream needs a few
    dozen facts per relation, and the API allows 10 requests a minute. The
    sampled subjects are saved with the rows; build_stream.py uses only those.
    """
    keep = sorted({r["s"] for r in rows if (r["end"] is None or r["end"][:4] >= "2000")})
    if len(keep) > MAX_LABELLED:
        keep = sorted(random.Random(f"{SAMPLE_SEED}-{rel}").sample(keep, MAX_LABELLED))
    keep_set = set(keep)
    need = keep_set | {r["v"] for r in rows if r["s"] in keep_set}
    lab = labels(need)
    for r in rows:
        r["s_label"], r["v_label"] = lab.get(r["s"]), lab.get(r["v"])
    return keep


def fetch_birthplaces(qids: list[str]) -> dict:
    """Place of birth (P19) of the given people, saved to data/wikidata/raw/P19_people.json."""
    sparql = BIRTH_QUERY.format(ids=" ".join(f"wd:{q}" for q in qids if re.fullmatch(r"Q\d+", q)))
    time.sleep(WAIT_S)
    rows = [{"s": b["s"]["value"].rsplit("/", 1)[-1], "v": b["v"]["value"].rsplit("/", 1)[-1]}
            for b in run(sparql)]
    lab = labels({r["s"] for r in rows} | {r["v"] for r in rows})
    for r in rows:
        r["s_label"], r["v_label"] = lab.get(r["s"]), lab.get(r["v"])
    out = {"property": "P19", "label": "place of birth", "people": sorted(qids), "query": sparql, "endpoint": ENDPOINT,
           "retrieved": datetime.now(timezone.utc).isoformat(timespec="seconds"), "rows": rows}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "P19_people.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    return out


def main(props: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for n, p in enumerate(props):
        path = OUT / f"{p}.json"
        if path.exists():
            print(f"{p}: already fetched, skipped")
            continue
        if n:
            time.sleep(WAIT_S)
        sparql = QUERY.format(p=p, restrict=RELATIONS[p]["restrict"])
        print(f"{p} ({RELATIONS[p]['label']}): querying", flush=True)
        rows = [simplify(b) for b in run(sparql)]
        print(f"{p}: {len(rows)} statements fetched; adding labels", flush=True)
        labelled = add_labels(rows, p)
        path.write_text(json.dumps({"property": p, "label": RELATIONS[p]["label"], "query": sparql,
                                    "labelled_subjects": labelled,
                                    "retrieved": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                    "endpoint": ENDPOINT, "rows": rows}, ensure_ascii=False, indent=0),
                        encoding="utf-8")
        print(f"{p}: {len(rows)} statements, {len({r['s'] for r in rows})} subjects", flush=True)


def use_snapshot(name: str) -> None:
    """Point all reads and writes at data/raw/wikidata/<name>/."""
    global OUT, TMP, LABELS
    OUT = ROOT / "data" / "raw" / "wikidata" / name
    TMP = OUT / "_last_response.json"
    LABELS = OUT / "labels.json"


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--snapshot"]:
        use_snapshot(args[1])
        args = args[2:]
    main(args or list(RELATIONS))
