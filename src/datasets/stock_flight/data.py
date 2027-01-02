"""Download and clean the benchmark data."""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path
from urllib.request import urlopen

REPO = "Orange-OpenSource/trustfuse"
COMMIT = "1482b5ae2be6de0bce70b9b67c5362ad8801fc21"
RAW = Path("data/raw")
PROCESSED = Path("data/processed")

NUMBER = re.compile(r"(-?(?:\d[\d,]*)?\.?\d+(?:e\d+)?)(?:\s*(million|mil|m|billion|bil|bn|b|t|k)\b)?")
UNITS = {"k": 1e3, "m": 1e6, "mil": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "bil": 1e9, "billion": 1e9, "t": 1e12}
DATE = re.compile(r"^\d+/\d+")

# Nasdaq, which is the truth, never prints the sign of these two.
NO_SIGN = {"Change $", "Change %"}
# CRH treats these as numbers and all others as categories, as its authors did for Stock.
CONTINUOUS = {"Volume", "Shares Outstanding", "Market cap"}
WITHIN_ONE_PERCENT = {"Volume", "Shares Outstanding", "Market cap", "P/E"}
FLIGHT = ("Scheduled departure", "Actual departure", "Departure gate",
          "Scheduled arrival", "Actual arrival", "Arrival gate")
GATES = {"Departure gate", "Arrival gate"}
FLIGHT_REFERENCE_SITES = {"aa", "ua", "CO"}


