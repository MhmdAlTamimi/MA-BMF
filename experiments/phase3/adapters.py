"""Same text at the model boundary. These are call arguments, not historical Episode records."""
from .schemas import parse, require, validate_observations, queries, encode
from .generator import rng, CONFIG


def benchmark(histories):
    """One process history per predicate and regime, selected without outcomes."""
    cells = {}
    for h in histories:
        if h["panel"] == "B":
            cells.setdefault((h["slot"].split("|")[1], h["regime"]), []).append(
                h["slot"]
            )
    random = rng(CONFIG["benchmark_seed"], "text-benchmark")
    return sorted(random.choice(sorted(cells[key])) for key in sorted(cells))


def calls(row):
    require(
        row.published_at and row.learned_at == row.arrival_at,
        "text benchmark requires known publication",
    )
    published = row.published_at[:10]
    content = f"Published on {published}. {row.text}"
    graphiti = dict(
        name=row.observation_id,
        episode_body=content,
        source="text",
        source_description="Dated reports",
        reference_time=row.published_at,
    )
    mem0 = dict(
        messages=[dict(role="user", content=content)],
        user_id="phase3",
        metadata=dict(episode=row.observation_id, published=published),
    )
    return dict(graphiti=graphiti, mem0=mem0)


def graphiti_arguments(payload, episode_type):
    return dict(
        payload,
        source=episode_type.text,
        reference_time=parse(payload["reference_time"]),
    )


def export(rows, slots):
    validate_observations(rows)
    return [calls(o) for o in rows if o.slot in slots]


def validate_export(rows, slots, payloads):
    selected = [o for o in rows if o.slot in slots]
    require(len(selected) == len(payloads), "export count")
    for row, payload in zip(selected, payloads):
        g, m = payload["graphiti"], payload["mem0"]
        require(
            g["episode_body"] == m["messages"][0]["content"]
            and g["name"] == m["metadata"]["episode"] == row.observation_id,
            "input parity",
        )
        require(
            g["reference_time"] == row.published_at and payload == calls(row),
            "export integrity",
        )


def duration_check(periods, decisions):
    """Evaluator-only arithmetic check. Decisions are piecewise constant until the next change."""
    require(
        all(a.at < b.at for a, b in zip(decisions, decisions[1:])), "decision order"
    )
    totals = dict(correct=0, wrong=0, unresolved=0, unknown=0)
    for p in periods:
        start, end = p["start"], p["end"]
        cuts = [start] + [d.at for d in decisions if start < d.at < end] + [end]
        for left, right in zip(cuts, cuts[1:]):
            value = next((d.value for d in reversed(decisions) if d.at <= left), None)
            key = (
                "unknown"
                if p["value"] is None
                else "unresolved"
                if value is None
                else "correct"
                if value == p["value"]
                else "wrong"
            )
            totals[key] += (parse(right) - parse(left)).total_seconds()
    return totals
