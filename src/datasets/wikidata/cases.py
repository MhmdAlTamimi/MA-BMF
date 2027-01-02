"""Build the evaluation cases, their labels and the training years from the cleaned timelines."""
import csv
import sys
from collections import Counter
from datetime import date

from .clean import OUT, STUDIED, lines, load
from .data import arguments, PROPERTIES
from .explore import CUTOFF, FIRST, HORIZONS, eligible, holder, holds, outcomes
from src.formatting import table

CUTOFF_DAY = date(CUTOFF, 12, 31)
KINDS = {("1", "1"): "Stayed", ("0", "0"): "Changed", ("0", "1"): "Returned",
         ("0", ""): "Persistence only", ("", "1"): "Validity only", ("", ""): "Neither"}


def make_cases(p, entities):
    """What a predictor may see: one line per certain holder at the cutoff and target date."""
    for s, value in eligible(entities, CUTOFF)[0].items():
        for years in HORIZONS:
            yield {"case": f"{p}-{s}-{CUTOFF}-{CUTOFF + years}", "property": p, "entity": s, "value": value,
                   "cutoff": CUTOFF_DAY, "target": date(CUTOFF + years, 12, 31), "years": years}


def make_label(case, records):
    """Both outcomes of a case, and why one is not known."""
    value, target = case["value"], case["target"]
    persistence, validity = outcomes(records, value, CUTOFF_DAY, target)
    others = any(r.value != value and CUTOFF_DAY < r.start[0] <= target for r in records)
    return {"case": case["case"], "persistence": persistence, "validity": validity,
            "why_persistence_unknown": None if persistence is not None else
            "Another holder's dates conflict or are unclear" if others else "No unbroken record to the target",
            "why_validity_unknown": None if validity is not None else holder(records, target)[1]}


def seen_at_cutoff(records, confirmed):
    """The records without anything dated after the cutoff.

    The confirmed holder of a case was in office on the cutoff day. When they left stays hidden.
    Any other end after the cutoff becomes unknown.
    """
    seen = []
    for record in records:
        if record.start[0] > CUTOFF_DAY:
            continue
        if record.end and record.end[1] > CUTOFF_DAY:
            in_office = record.value == confirmed and holds(record, CUTOFF_DAY)
            record = record._replace(end=(CUTOFF_DAY, CUTOFF_DAY) if in_office else None)
        seen.append(record)
    return seen


def make_training(p, entities):
    """One line per entity and year that began with a certain holder, and whether that holder changed."""
    confirmed = eligible(entities, CUTOFF)[0]
    seen = {s: seen_at_cutoff(records, confirmed.get(s)) for s, records in entities.items()}
    for year in range(FIRST.year, CUTOFF + 1):
        for s, value in eligible(seen, year - 1)[0].items():
            persistence, _ = outcomes(seen[s], value, date(year - 1, 12, 31), date(year, 12, 31))
            yield {"property": p, "entity": s, "year": year,
                   "changed": None if persistence is None else 1 - persistence}


def write(name, rows):
    with open(OUT / f"{name}.csv", "w", newline="") as file:
        out = csv.DictWriter(file, rows[0])
        out.writeheader()
        out.writerows(rows)


def report(entities):
    """Read the written files back and print what they hold."""
    cases, labels, training = lines("cases"), {line["case"]: line for line in lines("labels")}, lines("training")
    names = ["", *(PROPERTIES[p] for p in STUDIED)]


    reasons = {p: eligible(entities[p], CUTOFF)[1] for p in STUDIED}
    table(f"Entities on 31 December {CUTOFF}", names,
          [["Cleaned histories", *(len(entities[p]) for p in STUDIED)],
           *([reason, *(reasons[p][reason] for p in STUDIED)] for reason in
             ("One holder", "No end recorded", "Several possible holders", "Nobody recorded",
              "Unknown person or coarse date"))])

    found = Counter()
    for case in cases:
        label = labels[case["case"]]
        kind = KINDS[label["persistence"], label["validity"]]
        found[case["property"], case["years"], kind] += 1
        for outcome in ("persistence", "validity"):
            found[outcome, label[f"why_{outcome}_unknown"], case["property"]] += 1
    table("Cases", ["Property", "Years", "Cases", "Both labels", *KINDS.values()],
          [[PROPERTIES[p], str(h), sum(n := [found[p, str(h), kind] for kind in KINDS.values()]), sum(n[:3]), *n]
           for p in STUDIED for h in HORIZONS])
    for outcome in ("persistence", "validity"):
        table(f"Why {outcome} is not known", names,
              [[why, *(found[outcome, why, p] for p in STUDIED)]
               for why in sorted({key[1] for key in found if key[0] == outcome and key[1]})])

    years = Counter((line["property"], line["changed"]) for line in training)
    table(f"Training years ending {FIRST.year}-{CUTOFF}", names,
          [["Entities", *(len({x["entity"] for x in training if x["property"] == p}) for p in STUDIED)],
           *([name, *(years[p, changed] for p in STUDIED)]
             for name, changed in (("No change", "0"), ("Change", "1"), ("Not known", "")))])


def main(details=False):
    entities, _, _ = load()
    cases = [case for p in STUDIED for case in make_cases(p, entities[p])]
    labels = [make_label(case, entities[case["property"]][case["entity"]]) for case in cases]
    training = [line for p in STUDIED for line in make_training(p, entities[p])]
    write("cases", cases)
    write("labels", labels)
    write("training", training)
    both = sum(x["persistence"] is not None and x["validity"] is not None for x in labels)
    known = sum(x["changed"] is not None for x in training)
    print(f"{both:,} of {len(cases):,} cases have both labels, {known:,} usable training years.")
    if details:
        report(entities)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(**arguments(snapshot=False))
