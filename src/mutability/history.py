"""Predict with each entity's own past and the holder's time in office. Uses nothing dated after the cutoff."""
from collections import defaultdict
from datetime import date
from math import prod

from src.datasets.wikidata.cases import CUTOFF_DAY, seen_at_cutoff
from src.datasets.wikidata.clean import STUDIED
from src.datasets.wikidata.explore import CUTOFF, eligible, holder, holds
from .rates import fraction

PRIOR_YEARS = 5  # the property's rate counts as this many observed years. Fixed in the plan, not learned
LONG = 3  # years in office that separate the two tenure groups


def cutoff_view(entities):
    """The records of every history as known at the cutoff."""
    confirmed = {p: eligible(entities[p], CUTOFF)[0] for p in STUDIED}
    return {(p, s): seen_at_cutoff(records, confirmed[p].get(s)) for p in STUDIED for s, records in entities[p].items()}


def start_year(records, day):
    """The year in which the term of the certain holder began, or None if it is not one clear year."""
    value, _ = holder(records, day)
    years = {edge.year for r in records if r.value == value and holds(r, day) for edge in r.start}
    return years.pop() if len(years) == 1 else None


def with_own(changes, rate):
    """The share of an entity's known years with a change, pulled towards a rate. Without known years it is the rate."""
    return (sum(changes) + PRIOR_YEARS * rate) / (len(changes) + PRIOR_YEARS)


def past(training, seen):
    """The known training years per entity, and per property and tenure group at the start of the year."""
    own, groups = defaultdict(list), defaultdict(list)
    for x in training:
        if x["changed"] in ("", None):
            continue
        key, before, changed = (x["property"], x["entity"]), int(x["year"]) - 1, int(x["changed"])
        own[key].append(changed)
        start = start_year(seen[key], date(before, 12, 31))
        if start is not None:
            groups[x["property"], before - start >= LONG].append(changed)
    return own, groups


def make_predictions(cases, rates, own, groups, seen):
    """One line per case and condition. m holds the chance of a change in each forecast year."""
    for case in cases:
        p, key = case["property"], (case["property"], case["entity"])
        rate, start = float(rates[p]), start_year(seen[key], CUTOFF_DAY)
        years = range(CUTOFF, CUTOFF + int(case["years"]))
        tenure = [rate if start is None or not groups.get((p, year - start >= LONG))
                  else fraction(groups[p, year - start >= LONG]) for year in years]
        for condition, m in (("historical", [rate for _ in years]),
                             ("entity_history", [with_own(own.get(key, []), rate) for _ in years]),
                             ("tenure", tenure),
                             ("both", [with_own(own.get(key, []), q) for q in tenure])):
            yield {"case": case["case"], "condition": condition, "m": " ".join(map(str, m)), "t": len(m),
                   "B": prod(1 - x for x in m)}
