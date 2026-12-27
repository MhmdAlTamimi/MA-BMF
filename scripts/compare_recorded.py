"""Compare unchanged policies on recorded revisions and edited dev/test streams."""
import csv
import json
from datetime import date

from compare_training_free import ROOT, benchmark, score

DATA = ROOT / "data/processed"
OUT = ROOT / "results/recorded-splits"
PRIORS = (.01, .13, .33, .50, .90)
SPLITS = ("dev", "test")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def wikidata(split, recorded):
    folder = DATA / "wikidata-synthetic-v2" / split
    histories = read(folder/"timelines.json")
    if recorded:
        # Same slots and time window, but use dated changes directly. No
        # randomized lags, generated reports, or undated birth controls.
        events = []
        for slot, h in histories.items():
            previous = None
            for j, p in enumerate(h["periods"]):
                if not p["start"]:
                    continue
                start = max("2000-01-01", p["start"])
                end = min("2025-12-31", p["end"] or "2025-12-31")
                if start >= end or p["value"] == previous:
                    continue
                events.append(dict(id=f"{slot}/{j}", slot=slot, relation=h["relation"],
                                   published=start, value=p["value"], subject=slot.split("|")[0],
                                   case="first value" if previous is None else "genuine change",
                                   true_at_publication=True))
                previous = p["value"]
        events.sort(key=lambda e:e["published"])
    else:
        events = read(folder/"stream.json")["episodes"]
    for e in events:
        periods = histories[e["slot"]]["periods"]
        e["day"] = date.fromisoformat(e["published"]).toordinal()
        e["truth"] = next((p["value"] for p in periods if e["relation"] == "P19" or
                           p["start"] <= e["published"] < (p["end"] or "9999-12-31")), None)
        assert (e["truth"] == e["value"]) == e["true_at_publication"]
    return events


def hoh(split, recorded, annual):
    folder = DATA / "hoh-edited" / split
    histories = read(folder/"timelines.json")
    events = []
    for e in read(folder/"stream.json")["episodes"]:
        if recorded and e["origin"] != "HoH":
            continue
        h = histories[e["slot"]]
        truth = next(v for v in reversed(h["versions"]) if v["date"] <= e["published"])
        if e["origin"] == "HoH":
            assert (truth["date"], truth["answer"]) == (e["published"], e["claim"])
        e.update(day=date.fromisoformat(e["published"]).toordinal(), value=e["claim"],
                 truth=truth["answer"], subject=h["article_id"], annual=annual,
                 true_at_publication=e["claim"] == truth["answer"])
        events.append(e)
    assert sum(e["origin"] == "HoH" for e in events) == sum(len(h["versions"]) for h in histories.values())
    return events


def evaluate(events, dataset, split, prior, details):
    conflicts, _ = benchmark(events)
    rows = []
    for method in ("latest", "rule"):
        _, trace = benchmark(events, method)
        final = {e["slot"]:r for e,r in zip(events,trace)}
        tp = fp = pos = 0
        for e, features, years in conflicts:
            prob = float(score(method, features[None,:], years)[0])
            yes = prob >= .5
            true = e["true_at_publication"]
            pos += true
            tp += yes and true
            fp += yes and not true
            details.append(dict(dataset=dataset, split=split, prior=prior, method=method,
                                id=e["id"], slot=e["slot"], date=e["published"], case=e["case"],
                                target=true, accept=yes, score=prob if method=="rule" else None))
        neg = len(conflicts)-pos
        rows.append(dict(dataset=dataset, split=split, prior=prior, method=method,
                         slots=len(final), documents=len(events), conflicts=len(conflicts),
                         true=pos, false=neg, tp=tp, fp=fp, fixed_correct=tp+neg-fp,
                         online_correct=sum(r["correct"] is True for r in trace),
                         online_n=sum(r["correct"] is not None for r in trace),
                         final_correct=sum(r["correct"] is True for r in final.values()),
                         final_n=sum(r["correct"] is not None for r in final.values())))
    return rows


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    summary, details = [], []
    for split in SPLITS:
        accurate = [e for e in wikidata(split, False) if e["true_at_publication"]]
        summary.extend(evaluate(accurate, "wikidata_accurate_reports", split, "relation", details))
        for recorded in (True, False):
            suffix = "recorded" if recorded else "edited"
            summary.extend(evaluate(wikidata(split, recorded), "wikidata_"+suffix, split,
                                    "relation", details))
            for m in PRIORS:
                summary.extend(evaluate(hoh(split, recorded, m), "hoh_"+suffix, split, m, details))
    for name, rows in (("summary",summary),("decisions",details)):
        with (OUT/f"{name}.csv").open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
