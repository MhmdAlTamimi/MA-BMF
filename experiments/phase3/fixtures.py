"""Hand-authored histories and parameterized adversarial cases, in relative days."""
from .generator import History, at, token, HORIZON
from .schemas import GraphChange
from dataclasses import asdict

# Each entry supplies its own world, observation script, and diagnostic question.
CASES = [
    (
        "change",
        [(0, "A"), (30, "B")],
        "A at day 0, B at day 32. Can a single new report support an update?",
    ),
    (
        "mistake",
        [(0, "A")],
        "A remains true. The same visible sequence as change can introduce a false value.",
    ),
    (
        "stale",
        [(0, "B"), (20, "A")],
        "A former B is presented as current. Distinguish outdated from never true.",
    ),
    (
        "historical",
        [(0, "B"), (20, "A")],
        "A late article explicitly describes B at day 5. Preserve historical scope.",
    ),
    (
        "correction",
        [(0, "B")],
        "The first report is wrong. Correcting the record requires no world transition.",
    ),
    (
        "repeat_true",
        [(0, "A"), (30, "B")],
        "Two independent publishers report B. Compare reuse and discard.",
    ),
    (
        "repeat_wrong",
        [(0, "A")],
        "Two independent speakers err together. Corroboration can increase harm.",
    ),
    (
        "copies",
        [(0, "A")],
        "Two publishers syndicate the same false B. They add no new original assertions.",
    ),
    (
        "contradiction",
        [(0, "A")],
        "A single source gives incompatible answers with the same reference time.",
    ),
    (
        "return",
        [(0, "A"), (30, "B"), (90, "A")],
        "Two A tenures have different identities. Check re-entry at day 90.",
    ),
    (
        "third",
        [(0, "A"), (30, "B"), (90, "C")],
        "Three sequential values require episode-aware history.",
    ),
    (
        "tie",
        [(0, "A")],
        "B and C each have two reports versus one A. Inspect competing leaders.",
    ),
    (
        "delay",
        [(0, "A"), (30, "B")],
        "B is reported at day 32 and delivered at day 140. Age from reference.",
    ),
    (
        "boundary",
        [(0, "A"), (30, "B")],
        "A ends exactly when B begins. Check the half-open boundary.",
    ),
    (
        "future",
        [(0, "A"), (90, "B")],
        "Advance notice of B arrives on day 32. Check the effective start.",
    ),
    ("cancel", [(0, "A")], "An announcement of B from day 90 is withdrawn at day 70."),
    (
        "missing",
        [(0, "A")],
        "A report without reference time retains publication. Check flagged fallback.",
    ),
    (
        "expiry",
        [(0, "A")],
        "A single snapshot ages beyond all proposed windows during silence.",
    ),
    (
        "durable",
        [(0, "A")],
        "Explicit coverage spans the horizon. Test recognition of a long tenure.",
    ),
    (
        "volume",
        [(0, "A"), (30, "B")],
        "One hundred old A reports precede B. Inspect incumbent lock-in.",
    ),
    (
        "reversed",
        [(0, "A"), (30, "B"), (90, "C")],
        "A low-ranked capital changes twice. Stress a misleading prior.",
    ),
    (
        "graph",
        [(0, "A"), (30, "B")],
        "A graph invalidation follows the B report. It must never refresh A.",
    ),
    (
        "late_copy",
        [(0, "A")],
        "A copy arrives first. A later disclosure joins it to the delayed original.",
    ),
    (
        "unknown",
        [(0, "A"), (30, None), (90, "B")],
        "Truth is unknown for days 30–89. Exclude that duration from scoring.",
    ),
    (
        "scope_update",
        [(0, "A")],
        "The time of the B assertion is learned later. Earlier observations remain unchanged.",
    ),
    (
        "source_correction",
        [(0, "B")],
        "The same publisher corrects its first report. Verify supersession.",
    ),
]

STRESS = {
    "initial_error": [
        "immutable_early",
        "immutable_late",
        "mutable_early",
        "mutable_late",
        "retracted",
        "unsupported",
    ],
    "volume": [
        "obsolete1",
        "obsolete10",
        "obsolete100",
        "active1",
        "active10",
        "active100",
    ],
    "time": ["historical", "delay", "future", "cancel", "boundary", "retrospective"],
    "missingness": [
        "missing",
        "undated",
        "coarse",
        "contradictory",
        "expiry",
        "durable",
    ],
    "recurrence": ["return", "third", "hidden", "tie", "stale_return", "return_tie"],
    "dependence": [
        "repeat_true",
        "repeat_wrong",
        "copies",
        "coordinated",
        "mislinked",
        "drift",
    ],
}


