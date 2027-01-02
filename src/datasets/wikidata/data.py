"""Read the raw Wikidata rows and their dates. Changes nothing."""
import argparse
import json
import re
from calendar import monthrange
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import NamedTuple
from zipfile import ZipFile

RAW = Path("data/raw/wikidata-2026-12-14.zip")
PROPERTIES = {"P169": "CEO", "P286": "Head coach", "P35": "Head of state",
              "P36": "Capital", "P488": "Chairperson", "P6": "Head of government"}
DATE = re.compile(r"(\d{4})-(\d\d)-(\d\d)T")


class Record(NamedTuple):
    """Each date is the first and last day it can mean. No usable end is None."""
    value: str
    start: tuple
    end: tuple | None


def read(folder, p):
    """All rows of one property, and the day they were downloaded."""
    source = Path(folder)
    if source.suffix == ".zip":
        with ZipFile(source) as snapshot:
            file = json.loads(snapshot.read(f"{p}.json"))
    else:
        file = json.loads((source / f"{p}.json").read_bytes())
    return file["rows"], date.fromisoformat(file["retrieved"][:10])


def span(text, precision):
    """First and last day a date can mean, or None if it is missing or unreadable."""
    found = DATE.match(text or "")
    if not found or found[1] == "0000":
        return None
    year, month, day = map(int, found.groups())
    if precision == 11:
        return date(year, month, day), date(year, month, day)
    if precision == 10:
        return date(year, month, 1), date(year, month, monthrange(year, month)[1])
    if precision == 9:
        return date(year, 1, 1), date(year, 12, 31)
    if precision == 8:  # 2010-2019
        first = year // 10 * 10
        return date(max(first, 1), 1, 1), date(first + 9, 12, 31)
    if precision == 7:  # 1801-1900
        first = (year - 1) // 100 * 100 + 1
        return date(first, 1, 1), date(first + 99, 12, 31)
    raise ValueError(f"unexpected precision {precision}")


def is_known(value):
    """Wikidata's "unknown value" has no Q number."""
    return re.fullmatch(r"Q\d+", value) is not None


def is_invalid(row):
    """The end is before the start, whatever the missing month or day is."""
    start, end = span(row["start"], row["start_prec"]), span(row["end"], row["end_prec"])
    return start is not None and end is not None and end[1] < start[0]


def place(row, downloaded):
    """The record in a row and the state of its end, or None and why the row cannot be placed in time."""
    start, end = span(row["start"], row["start_prec"]), span(row["end"], row["end_prec"])
    if start is None:
        return None, "start cannot be placed"
    if is_invalid(row):
        return None, "end before start"
    if row["end"] is None:
        return Record(row["v"], start, None), "missing"
    if end is None:
        return Record(row["v"], start, None), "unreadable"
    if end[0] > downloaded:  # a planned end, not a recorded one
        return Record(row["v"], start, None), "after download"
    return Record(row["v"], start, end), "recorded"


def histories(rows, downloaded):
    """Records per entity without exact duplicates, and the entities with a row that cannot be placed in time."""
    records, broken = defaultdict(set), set()
    for row in rows:
        record, _ = place(row, downloaded)
        if record is None:
            broken.add(row["s"])
        else:
            records[row["s"]].add(record)
    return {s: sorted(found, key=lambda r: (r.start, r.value, r.end or ())) for s, found in records.items()}, broken


def arguments(snapshot=True):
    parser = argparse.ArgumentParser()
    if snapshot:
        parser.add_argument("folder", nargs="?", default=RAW, help="Wikidata snapshot directory")
    parser.add_argument("--details", action="store_true", help="Show the full audit tables")
    return vars(parser.parse_args())
