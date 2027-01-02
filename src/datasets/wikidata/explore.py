"""Print facts about the raw Wikidata rows as Markdown tables. Changes nothing."""
import random
import sys
from collections import Counter
from datetime import date, timedelta

from src.formatting import table
from .data import arguments, PROPERTIES, histories, is_invalid, is_known, read, span

FIRST, LAST = date(2000, 1, 1), date(2025, 12, 31)
CUTOFF = 2012  # proposed in the report; every cutoff and target is 31 December
HORIZONS = (1, 3, 5)
HANDOVER = 31  # days two holders may overlap before they count as simultaneous
PRECISION = {11: "day", 10: "month", 9: "year", 8: "decade", 7: "century", None: "none"}


def in_window(start, end):
    """Whether a record can touch 2000-2025. Without an end it can touch any later day."""
    return start is not None and start[0] <= LAST and (end is None or end[1] >= FIRST)


def overlap(a, b):
    """Days two records certainly share. 0 or less is a clean handover or no overlap."""
    if a.end is None or b.end is None:
        return 0
    return (min(a.end[0], b.end[0]) - max(a.start[1], b.start[1])).days


def same_start(a, b):
    """The two start dates can be the same day, so they give no order."""
    return a.start[0] <= b.start[1] and b.start[0] <= a.start[1]


def has_gap(records):
    """More than a day passes between all earlier ends and the next start, whatever the exact dates are."""
    for i, record in enumerate(records[1:], 1):
        ends = [r.end for r in records[:i]]
        if None in ends:
            return False
        if record.start[0] > max(end[1] for end in ends) + timedelta(1):
            return True
    return False


def replaces(other, terms):
    """Whether somebody else certainly took over from a person with these terms.

    Every term that began before must be over within a handover. A later term is a return.
    """
    return all(r.end is not None and (r.end[0] - other.start[1]).days <= HANDOVER
               if r.start[1] <= other.start[1] else overlap(other, r) <= HANDOVER for r in terms)


def returns(records):
    """"documented" for a clear A, B, A; "possible" if only the order of the starts suggests it."""
    found = None
    for i, b in enumerate(records):
        for a in {r.value for r in records[:i]} & {r.value for r in records[i + 1:]} - {b.value}:
            found = "possible"
            mine = [r for r in records if r.value == a]
            before = [r for r in mine if r.start[1] < b.start[0]]
            after = [r for r in mine if r.start[0] > b.start[1]]
            if before and after and b.end and is_known(a) and is_known(b.value) and replaces(b, mine):
                return "documented"
    return found


def flags(records):
    """What one history contains. The first three exclude each other, the others can occur together."""
    values = {r.value for r in records}
    pairs = [(a, b) for i, a in enumerate(records) for b in records[i + 1:]]
    repeats = [(a, b) for a, b in pairs if a.value == b.value]
    pairs = [(a, b) for a, b in pairs if a.value != b.value]
    return {
        "One record": len(records) == 1,
        "Several records, one value": len(records) > 1 and len(values) == 1,
        "Several values": len(values) > 1,
        "Same value in more than one record": bool(repeats),
        "Same value, overlapping records": any(overlap(a, b) > 0 or same_start(a, b) for a, b in repeats),
        "Certain gap": has_gap(records),
        "Order of two values unclear": any(same_start(a, b) for a, b in pairs),
        "Two values overlap 1-31 days": any(0 < overlap(a, b) <= HANDOVER for a, b in pairs),
        "Two values overlap over 31 days": any(overlap(a, b) > HANDOVER for a, b in pairs),
        "No end, then another value starts": any(a.end is None and a.start[1] < b.start[0] for a, b in pairs),
        "Possible return only": returns(records) == "possible",
        "Documented return": returns(records) == "documented",
    }


def holds(record, day):
    """Whether a record covers a day: True, False, or None if its dates cannot tell.

    An end known only by year or month is taken to fall before the last day of that year or month.
    """
    if record.start[0] > day:
        return False
    if record.end is None:
        return None
    if record.end[1] < day or record.end[0] < record.end[1] == day:
        return False
    return True if record.start[1] <= day <= record.end[0] else None


