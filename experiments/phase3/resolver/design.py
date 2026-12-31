"""Finite, predeclared development grid."""
from itertools import combinations
from dataclasses import replace
from .policy import Config


def configurations():
    ref = Config("M0")
    cases = [
        ref,
        Config("latest", method="latest", temporal="lifetime"),
        Config("retain", method="retain", temporal="lifetime"),
        Config("documents", grouping="document"),
        Config("unit", threshold=1),
        Config(
            "w1", method="w1", threshold=0.5, temporal="lifetime", grouping="document"
        ),
        Config(
            "annual",
            method="annual",
            threshold=0.25,
            temporal="lifetime",
            grouping="document",
        ),
        Config("lifetime", temporal="lifetime"),
        Config("raw3", threshold=3),
    ]
    for margin, thresholds in (
        ("log", (0, 0.25, 0.5)),
        ("pair", (0, 0.2, 0.4)),
        ("total", (0, 0.2, 0.4)),
    ):
        for t in thresholds:
            cases.append(Config(f"{margin}_{t}", margin=margin, threshold=t))
    for days in (180, 730):
        cases.append(Config(f"window_{days}", days=days))
        cases.append(
            Config(f"decay_{days}", temporal="decay", half_life=days, threshold=0.25)
        )
    for mode in ("decay", "hybrid"):
        for t in (0, 0.25, 0.5):
            cases.append(Config(f"{mode}_{t}", temporal=mode, threshold=t))
        cases.append(
            Config(f"{mode}_pair", temporal=mode, threshold=0.2, margin="pair")
        )
    for i in (1, 2, 3):
        settings = dict(adaptive_window=bool(i & 1), adaptive_threshold=bool(i & 2))
        cases.extend(
            [
                Config(f"M{i}", **settings),
                Config(f"pair_M{i}", margin="pair", threshold=0.2, **settings),
            ]
        )
    for ranking in ("neutral", "noisy", "reverse", "continuous"):
        for i in (1,) if ranking == "neutral" else (1, 3):
            cases.append(
                Config(
                    f"M{i}_{ranking}",
                    adaptive_window=True,
                    adaptive_threshold=i == 3,
                    ranking=ranking,
                )
            )
    for i, high in enumerate(
        combinations(("P36", "P35", "P169", "P488", "P6", "P286"), 3)
    ):
        if set(high) == {"P488", "P6", "P286"}:
            continue
        cases.append(
            Config(
                f"placebo_{i:02d}", ranking="custom", high=high, adaptive_window=True
            )
        )
    cases.extend(
        [
            Config("decay_M1", temporal="decay", threshold=0.25, adaptive_window=True),
            Config(
                "hybrid_M1", temporal="hybrid", threshold=0.25, adaptive_window=True
            ),
            Config(
                "hybrid_pair_M1",
                temporal="hybrid",
                threshold=0.2,
                margin="pair",
                adaptive_window=True,
            ),
            Config("age_bounded", honor_interval=False),
            Config("strict_time", missing="strict"),
            Config("arrival_fallback", missing="arrival"),
            Config("two_origins", minimum=2),
            Config("abstain_tie", abstain_tie=True),
            Config("atomic", atomic=True),
            Config("masked", masked=True),
            Config("exclude_unknown", unknown="exclude"),
            Config("liberal_unknown", unknown="document"),
            Config("unit_documents", threshold=1, grouping="document"),
            Config("unit_masked", threshold=1, masked=True),
            Config("unit_discard", threshold=1, reuse=False),
            Config("decay_discard", temporal="decay", threshold=0.25, reuse=False),
            Config("discard", reuse=False),
            Config("M1_discard", adaptive_window=True, reuse=False),
        ]
    )
    if len(cases) > 80 or len({c.name for c in cases}) != len(cases):
        raise ValueError("invalid design")
    return cases
