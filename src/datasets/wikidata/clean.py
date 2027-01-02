"""Write cleaned timelines. Every raw row is kept by reference or excluded with a reason."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple

from .data import arguments, PROPERTIES, Record, is_known, place, read
from .explore import CUTOFF, HANDOVER, HORIZONS, both_known, cases, eligible, overlap, same_start
from src.formatting import table

OUT = Path("outputs/mutability")
STUDIED = [p for p in PROPERTIES if p != "P36"]  # one capital has certain coverage at the cutoff
FLAGS = ("unknown holder", "coarse date", "gap before", "possible gap before", "competing holder",
         "possible competing holder", "short overlap", "order unclear")


class Tenure(NamedTuple):
    record: Record
    end_state: str
    rows: list  # positions in the raw file, counted from 1


def clean(rows, downloaded):
    """Tenures per entity, and the excluded rows as {position: (entity, reason)}."""
    found, broken = defaultdict(dict), defaultdict(dict)
    for position, row in enumerate(rows, 1):
        record, state = place(row, downloaded)
        if record is None:
            broken[row["s"]][position] = state
        dates = tuple(row[name] for name in ("v", "start", "start_prec", "end", "end_prec"))
        found[row["s"]].setdefault(dates, Tenure(record, state, [])).rows.append(position)
    excluded = {position: (s, broken[s].get(position, "another row of this history cannot be placed"))
                for s in broken for tenure in found.pop(s).values() for position in tenure.rows}
    return {s: join(in_order(tenures.values())) for s, tenures in found.items()}, excluded


def in_order(tenures):
    return sorted(tenures, key=lambda t: (t.record.start, t.record.value, t.record.end or (), t.rows))


def join(tenures):
    """Join consecutive terms of one person when no day between them can be missing."""
    joined, latest = [], {}
    for tenure in tenures:
        value, start, end = tenure.record
        last = latest.get(value)
        if last is not None and continues(joined[last].record, tenure.record, tenures):
            before = joined[last]
            whole = Record(value, tuple(map(min, before.record.start, start)), tuple(map(max, before.record.end, end)))
            joined[last] = Tenure(whole, "recorded", sorted(before.rows + tenure.rows))
        else:
            latest[value] = len(joined)
            joined.append(tenure)
    return in_order(joined)


def continues(first, second, tenures):
    """Both ends are recorded, the terms certainly meet, and nobody else can have started in between."""
    return (is_known(first.value) and first.end is not None and second.end is not None
            and second.start[1] <= first.end[0] + timedelta(1)
            and not any(r.value != first.value and r.start[1] >= first.start[0] and r.start[0] <= second.start[1]
                        for r, *_ in tenures))


def may_compete(a, b):
    """Overlapping date ranges may hide concurrent holders."""
    if a.end and b.end:
        return overlap(a, b) <= 0 and max(a.start[0], b.start[0]) < min(a.end[1], b.end[1])
    return any(x.end is None and (y.end is None or (y.end[0] - x.start[1]).days > HANDOVER)
               for x, y in ((a, b), (b, a)))


def gap(earlier, start):
    """Whether nobody is recorded just before a start: "gap before", "possible gap before" or None."""
    ends = [r.end for r in earlier if r.end]
    if not earlier or any(start[1] <= end[0] + timedelta(1) for end in ends):
        return None
    if len(ends) == len(earlier) and all(start[0] > end[1] + timedelta(1) for end in ends):
        return "gap before"
    return "possible gap before"


def flags(records, i):
    """What is uncertain about one record of a history in time order."""
    record = records[i]
    others = [r for r in records if r.value != record.value]
    present = {
        "unknown holder": not is_known(record.value),
        "coarse date": any(dates and (dates[1] - dates[0]).days > 366 for dates in record[1:]),
        "competing holder": any(overlap(record, r) > HANDOVER for r in others),
        "possible competing holder": any(may_compete(record, r) for r in others),
        "short overlap": any(0 < overlap(record, r) <= HANDOVER for r in others),
        "order unclear": any(same_start(record, r) for r in others),
        gap(records[:i], record.start): True,
    }
    return [name for name in FLAGS if present.get(name)]


def write(kept, excluded):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "timelines.csv", "w", newline="") as t, open(OUT / "exclusions.csv", "w", newline="") as e:
        timelines, exclusions = csv.writer(t), csv.writer(e)
        timelines.writerow(("property", "entity", "value", "start_earliest", "start_latest",
                            "end_earliest", "end_latest", "end_state", "flags", "rows"))
        exclusions.writerow(("row", "property", "entity", "reason"))
        for p in kept:
            for s, tenures in sorted(kept[p].items()):
                records = [tenure.record for tenure in tenures]
                for i, (record, state, rows) in enumerate(tenures):
                    timelines.writerow((p, s, record.value, *record.start, *(record.end or ("", "")), state,
                                        "; ".join(flags(records, i)), " ".join(f"{p}:{n}" for n in rows)))
        for p in excluded:
            exclusions.writerows((f"{p}:{n}", p, *excluded[p][n]) for n in sorted(excluded[p]))


def lines(name):
    with open(OUT / f"{name}.csv", newline="") as file:
        return list(csv.DictReader(file))


def load():
    """Cleaned records per property and entity, and the lines of both files."""
    timelines, exclusions = lines("timelines"), lines("exclusions")
    records = {p: defaultdict(list) for p in STUDIED}
    for line in timelines:
        start, end = (tuple(date.fromisoformat(line[f"{side}_{edge}"]) for edge in ("earliest", "latest"))
                      if line[f"{side}_earliest"] else None for side in ("start", "end"))
        records[line["property"]][line["entity"]].append(Record(line["value"], start, end))
    return records, timelines, exclusions


def report(files, before, details):
    """Read the written files back, and compare them with the raw rows and the audit."""
    records, timelines, exclusions = load()
    kept = Counter(ref for line in timelines for ref in line["rows"].split())
    out = Counter(line["row"] for line in exclusions)
    expected = {f"{p}:{n}" for p, (rows, _) in files.items() for n in range(1, len(rows) + 1)}

    if set(kept + out) != expected or any(n != 1 for n in (kept + out).values()):
        raise ValueError("Every raw row must occur exactly once in timelines or exclusions")

    print(f"{len(expected):,} rows verified, {len(timelines):,} cleaned records, {len(out):,} exclusions.")
    if not details:
        return

    def count(file, **wanted):
        return Counter(line["property"] for line in file if all(line[k] == v for k, v in wanted.items()))

    names = ["", *(PROPERTIES[p] for p in STUDIED)]
    references = Counter(ref.split(":")[0] for ref in kept)
    steps = {
        "Raw rows": {p: len(rows) for p, (rows, _) in files.items()},
        "Rows in histories set aside": count(exclusions),
        "Exact duplicates merged": {p: references[p] - before[p] for p in STUDIED},
        "Records": before,
        "Records joined to an earlier one": {p: before[p] - count(timelines)[p] for p in STUDIED},
        "Cleaned records": count(timelines),
        "Entities before": {p: len({r["s"] for r in rows}) for p, (rows, _) in files.items()},
        "Entities set aside": {p: len({x["entity"] for x in exclusions if x["property"] == p}) for p in STUDIED},
        "Entities after": {p: len(records[p]) for p in STUDIED},
    }
    table("Steps", names, [[name, *(n[p] for p in STUDIED)] for name, n in steps.items()])
    for reason, n in Counter(line["reason"] for line in exclusions).most_common():
        print(f"excluded, {reason}: {n:,}")
    table("Ends of the cleaned records", names, [[state, *(count(timelines, end_state=state)[p] for p in STUDIED)]
                                                 for state in ("recorded", "missing", "unreadable", "after download")])
    flagged = {name: Counter(x["property"] for x in timelines if name in x["flags"].split("; ")) for name in FLAGS}
    flagged["no flag"] = count(timelines, flags="")
    table("Flagged records", names, [[name, *(n[p] for p in STUDIED)] for name, n in flagged.items()])
    table(f"Recheck from 31 December {CUTOFF}", names,
          [["One holder", *(len(eligible(records[p], CUTOFF)[0]) for p in STUDIED)],
           *([f"Both outcomes known after {h}", *(both_known(cases(records[p], CUTOFF, h)) for p in STUDIED)]
             for h in HORIZONS)])


def main(folder, details=False):
    files = {p: read(folder, p) for p in PROPERTIES}
    kept, excluded, before = {}, {}, {}
    for p, (rows, downloaded) in files.items():
        if p in STUDIED:
            kept[p], excluded[p] = clean(rows, downloaded)
            if not details:
                continue
            left = [r for n, r in enumerate(rows, 1) if n not in excluded[p]]
            before[p] = len({(r["s"], r["v"], r["start"], r["start_prec"], r["end"], r["end_prec"]) for r in left})
        else:
            excluded[p] = {n: (r["s"], "property not studied") for n, r in enumerate(rows, 1)}
    write(kept, excluded)
    report(files, before, details)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(**arguments())