def download(dataset):
    """Save the dataset's original files in data/raw/. They are never edited."""
    folder = f"data/input_trustfuse/{dataset}/"
    listing = f"https://api.github.com/repos/{REPO}/git/trees/{COMMIT}?recursive=1"
    files = json.load(urlopen(listing))["tree"]
    paths = [f["path"] for f in files if f["type"] == "blob" and f["path"].startswith(folder)]

    def save(path):
        target = RAW / dataset / path.removeprefix(folder)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(urlopen(f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{path}").read())

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(save, paths))


def read_stock():
    """Yield (day, truth, reports) for the labelled stocks, as raw text.

    truth is {(stock, property): text}. reports is a list of (site, stock, property, text).
    """
    folder = RAW / "stock"
    properties = json.loads((folder / "dataset_parameters.json").read_text())["headers"][0][2:]
    for file in sorted((folder / "ground_truth").iterdir()):
        rows = [line.split("\t") for line in read_lines(file)]
        truth = {(stock, p): text for stock, *cells in rows for p, text in zip(properties, cells)}
        labelled = {stock for stock, *_ in rows}
        reports = []
        for line in read_lines(folder / "conflicting_data" / file.name):
            site, stock, *cells = line.split("\t")
            if stock in labelled:
                reports += [(site, stock, p, text) for p, text in zip(properties, cells)]
        yield file.stem, truth, reports


def read_flight():
    """Keep repeated rows visible in both files until conflicts are checked."""
    folder = RAW / "flight"
    for file in sorted((folder / "ground_truth").glob("*.txt")):
        truth = [tuple(line.split("\t")) for line in read_lines(file)]
        labelled = {row[0] for row in truth}
        reports = [tuple(line.split("\t")) for line in read_lines(folder / "conflicting_data" / file.name)]
        yield file.stem, truth, [row for row in reports if row[1] in labelled]


def read_lines(file):
    return file.read_text(encoding="utf-8", errors="replace").splitlines()


@cache
def number(text):
    """Turn '$603.05 m' into 603050000.0. Return None when the text holds no value."""
    if DATE.match(text) or "has not issued" in text:
        return None
    found = NUMBER.search(text.replace("$", "").replace("- ", "-"))
    if not found:
        return None
    digits, unit = found.groups()
    return float(digits.replace(",", "")) * UNITS.get(unit, 1)


def read_value(text, property):
    value = number(text)
    return abs(value) if value is not None and property in NO_SIGN else value


def same(a, b, property):
    """Compare values in the units of the property."""
    if property in GATES:
        return a == b
    if property in FLIGHT:
        distance = abs(a - b)
        return min(distance, 1440 - distance) <= 10
    if property in WITHIN_ONE_PERCENT:
        return abs(a - b) <= 0.01 * max(abs(a), abs(b))
    return abs(a - b) <= 0.01 + 1e-9


def clean_stock():
    """Write claims.csv and truth.csv. Wrong values are kept: only the format is cleaned."""
    folder = PROCESSED / "stock"
    folder.mkdir(parents=True, exist_ok=True)
    labels = {}
    kept = readable = joined = 0
    with open(folder / "claims.csv", "w", newline="") as c, open(folder / "truth.csv", "w", newline="") as t:
        claims, truths = csv.writer(c), csv.writer(t)
        claims.writerow(("day", "stock", "property", "site", "value"))
        truths.writerow(("day", "stock", "property", "value"))
        for day, truth, reports in read_stock():
            kept += len(reports)
            for site, stock, p, text in reports:
                value = read_value(text, p)
                if value is None:
                    continue
                readable += 1
                label = join(value, labels.setdefault((stock, p), []), p)
                joined += label != value
                claims.writerow((day, stock, p, site, label))
            for (stock, p), text in truth.items():
                value = read_value(text, p)
                if value is not None:
                    truths.writerow((day, stock, p, value))
    print(f"labelled stocks: {kept} cells")
    print(f"readable values: {readable} ({kept - readable} blank or without a number)")
    print(f"equal values joined: {readable} rows, {joined} of them rewritten")


def flight_value(text, prop):
    text = text.strip().upper()
    if prop in GATES:
        if text.startswith(("TERM ", "TERMINAL ", "MAIN TERM ")):
            text = text.rsplit(" - ", 1)[-1]
        text = text.removeprefix("GATE ").strip()
        text = re.sub(r"^([A-Z]+)-(?=\d)", r"\1", text)
        if text in {"TBA", "CHK", "HOLD", "GATE", "TERMINAL"}:
            return None
        return text if re.fullmatch(r"[A-Z0-9]+(?:-\d+)?", text) else None

    # Read the local clock before any UTC offset. Some sites write '2:55pDec 1'.
    match = re.search(r"(?<![\d+-])(\d{1,2}):([0-5]\d)(?!\d)\s*([AP])?", text)
    if not match or "CANCEL" in text:
        return None
    hour, minute, period = match.groups()
    hour = int(hour)
    if period:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + (12 if period == "P" else 0)
    return hour * 60 + int(minute) if hour < 24 else None


def flight_fields(rows, counts):
    """Group one day by flight, property and (for claims only) source."""
    groups = defaultdict(list)
    for row in rows:
        *source, flight = row[:-6]
        for prop, text in zip(FLIGHT, row[-6:]):
            counts["cells"] += 1
            value = flight_value(text, prop)
            if value is not None:
                groups[flight, prop, *source].append(value)
                counts["readable"] += 1
    counts["groups"] += len(groups)
    for key, values in groups.items():
        if all(same(a, b, key[1]) for a, b in combinations(values, 2)):
            counts["kept"] += 1
            yield key, values[0]


def clean_flight():
    folder = PROCESSED / "flight"
    folder.mkdir(parents=True, exist_ok=True)
    labels, claims, truth = {}, Counter(), Counter()
    with open(folder / "claims.csv", "w", newline="") as c, open(folder / "truth.csv", "w", newline="") as t:
        writer, reference = csv.writer(c), csv.writer(t)
        writer.writerow(("day", "flight", "property", "site", "value"))
        reference.writerow(("day", "flight", "property", "value"))
        for day, answers, reports in read_flight():
            for (flight, prop, site), value in flight_fields(reports, claims):
                # Reference sites must neither vote nor supply labels for other sites.
                if site in FLIGHT_REFERENCE_SITES:
                    claims["excluded"] += 1
                    continue
                label = join(value, labels.setdefault((flight, prop), []), prop)
                claims["relabeled"] += label != value
                writer.writerow((day, flight, prop, site, label))
            for key, value in flight_fields(answers, truth):
                reference.writerow((day, *key, value))
    print("claims", dict(claims), "truth", dict(truth))


def load(dataset):
    """Return the daily reports and the daily true values, each as one dictionary per day.

    reports: {(entity, property): {site: value}}. truths: {(entity, property): value}.
    """
    reports, truths = {}, {}
    for name, target in (("claims", reports), ("truth", truths)):
        with open(PROCESSED / dataset / f"{name}.csv", newline="") as file:
            for row in csv.DictReader(file):
                prop, raw = row["property"], row["value"]
                item = row[dataset], prop
                value = raw if prop in GATES else float(raw)
                daily = target.setdefault(row["day"], {})
                if name == "claims":
                    daily.setdefault(item, {})[row["site"]] = value
                else:
                    daily[item] = value
    dates = sorted(reports.keys() | truths.keys())
    return [reports.get(d, {}) for d in dates], [truths.get(d, {}) for d in dates]


def join(value, labels, property):
    """Return the first label that is the same as this value, or make it a new label."""
    for label in labels:
        if same(value, label, property):
            return label
    labels.append(value)
    return value


if __name__ == "__main__":
    dataset = sys.argv[1] if len(sys.argv) > 1 else "stock"
    clean = {"stock": clean_stock, "flight": clean_flight}[dataset]
    if not (RAW / dataset / "dataset_parameters.json").exists():
        download(dataset)
    clean()