def holder(records, day):
    """The one value recorded on a day, or None, and why."""
    candidates = [r for r in records if holds(r, day) is not False]
    values = {r.value for r in candidates}
    if not values:
        return None, "Nobody recorded"
    if len(values) > 1:
        return None, "Several possible holders"
    if not any(holds(r, day) for r in candidates):
        return None, "No end recorded" if any(r.end is None for r in candidates) else "Unknown person or coarse date"
    value = values.pop()
    return (value, "One holder") if is_known(value) else (None, "Unknown person or coarse date")


def outcomes(records, value, cutoff, target):
    """Persistence and validity of the value held at the cutoff: 1, 0, or None if not known."""
    now, _ = holder(records, target)
    validity = None if now is None else int(now == value)
    mine = [r for r in records if r.value == value]
    others = [r for r in records if r.value != value and cutoff < r.start[0] <= target]
    # A handover tolerance cannot establish a change while the original
    # tenure still covers the entire interval, even in its final month.
    if others and any(holds(r, cutoff) and holds(r, target) for r in mine):
        return None, validity
    replaced = any(is_known(o.value) and o.start[1] <= target and replaces(o, mine) for o in others)
    if validity == 0 or replaced:
        return 0, validity
    if others:
        return None, validity
    covered = cutoff
    for record in mine:
        if record.end and record.start[1] <= covered + timedelta(1):
            covered = max(covered, record.end[0])
    return 1 if covered >= target else None, validity


def eligible(entities, year):
    """Entities with one certain holder at the end of a year, and the reasons for all entities."""
    found, reasons = {}, Counter()
    for s, records in entities.items():
        value, reason = holder(records, date(year, 12, 31)) if records else (None, "A row cannot be placed in time")
        reasons[reason] += 1
        if value:
            found[s] = value
    return found, reasons


def cases(entities, year, horizon):
    """How many eligible entities have each persistence, validity and reason at the target."""
    cutoff, target = date(year, 12, 31), date(year + horizon, 12, 31)
    return Counter((*outcomes(entities[s], value, cutoff, target), holder(entities[s], target)[1])
                   for s, value in eligible(entities, year)[0].items())


def total(found, persistence, validity, reason=None):
    return sum(n for (p, v, why), n in found.items() if (p, v) == (persistence, validity) and reason in (None, why))


def both_known(found):
    return total(found, 1, 1) + total(found, 0, 0) + total(found, 0, 1)


def without_later_dates(entities, day):
    """The same histories with later starts removed and later ends made missing."""
    return {s: [r._replace(end=r.end if r.end and r.end[1] <= day else None) for r in records if r.start[0] <= day]
            for s, records in entities.items()}


def training(entities):
    """One-year intervals that ended in 2000 up to the cutoff: no change, change, not known."""
    found = Counter()
    for year in range(FIRST.year - 1, CUTOFF):
        for (persistence, _, _), n in cases(entities, year, 1).items():
            found[persistence] += n
    return found[1], found[0], found[None]


def count_rows(file, window):
    rows, downloaded = file
    dated = [(r, span(r["start"], r["start_prec"]), span(r["end"], r["end_prec"])) for r in rows]
    if window:
        dated = [(r, start, end) for r, start, end in dated if in_window(start, end)]
    rows = [r for r, _, _ in dated]
    starts, ends = (Counter(PRECISION[r[key]] for r in rows) for key in ("start_prec", "end_prec"))
    return {
        "Rows": len(rows),
        "Entities": len({r["s"] for r in rows}),
        "Exact duplicates": len(rows) - len({tuple(r.values()) for r in rows}),
        "Unknown person or place": sum(not is_known(r["v"]) for r in rows),
        "Unreadable start": sum(start is None for _, start, _ in dated),
        "Unreadable end": sum(end is None and r["end"] is not None for r, _, end in dated),
        "End before start": sum(map(is_invalid, rows)),
        "End after the download day": sum(end is not None and end[0] > downloaded for _, _, end in dated),
        "No end": ends["none"],
        "No end, started before 2000": sum(r["end"] is None and start is not None and start[0] < FIRST
                                           for r, start, _ in dated),
        **{f"Start known to the {name}": starts[name] for name in ("day", "month", "year", "decade", "century")},
        **{f"End known to the {name}": ends[name] for name in ("day", "month", "year", "decade", "century")},
        "First start year": str(min(start[0] for _, start, _ in dated if start).year),
        "Last start year": str(max(start[0] for _, start, _ in dated if start).year),
    }


