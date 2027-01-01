"""Public, authored mechanism checks. No labels are attached to the inputs."""
from dataclasses import asdict
from ..refinement.fixtures import cases, report, at
from ..resolver.engine import decisions
from ..resolver.policy import Config
from ..schemas import validate_observations, Observation


def factorial(cache):
    fixtures = cases()
    streams = {
        name: fixtures[name]
        for name in (
            "I02_root",
            "I02_copy",
            "I02_chain",
            "I02_late",
            "I02_independent",
            "I02_correction",
            "I03_unknown",
        )
    }
    streams["after_withdrawal"] = fixtures["I02_root"] + [
        report(
            4,
            "B",
            day=3,
            assertion="correction",
            corrects="R1",
            origin="O2",
            source="other",
        )
    ]
    streams["publishers"] = [
        report(1),
        report(2, source="news", copied_from="R1"),
        report(3, source="wire", copied_from="R1"),
        report(4, day=2, assertion="retraction", corrects="R1"),
    ]
    for name, stream in streams.items():
        validate_observations([o for o in stream if isinstance(o, Observation)])
        for masked in (False, True):
            for deps in (False, True):
                code = f"P{int(masked)}{int(deps)}"
                cfg = Config(
                    code, grouping="root", masked=masked, mask_dependencies=deps
                )
                trace = decisions(stream, [at(i) for i in range(1, 5)], cache, cfg)
                for row in trace:
                    row.pop("cost_ns")
                yield dict(
                    case=name,
                    condition=code,
                    events=[asdict(o) for o in stream],
                    trace=trace,
                )
