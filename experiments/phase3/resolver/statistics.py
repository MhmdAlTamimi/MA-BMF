"""Paired block bootstrap and grouped internal development validation."""
from collections import defaultdict, Counter
from random import Random
from statistics import mean
from .metrics import aggregate

SEED = 33017


def blocks(rows):
    result = defaultdict(dict)
    for x in rows:
        key = (x["predicate"], x["frequency"], x["quality"], x["family"])
        result[key][x["regime"]] = x["history"]
    if len(result) != 48 or any(len(c) != 3 for c in result.values()):
        raise ValueError("incomplete blocks")
    return dict(sorted(result.items()))


def bootstrap(matrix, draws):
    values = sorted(sum(matrix[i] for i in draw) / len(draw) for draw in draws)
    return (
        mean(matrix),
        values[int(0.025 * len(values))],
        values[int(0.975 * len(values)) - 1],
    )


def analysis(results):
    by_method = {
        m: {x["history"]: x for x in rows if x["panel"] == "B"}
        for m, rows in results.items()
    }
    groups = blocks(by_method["M0"].values())
    keys = list(groups)
    rng = Random(SEED)
    draws = [
        tuple(i + rng.randrange(8) for i in range(0, 48, 8) for _ in range(8))
        for _ in range(5000)
    ]
    differences = []

    def compare(name, terms, regime="all", metric="correct_fraction"):
        matrix = []
        for key in keys:
            refs = groups[key]
            ids = refs.values() if regime == "all" else [refs[regime]]
            matrix.append(
                mean(
                    sum(coeff * by_method[m][id][metric] for m, coeff in terms)
                    for id in ids
                )
            )
        delta, lower, upper = bootstrap(matrix, draws)
        differences.append(
            dict(
                contrast=name,
                regime=regime,
                metric=metric,
                delta=delta,
                lower=lower,
                upper=upper,
                blocks=48,
                draws=5000,
                seed=SEED,
            )
        )

    for name in by_method:
        if name in ("M0", "w1", "annual") or name.startswith("placebo_"):
            continue
        for metric in ("correct_fraction", "wrong_fraction", "unresolved_fraction"):
            compare(name + "-M0", [(name, 1), ("M0", -1)], metric=metric)
    for regime in ("all", "aligned", "neutral", "reversed"):
        for prefix, ref in (("M", "M0"), ("pair_M", "pair_0.2")):
            for i in (1, 2, 3):
                name = prefix + str(i)
                compare(name + "-" + ref, [(name, 1), (ref, -1)], regime)
            compare(
                prefix + "_interaction",
                [(prefix + "3", 1), (prefix + "1", -1), (prefix + "2", -1), (ref, 1)],
                regime,
            )
        assignments = ["M1"] + [m for m in by_method if m.startswith("placebo_")]
        compare("M1-placebo", [("M1", 1)] + [(m, -1 / 20) for m in assignments], regime)
    matrix = [
        sum(
            (1 if r == "aligned" else -1)
            * (
                by_method["M1"][ids[r]]["correct_fraction"]
                - by_method["M0"][ids[r]]["correct_fraction"]
            )
            for r in ("aligned", "reversed")
        )
        for ids in groups.values()
    ]
    delta, lower, upper = bootstrap(matrix, draws)
    differences.append(
        dict(
            contrast="M1-M0 aligned minus reversed",
            regime="contrast",
            metric="correct_fraction",
            delta=delta,
            lower=lower,
            upper=upper,
            blocks=48,
            draws=5000,
            seed=SEED,
        )
    )
    for a, b in [
        ("unit", "unit_discard"),
        ("M0", "discard"),
        ("M1", "M1_discard"),
        ("decay_0.25", "decay_discard"),
        ("unit", "unit_documents"),
        ("unit", "unit_masked"),
        ("M0", "masked"),
        ("M0", "documents"),
        ("hybrid_0.25", "decay_0.25"),
        ("decay_M1", "decay_0.25"),
        ("hybrid_M1", "hybrid_0.25"),
    ]:
        compare(a + "-" + b, [(a, 1), (b, -1)])
    folds = defaultdict(list)
    rng = Random(SEED)
    for i in range(0, 48, 8):
        subset = keys[i : i + 8]
        rng.shuffle(subset)
        for j, key in enumerate(subset):
            folds[j // 2].extend(groups[key].values())
    cv = []
    for fold, held in sorted(folds.items()):
        train = set(by_method["M0"]) - set(held)
        for wrong, unknown in [(2, 1), (1, 2)]:

            def loss(method, ids):
                return mean(
                    wrong * by_method[method][i]["wrong_fraction"]
                    + unknown * by_method[method][i]["unresolved_fraction"]
                    for i in sorted(ids)
                )

            candidates = ["window_180", "M0", "window_730"]
            selected = min(candidates, key=lambda m: loss(m, train))
            for name in candidates:
                data = [by_method[name][i] for i in held]
                cv.append(
                    dict(
                        fold=fold,
                        wrong_cost=wrong,
                        unknown_cost=unknown,
                        method=name,
                        selected=selected == name,
                        training_loss=loss(name, train),
                        holdout_loss=loss(name, held),
                        **aggregate(data),
                    )
                )
    return differences, cv


def frontier(rows):
    """I07. Keep nondominated policies including wrong service time."""
    data = [
        r
        for r in rows
        if r["panel"] == "B"
        and r["factor"] == "all"
        and not r["method"].startswith("placebo_")
        and r["method"] not in ("w1", "annual")
    ]

    def quality(x):
        return (
            x["correct_fraction"],
            x["recall"],
            -x["incorrect_rate"],
            -x["outdated_rate"],
            -x["unresolved_fraction"],
            -x["wrong_fraction"],
        )

    return [
        x
        for x in data
        if not any(
            quality(y) != quality(x)
            and all(v >= u for v, u in zip(quality(y), quality(x)))
            for y in data
        )
    ]
