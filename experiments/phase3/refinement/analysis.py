"""Paired stratified development comparisons and cost screens."""
from collections import defaultdict, Counter
from statistics import mean
from random import Random
from ..resolver.statistics import blocks, bootstrap, frontier
from ..resolver.metrics import aggregate
from .design import GROUPS, WEIGHTS

SEED = 34017
COSTS = (0.5, 1, 2, 3, 5, 10)


def paired(results):
    data = {
        m: {r["history"]: r for r in rows if r["panel"] == "B"}
        for m, rows in results.items()
    }
    groups = blocks(data["M0"].values())
    keys = list(groups)
    rng = Random(SEED)
    draws = [
        tuple(k + rng.randrange(8) for k in range(0, 48, 8) for _ in range(8))
        for _ in range(5000)
    ]
    output = []

    def contrast(name, terms, regime="all", metric="correct_fraction"):
        matrix = []
        for key in keys:
            ids = groups[key]
            ids = ids.values() if regime == "all" else [ids[regime]]
            matrix.append(
                mean(sum(coef * data[m][id][metric] for m, coef in terms) for id in ids)
            )
        delta, lo, hi = bootstrap(matrix, draws)
        output.append(
            dict(
                contrast=name,
                regime=regime,
                metric=metric,
                delta=delta,
                lower=lo,
                upper=hi,
                blocks=48,
                draws=5000,
                seed=SEED,
            )
        )

    def compare(a, b, regime="all"):
        for metric in ("correct_fraction", "wrong_fraction", "unresolved_fraction"):
            contrast(a + "-" + b, [(a, 1), (b, -1)], regime, metric)

    for w in WEIGHTS:
        for g in ("G0", "G2", "G3"):
            compare(f"{g}_{w}", f"G1_{w}")
        compare(f"G2_{w}", f"G0_{w}")
    for g in ("G1", "G2", "G3"):
        compare(g + "_masked", g + "_W0")
    for g in ("G1", "G2"):
        for w in ("W1", "W2"):
            compare(g + "_" + w, g + "_W0")
        ref = "M0" if g == "G1" else "G2_D0"
        for d in ("D1", "D2", "D3"):
            if g == "G1" and d == "D1":
                compare("two_origins", ref)
            else:
                compare(g + "_" + d, ref)
        compare(g + "_W0", g + "_discard")
        compare(g + "_D3_decay", g + "_D3_discard")
        compare(g + "_D3_decay", g + "_D0_decay")
    for name in (
        "G2_D3_decay",
        "G2_D3_hybrid",
        "G2_W1",
        "G3_W1",
        "G2_W0",
        "G2_D3",
        "G0_W0",
        "G2_D3_log",
        "G2_D3_pair",
    ):
        for ref in ("latest", "M0", "unit_documents", "decay_0", "hybrid_0"):
            compare(name, ref)
    for r in ("all", "aligned", "neutral", "reversed"):
        for a, b in (
            ("adaptive_decay", "G2_D3_decay"),
            ("adaptive_D0", "G2_D0_decay"),
            ("adaptive_window_D3", "G2_D3"),
            ("adaptive_threshold_D2", "G2_D2"),
            ("adaptive_threshold_D3", "G2_D3"),
            ("adaptive_noisy", "G2_D3_decay"),
            ("adaptive_mild", "G2_D3_decay"),
            ("adaptive_reverse", "G2_D3_decay"),
            ("M1", "M0"),
            ("M2", "M0"),
            ("M3", "M0"),
        ):
            compare(a, b, r)
        assignments = ["adaptive_decay"] + [m for m in data if m.startswith("placebo_")]
        contrast(
            "adaptive_decay-placebo",
            [("adaptive_decay", 1)] + [(m, -1 / 20) for m in assignments],
            r,
        )
    for name, terms in (
        ("grouping_x_weighting", ["G2_W1", "G1_W1", "G2_W0", "G1_W0"]),
        (
            "expiry_x_entry",
            ["G2_D3_hybrid", "G2_D0_hybrid", "G2_D3_decay", "G2_D0_decay"],
        ),
        (
            "mutability_x_weighting",
            ["adaptive_decay", "G2_D3_decay", "adaptive_window_D3", "G2_D3"],
        ),
        (
            "mutability_x_entry",
            ["adaptive_decay", "G2_D3_decay", "adaptive_D0", "G2_D0_decay"],
        ),
        ("reuse_x_grouping", ["G2_W0", "G2_discard", "G1_W0", "G1_discard"]),
    ):
        contrast(name, list(zip(terms, (1, -1, -1, 1))))
    return output


def candidates(stats):
    return [
        r
        for r in stats
        if r["panel"] == "B"
        and r["factor"] == "all"
        and not r["method"].startswith("placebo_")
        and r["method"] not in ("w1", "annual")
    ]