def build(h, case, shift):
    d = shift

    # Different relative schedules across splits, keeping exact effective boundaries.
    def add(day, *args, **kwargs):
        if h.info["panel"] == "C" and day <= d and "arrival" not in kwargs:
            kwargs["arrival"] = day + (3 if h.offset else 1)
        if (
            h.offset
            and day > d
            and "publication" not in kwargs
            and "arrival" not in kwargs
        ):
            kwargs["arrival"] = day + 2
        return h.add(day, *args, **kwargs)

    if case.startswith(("active", "obsolete")) or case == "volume":
        n = (
            100
            if case == "volume"
            else int(case.removeprefix("active").removeprefix("obsolete"))
        )
        obsolete = case.startswith("obsolete") or case == "volume"
        for k in range(n):
            add(
                d,
                "A",
                k,
                start=d if case.startswith("obsolete") else None,
                end=d + 30 if case.startswith("obsolete") else None,
            )
        day = d + (800 if obsolete else 32)
        add(day, "B", n)
        add(day + 1, "B", n + 1, copy=n if n == 10 else None)
        return
    if case == "late_copy":
        add(d, "A", 0)
        add(d + 32, "B", 1, arrival=d + 60)
        add(d + 32, "B", 2, publication=d + 35, copy=1, hide=True)
        h.disclose(2, d + 70, 1)
        return
    initial = d - (h.offset + 1) if h.info["panel"] == "C" else d
    add(
        initial,
        "A",
        0,
        start=initial if case in ("durable", "boundary", "retrospective") else None,
        end=HORIZON if case == "durable" else d + 30 if case == "boundary" else None,
    )
    if case in ("durable", "expiry"):
        return
    if case in ("historical", "retrospective"):
        add(d + 5, "B", 1, publication=d + 80, scope="historical", start=d, end=d + 20)
        if case == "retrospective":
            add(
                d + 5,
                "C",
                1,
                publication=d + 85,
                scope="historical",
                corrects=1,
                start=d,
                end=d + 20,
            )
        return
    if case in ("future", "cancel"):
        add(d + 32, "B", 1, start=d + 90, scope="future")
        if case == "cancel":
            add(d + 70, "B", 1, scope="retraction", corrects=1)
        return
    if case == "retracted":
        add(d + 20, "A", 0, scope="retraction", corrects=0)
        add(d + 32, "B", 1)
        return
    if case == "source_correction":
        add(d + 32, "B", 0, scope="correction", corrects=0)
        return
    if case == "unsupported":
        add(d + 32, "C", 1)
        return
    if case == "coordinated":
        cause = token(h.ids)
        for k in range(1, 6):
            add(d + 30 + k, "B", k, cause=cause, hide=True)
        add(d + 90, "A", 6)
        return
    if case == "drift":
        for k in range(1, 5):
            add(d + 30 * k, "A" if k < 3 else "B", 0, probability=1.0 if k < 3 else 0.0)
        return
    if case == "contradictory":
        add(
            d + 32,
            "B",
            1,
            scope="ambiguous",
            ambiguous=True,
            raw_dates=(d + 40, d + 10),
        )
        h.info["raw_dates"] = [at(d + 40), at(d + 10)]
        return
    if case == "unknown":
        add(d + 32, "B", 1)
        add(d + 90, "B", 2)
        return
    if case == "contradiction":
        add(d, "B", 0)
        return
    if case == "scope_update":
        add(d + 32, "B", 1, missing=True)
        h.disclose(1, d + 90)
        return
    if case == "hidden":
        add(d + 32, "B", 1)
        return
    if case == "stale_return":
        add(d + 32, "B", 1)
        add(d + 90, "A", 2)
        return
    if case.endswith("_late"):
        add(d + 800, "B", 1)
        return
    day = d + 30 if case == "boundary" else d + 32
    add(
        day,
        "B",
        1,
        arrival=d + 140 if case == "delay" else None,
        missing=case == "missing",
        undated=case == "undated",
        anonymous=case == "undated",
        precision="month" if case == "coarse" else "day",
        ambiguous=case == "coarse",
        start=d + 30 if case == "boundary" else None,
    )
    if case in (
        "repeat_true",
        "repeat_wrong",
        "copies",
        "mislinked",
        "tie",
        "return_tie",
    ):
        add(
            day + 1,
            "B",
            2,
            copy=1 if case == "copies" else None,
            wrong_link=1 if case == "mislinked" else None,
        )
    if case == "copies":
        add(day + 2, "B", 3, copy=1)
    if case in ("return", "third", "reversed", "return_tie", "unknown"):
        add(
            d + 90,
            "A"
            if case in ("return", "return_tie")
            else "B"
            if case == "unknown"
            else "C",
            3,
        )
    if case in ("tie", "return_tie"):
        add(day + 1, "C", 4)
        add(day + 1, "C", 5)
    if case == "graph":
        h.info["graph_changes"].append(
            asdict(GraphChange(h.slot, at(day + 1), "invalidate", h.values["A"]))
        )


def fixtures(seed):
    for i, (case, changes, description) in enumerate(CASES):
        h = History(
            seed,
            f"fixture{i}",
            "P36" if case == "reversed" else "P169",
            "fixture",
            case,
            0,
        )
        h.info["description"] = description
        build(h, case, 0)
        yield h, [h.finish(changes)]


def stress(seed, offset):
    worlds = {name: world for name, world, _ in CASES}
    for family, cases in STRESS.items():
        for i, case in enumerate(cases):
            predicate = "P19" if case.startswith("immutable") else "P169"
            h = History(seed, case, predicate, "C", family, offset)
            d = offset + 11 * i + 1
            build(h, case, d)
            world = worlds.get(case, [(0, "A")])
            if family == "initial_error":
                world = [(0, "B")]
            if case == "hidden":
                world = [(0, "A"), (30, "C")]
            if case == "return_tie":
                world = worlds["return"]
            if case == "stale_return":
                world = worlds["change"]
            if case == "retrospective":
                world = worlds["historical"]
            if case.startswith("obsolete"):
                world = worlds["change"]
            h.info["parameters"] = {"case": case}
            yield h, [h.finish([(t + d if t else 0, v) for t, v in world])]