def by_property(title, count, data):
    """Full-file counts, with the counts for 2000-2025 in brackets."""
    full, recent = ({p: count(d, window) for p, d in data.items()} for window in (False, True))
    table(f"{title}: full files (2000-2025)", ["", *PROPERTIES.values()],
          [[name, *(f"{show_number(full[p][name])} ({show_number(recent[p][name])})" for p in data)]
           for name in next(iter(full.values()))])


def count_histories(entities, window):
    found = Counter()
    for records in entities.values():
        records = [r for r in records if not window or in_window(r.start, r.end)]
        if records:
            found.update({"Histories": 1, **{name: int(present) for name, present in flags(records).items()}})
    return found


def show(rows, s):
    rows = sorted((r for r in rows if r["s"] == s), key=lambda r: r["start"])
    print(f"\n{rows[0]['s_label']} ({s})")
    for r in rows:
        end = f"{r['end'][:10]} ({PRECISION[r['end_prec']]})" if r["end"] else "no end"
        print(f"  {r['v_label'] or 'no label'} ({r['v']}): {r['start'][:10]} ({PRECISION[r['start_prec']]}) to {end}")


def main(folder, details=False):
    files = {p: read(folder, p) for p in PROPERTIES}
    entities = {}
    for p, (rows, downloaded) in files.items():
        records, broken = histories(rows, downloaded)
        # An entity with a row that cannot be placed in time keeps its place in the counts, without records.
        entities[p] = {s: [] if s in broken else records[s] for s in sorted({r["s"] for r in rows})}
    print(f"{sum(len(rows) for rows, _ in files.values()):,} rows in {folder}", end="\n" if details else ". ")
    if not details:
        print("Cutoff holders:", ", ".join(f"{PROPERTIES[p]} {len(eligible(e, CUTOFF)[0]):,}" for p, e in entities.items()))
        return
    by_property("Rows", count_rows, files)
    by_property("Histories", count_histories, entities)

    table("Five-year cases with both outcomes known, by cutoff", ["Cutoff", *PROPERTIES.values(), "All"],
          [[str(year), *(n := [both_known(cases(e, year, 5)) for e in entities.values()]), sum(n)]
           for year in range(2005, 2021)])
    reasons = {p: eligible(e, CUTOFF)[1] for p, e in entities.items()}
    table(f"Who held the position on 31 December {CUTOFF}", ["", *PROPERTIES.values()],
          [[reason, *(reasons[p][reason] for p in PROPERTIES)] for reason in
           ("One holder", "No end recorded", "Several possible holders", "Nobody recorded",
            "Unknown person or coarse date", "A row cannot be placed in time")])
    found = {(p, h): cases(e, CUTOFF, h) for p, e in entities.items() for h in HORIZONS}
    table(f"Cases from 31 December {CUTOFF}",
          ["Property", "Years", "One holder", "Both known", "Stayed", "Changed", "Returned", "Changed, target unknown",
           "of which new holder has no end", "Endpoint only", "Uncertain", "of which left, nobody recorded"],
          [[PROPERTIES[p], str(h), sum(c.values()), both_known(c), total(c, 1, 1), total(c, 0, 0), total(c, 0, 1),
            total(c, 0, None), total(c, 0, None, "No end recorded"), total(c, None, 1),
            total(c, None, None), total(c, None, None, "Nobody recorded")] for (p, h), c in found.items()])
    table(f"One-year intervals that ended in 2000-{CUTOFF}",
          ["Property", "No change", "Change", "Not known",
           "No change, later dates hidden", "Change, later dates hidden"],
          [[PROPERTIES[p], *training(e), *training(without_later_dates(e, date(CUTOFF, 12, 31)))[:2]]
           for p, e in entities.items()])

    pick = random.Random(0)
    for p, (rows, _) in files.items():
        labelled = {r["s"] for r in rows if r["s_label"]}
        several = [s for s, records in entities[p].items() if s in labelled and 3 <= len(records) <= 6]
        back = [s for s, v in eligible(entities[p], CUTOFF)[0].items()
                if s in labelled and len(entities[p][s]) <= 8 and any(
                    outcomes(entities[p][s], v, date(CUTOFF, 12, 31), date(CUTOFF + h, 12, 31)) == (0, 1)
                    for h in HORIZONS)]
        print(f"\n## {PROPERTIES[p]}: one random history with 3-6 records, then up to two returns in short histories")
        for s in [pick.choice(several), *pick.sample(back, min(2, len(back)))]:
            show(rows, s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(**arguments())