def profile(stats):
    population = candidates(stats)
    efficient = {r["method"] for r in frontier(stats)}
    rankings = []
    for cost in COSTS:

        def loss(x):
            return cost * x["wrong_fraction"] + x["unresolved_fraction"]

        for rank, r in enumerate(
            sorted(population, key=lambda x: (loss(x), x["method"])), 1
        ):
            rankings.append(
                dict(
                    method=r["method"],
                    cost=cost,
                    rank=rank,
                    loss=loss(r),
                    efficient=r["method"] in efficient,
                    coverage_90=r["coverage"] >= 0.9,
                    coverage_95=r["coverage"] >= 0.95,
                    recall_20=r["recall"] >= 0.2,
                    recall_30=r["recall"] >= 0.3,
                    error_screen=r["incorrect_rate"] <= 0.35
                    and r["outdated_rate"] <= 0.25,
                )
            )
    return rankings


def folds(results, stats):
    data = {
        m: {r["history"]: r for r in rows if r["panel"] == "B"}
        for m, rows in results.items()
    }
    groups = blocks(data["M0"].values())
    keys = list(groups)
    rng = Random(SEED)
    held = defaultdict(list)
    for j in range(0, 48, 8):
        chunk = keys[j : j + 8]
        rng.shuffle(chunk)
        for i, key in enumerate(chunk):
            held[i // 2].extend(groups[key].values())
    names = [r["method"] for r in candidates(stats)]
    out = []
    for i, ids in sorted(held.items()):
        train = sorted(set(data["M0"]) - set(ids))
        for cost in COSTS:

            def loss(name, subset):
                return mean(
                    cost * data[name][h]["wrong_fraction"]
                    + data[name][h]["unresolved_fraction"]
                    for h in subset
                )

            name = min(names, key=lambda m: (loss(m, train), m))
            out.append(
                dict(
                    fold=i,
                    cost=cost,
                    method=name,
                    train_loss=loss(name, train),
                    test_loss=loss(name, ids),
                    **aggregate([data[name][h] for h in ids]),
                )
            )
    return out


def nearest(stats):
    values = {r["method"]: r for r in candidates(stats)}
    out = []
    for target in ("latest", "M0", "unit_documents", "decay_0", "hybrid_0"):
        ref = values[target]
        for focus, keys in (
            ("coverage", ["coverage"]),
            ("wrong", ["wrong_fraction"]),
            ("recall", ["recall"]),
            ("adoption", ["incorrect_rate", "outdated_rate"]),
        ):
            for mode in WEIGHTS:
                pool = [
                    r
                    for name, r in values.items()
                    if name.startswith("G2_")
                    and (
                        (
                            mode == "W0"
                            and "decay" not in name
                            and "hybrid" not in name
                            and "W1" not in name
                            and "W2" not in name
                            and "D3_log" not in name
                            and "D3_pair" not in name
                            and "D3_discard" not in name
                        )
                        or (
                            mode == "W1"
                            and (
                                "decay" in name
                                or name.endswith(
                                    ("W1", "D3_log", "D3_pair", "D3_discard")
                                )
                            )
                        )
                        or (mode == "W2" and ("hybrid" in name or name.endswith("W2")))
                    )
                ]
                best = min(
                    pool,
                    key=lambda row: (
                        sum(abs(row[k] - ref[k]) for k in keys),
                        row["method"],
                    ),
                )
                out.append(
                    dict(
                        reference=target,
                        focus=focus,
                        weight=mode,
                        candidate=best["method"],
                        **{
                            k + "_gap": best[k] - ref[k]
                            for k in (
                                "correct_fraction",
                                "coverage",
                                "wrong_fraction",
                                "recall",
                                "incorrect_rate",
                                "outdated_rate",
                            )
                        },
                    )
                )
    return out


def duplicates(h, records):
    """Evaluator-only. Hidden labels are never inputs to any policy."""
    lookup = {l["observation_id"]: l for l in h["labels"]}
    count = Counter()
    for r in records:
        ids = list(r["eligible"])
        count["records"] += 1
        count["positions"] += len(ids)
        count["effective_support"] += sum(x["weight"] for x in r["eligible"].values())
        for key in ("root", "origin", "cause"):
            values = [lookup[i][key] for i in ids if lookup[i][key]]
            count[key + "_duplicate"] += len(set(values)) < len(values)
        # Includes hidden copying, even when no public link exists.
        count["evaluator_copy_positions"] += sum(lookup[i]["root"] != i for i in ids)
        count["multiple_positions"] += len(ids) > 1
    return dict(history=h["history_id"], slot=h["slot"], **count)
