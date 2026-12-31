"""Small authored examples, separate from the frozen dataset."""
from dataclasses import replace
from ..schemas import (
    Observation,
    Disclosure,
    missing_fields,
    render,
    validate_observations,
)


def at(day=1, hour=0):
    return f"2000-01-{day:02d}T{hour:02d}:00:00Z"


def report(n, value="A", day=1, hour=0, source="initial", origin="O", **kwargs):
    time = at(day, hour)
    row = Observation(
        "1.0",
        f"R{n}",
        f"D{n}",
        "Example",
        "P169",
        "Example|P169",
        value,
        "current",
        source,
        origin,
        None,
        None,
        time,
        time,
        None,
        None,
        "day",
        False,
        [],
        [],
        time,
        time,
        n,
        "",
    )
    row = replace(row, **kwargs)
    return replace(row, missing=missing_fields(row), text=render(row))


def cases():
    root = report(1)
    copy = report(2, source="syndicate", copied_from="R1")
    withdrawal = report(3, day=2, assertion="retraction", corrects="R1")
    future = report(1, "B", assertion="future", valid_from=at(1, 12))
    return {
        "I01_expiry": [report(1, valid_from=at(), valid_to=at(1, 12))],
        "I01_activation": [future],
        "I01_multiple": [
            report(1, "B", assertion="future", valid_from=at(1, 12), valid_to=at(1, 16))
        ],
        "I01_simultaneous": [
            report(1, valid_to=at(1, 12)),
            report(2, "B", hour=12, origin="O2"),
        ],
        "I01_cancel": [
            future,
            report(2, "B", hour=6, assertion="retraction", corrects="R1"),
        ],
        "I02_root": [root, copy, withdrawal],
        "I02_chain": [
            root,
            copy,
            report(3, source="third", copied_from="R2"),
            replace(withdrawal, sequence=4, observation_id="R4", document_id="D4"),
        ],
        "I02_copy": [
            root,
            copy,
            report(3, day=2, assertion="retraction", corrects="R2"),
        ],
        "I02_independent": [root, copy, withdrawal, report(4, day=3, origin="O2")],
        "I02_late": [
            root,
            report(2, origin=None, source="syndicate"),
            withdrawal,
            Disclosure("1.0", "L1", "R2", at(3), "O", "R1", at()),
        ],
        "I02_correction": [
            root,
            copy,
            report(3, "B", day=2, assertion="correction", corrects="R1"),
            report(4, "B", day=3, assertion="retraction", corrects="R3"),
        ],
        "I03_distinct": [
            root,
            report(2, day=2),
            report(3, "B", day=3, origin="O2", source="second"),
        ],
        "I03_unknown": [root, report(2, origin=None, source="syndicate")],
        "I04_gap": [report(1, valid_to=at(2)), report(2, "B", day=3, origin="O2")],
        "I06_learning": [
            report(1, learned_at=at(3)),
            report(
                2, "B", day=4, assertion="correction", corrects="R1", learned_at=at(5)
            ),
        ],
    }


def world(case):
    """Evaluator-only reference for authored diagnostics."""
    start = at()
    end = at(7)
    changes = {
        "I01_activation": [(start, "A"), (at(1, 12), "B")],
        "I01_multiple": [(start, "A"), (at(1, 12), "B"), (at(1, 16), "A")],
        "I01_simultaneous": [(start, "A"), (at(1, 12), "B")],
        "I02_correction": [(start, "B")],
        "I04_gap": [(start, "A"), (at(2), "B")],
        "I06_learning": [(start, "A"), (at(2), "B")],
    }
    times = changes.get(case, [(start, "A")])
    periods = [
        dict(
            start=t,
            end=times[i + 1][0] if i + 1 < len(times) else end,
            value=v,
            episode=str(i),
            transition=str(i) if i else None,
        )
        for i, (t, v) in enumerate(times)
    ]
    rows = [o for o in cases()[case] if type(o) is Observation]
    validate_observations(rows)
    labels = []
    for o in rows:
        p = next(p for p in periods if p["start"] <= o.arrival_at < p["end"])
        labels.append(
            dict(
                observation_id=o.observation_id,
                episode=p["episode"],
                truth_arrival=p["value"],
                incorrect=False,
                outdated=False,
                correction=False,
            )
        )
    transitions = [
        dict(
            id=p["transition"],
            at=p["start"],
            destination=p["value"],
            silent=False,
            first_report=None,
        )
        for p in periods[1:]
    ]
    return dict(
        slot=rows[0].slot,
        history_id=case,
        periods=periods,
        labels=labels,
        initial_error=False,
        panel="fixture",
        family=case,
        regime=None,
        outcome=None,
        parameters={},
        transitions=transitions,
    )
