"""Independent panels for phase 3. One decision per observed year.
No access to processed benchmark test files. Values are local integer IDs.
"""
import json
import random
from dataclasses import dataclass
from datetime import date

import numpy as np

YEARS = 30
RATES = (0., .005, .01, .02, .13, .33)
DENSITIES = (.25, .85)
TRAIN_SEED = 73121
EVAL_SEED = 91023
CALIBRATION_SEED = 51371
REPLICATION_SEED = 26703
SCENARIOS = ("base", "correlated", "copies", "returns", "noisy_prior", "reversed",
             "no_provenance", "one_report", "shared_error", "replication")


@dataclass
class Panel:
    rate: np.ndarray
    truth: np.ndarray
    observed: np.ndarray
    claim: np.ndarray
    earlier: np.ndarray
    provenance: np.ndarray  # 0 absent, 1 distinct, 2 copy, 3 unknown
    entity: np.ndarray
    group: np.ndarray
    first_year: np.ndarray | None = None


def population(train=False):
    # Independent entities per density. Keep rare events numerous even at 0.5%.
    groups = [(m, q, (6000 if train else 12000) if 0 < m <= .02 else (2000 if train else 3000))
              for m in RATES for q in DENSITIES]
    return np.concatenate([np.tile([m, q], (n, 1)) for m, q, n in groups]).T


def reports(rng, truth, observed, rate, error, copy, scenario, entity, group):
    n = len(rate)
    claim, earlier, origin = [np.zeros_like(truth) for _ in range(3)]
    previous = np.zeros(n, dtype=int)
    for t in range(1, len(truth)):
        changed = truth[t] != truth[t-1]
        previous = np.where(changed, truth[t-1], previous)
        a, b, c, d, e, f = rng.random((6, n))
        # Distinct wrong values for independent fabrications. Two reporters
        # can still agree on a stale value. A copy inherits the original error.
        def report(wrong, stale, invented):
            return np.where(wrong < error, np.where((previous > 0) & (stale < .5),
                                                    previous, invented), truth[t])
        first = report(a, b, YEARS + 2*t + 1)
        second = report(c, d, YEARS + 2*t + 2)
        if scenario == "shared_error":
            # Half of nominally distinct follow-ups share any first error.
            second = np.where((first != truth[t]) & (c < .5), first, second)
        exists = e < .65
        copied = exists & (f < copy)
        claim[t] = np.where(copied, first, second)
        earlier[t] = np.where(exists, first, 0)
        origin[t] = np.where(exists, np.where(copied, 2, 1), 0)
    if scenario == "no_provenance":
        origin[origin > 0] = 3
    if scenario == "one_report":
        origin.fill(0)
        earlier.fill(0)
    return Panel(rate, truth, observed, claim, earlier, origin, entity, group)


def simulate(seed, train=False, scenario="base"):
    if scenario not in SCENARIOS:
        raise ValueError(scenario)
    m, density = population(train)
    n = len(m)
    rng = np.random.default_rng(seed)
    # Common random numbers across evaluation stresses, never across splits.
    rate = m * rng.choice([.5, 1.5], n)
    observed = rng.random((YEARS+1, n)) < density
    observed[0] = False
    truth = np.ones(observed.shape, dtype=np.int16)
    previous = np.zeros(n, dtype=int)
    returns = .6 if scenario == "returns" else .12
    for t in range(1, YEARS+1):
        u, v = rng.random((2, n))
        transition = u < rate
        next_value = np.where((previous > 0) & (v < returns), previous, t+1)
        truth[t] = np.where(transition, next_value, truth[t-1])
        previous = np.where(transition, truth[t-1], previous)
    noise = rng.normal(0, 1.5, n)
    estimate = m.copy()
    if scenario == "noisy_prior":
        estimate = np.clip((m + .001)*np.exp(noise) - .001, 0, .95)
    if scenario == "reversed":
        estimate = np.interp(m, RATES, RATES[::-1])
    error = .02 + .5 * rate if scenario == "correlated" else .08
    copy = .9 if scenario == "copies" else .3
    return reports(rng, truth, observed, estimate, error, copy, scenario,
                   np.arange(n, dtype=int) + seed * 1000000, np.column_stack([m, density]))


def raw_pool():
    """Reproduce the v2 sampler from raw inputs to exclude selected subjects
    across all relations. Exclude the entire birthplace candidate pool too.
    Never load the test split or generate any test artifacts.
    """
    import build_wikidata_stream as b
    from probe_mutability_dev import ESTIMATES
    rng = random.Random(b.SEED)
    exclude = set(json.loads((b.RAW / "P19_people.json").read_text("utf8"))["people"])
    pool = []
    for rel in b.RELATIONS:
        raw = json.loads((b.RAW / f"{rel}.json").read_text("utf8"))
        rows = raw["rows"]
        if "labelled_subjects" in raw:
            ids = set(raw["labelled_subjects"])
            rows = [r for r in rows if r["s"] in ids]
        facts, _ = b.clean(rows)
        facts = {s: f for s, f in facts.items() if b.in_window(f)}
        values = sorted({(p["v"], p["v_label"]) for f in facts.values() for p in f["periods"]})
        order = sorted(facts)
        rng.shuffle(order)
        changing = [s for s in order if len(b.in_window(facts[s])) > 1]
        stable = [s for s in order if len(b.in_window(facts[s])) == 1]
        for parity in (0, 1):
            mine = set(changing[parity::2]) | set(stable[parity::2])
            total = 0
            for s in order:
                if total >= b.TARGET_CLAIMS * (1 - b.CONTROL_SHARE) / len(b.RELATIONS):
                    break
                if s in mine:
                    count = len(b.claims_for_fact(facts[s], rel, values, rng))
                    if count:
                        exclude.add(s)
                        total += count
        for s, fact in facts.items():
            # Only adjacent known July snapshots; never fill unknown years.
            run, runs = [], []
            for year in range(2000, 2026):
                v = b.truth_at(fact, date(year, 7, 1))
                if v is None:
                    runs.append(run)
                    run = []
                else:
                    run.append((year, v))
            history = max(runs + [run], key=len)
            if len(history) >= 2:
                pool.append((s, rel, ESTIMATES[rel], history))
    return [p for p in pool if p[0] not in exclude]


def wikidata():
    rows = raw_pool()
    truth = np.ones((26, len(rows)), dtype=np.int16)
    observed = np.zeros_like(truth, dtype=bool)
    for i, (_, _, _, values) in enumerate(rows):
        ids = {}
        truth[:len(values), i] = [ids.setdefault(v, len(ids)+1) for _, v in values]
        observed[1:len(values), i] = True
    panel = reports(np.random.default_rng(411), truth, observed,
                    np.array([r[2] for r in rows]), .08, .3, "wikidata",
                    np.array([int(r[0][1:]) for r in rows]), np.array([r[1] for r in rows]))
    panel.first_year = np.array([r[3][0][0] for r in rows])
    return panel
