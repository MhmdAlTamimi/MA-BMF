"""Prespecified development configurations. G and D names label experimental factors."""
from itertools import combinations
from dataclasses import replace
from ..resolver.design import configurations
from ..resolver.policy import Config

REFS = (
    "latest",
    "decay_0",
    "decay_0.5",
    "unit_documents",
    "unit",
    "hybrid_0",
    "M0",
    "M1",
    "M2",
    "M3",
    "abstain_tie",
    "two_origins",
    "w1",
    "annual",
)
GROUPS = {"G0": "document", "G1": "origin", "G2": "root", "G3": "bounded_root"}
WEIGHTS = {"W0": "window", "W1": "decay", "W2": "hybrid"}


def grid():
    old = {c.name: c for c in configurations()}
    cases = [old[k] for k in REFS]
    for g, group in GROUPS.items():
        for w, mode in WEIGHTS.items():
            # Positive lead means one vote for integer counts and any positive margin for decay.
            cases.append(Config(f"{g}_{w}", grouping=group, temporal=mode, threshold=0))
        if g != "G0":
            masked = True
            cases.append(
                Config(f"{g}_masked", grouping=group, masked=masked, threshold=0)
            )
    for policy in ("D1", "D2", "D3"):
        for g in ("G1", "G2"):
            if g == "G1" and policy == "D1":
                continue
            cases.append(Config(f"{g}_{policy}", entry=policy, grouping=GROUPS[g]))
    for g in ("G1", "G2"):
        if g != "G1":
            cases.append(Config(f"{g}_D0", grouping=GROUPS[g]))
        for policy in ("D0", "D3"):
            cases.append(
                Config(
                    f"{g}_{policy}_decay",
                    entry=policy,
                    grouping=GROUPS[g],
                    temporal="decay",
                    threshold=0.25,
                )
            )
            if g == "G1" and policy == "D0":
                continue
            cases.append(
                Config(
                    f"{g}_{policy}_hybrid",
                    entry=policy,
                    grouping=GROUPS[g],
                    temporal="hybrid",
                    threshold=0.25,
                )
            )
        cases.append(
            Config(f"{g}_discard", grouping=GROUPS[g], threshold=0, reuse=False)
        )
        cases.append(
            Config(
                f"{g}_D3_discard",
                grouping=GROUPS[g],
                entry="D3",
                temporal="decay",
                threshold=0.25,
                reuse=False,
            )
        )
    for mode in ("exclude", "document"):
        cases.append(
            Config("G2_unknown_" + mode, grouping="root", unknown=mode, threshold=0)
        )
    base = Config(
        "G2_D3_decay", grouping="root", entry="D3", temporal="decay", threshold=0.25
    )
    for days in (180, 730):
        cases.append(replace(base, name=f"half_{days}", half_life=days))
    for margin, t in (("pair", 0.2), ("log", 0.25)):
        cases.append(replace(base, name="G2_D3_" + margin, margin=margin, threshold=t))
    for policy in ("D2", "D3"):
        cases.append(
            Config(
                "adaptive_threshold_" + policy,
                entry=policy,
                grouping="root",
                adaptive_threshold=True,
            )
        )
    cases.extend(
        [
            Config(
                "adaptive_window_D3", grouping="root", entry="D3", adaptive_window=True
            ),
            replace(old["M1"], name="M1_exact", exact_expiry=True),
            replace(base, name="adaptive_decay", adaptive_window=True),
            replace(base, name="adaptive_mild", adaptive_window=True, half_scale=0.5),
            replace(
                base, name="adaptive_reverse", adaptive_window=True, ranking="reverse"
            ),
            replace(base, name="adaptive_noisy", adaptive_window=True, ranking="noisy"),
            replace(base, name="adaptive_D0", adaptive_window=True, entry="D0"),
        ]
    )
    for i, group in enumerate(
        combinations(("P36", "P35", "P169", "P488", "P6", "P286"), 3)
    ):
        if set(group) != {"P488", "P6", "P286"}:
            cases.append(
                replace(
                    base,
                    name=f"placebo_{i:02}",
                    adaptive_window=True,
                    ranking="custom",
                    high=group,
                )
            )
    if len(cases) > 80 or len({c.name for c in cases}) != len(cases):
        raise ValueError("invalid budget or names")
    return cases
