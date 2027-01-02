# MA-BMF · From factual persistence to conflict resolution

| Stage | Question | Read |
|---|---|---|
| 1. Mutability | How likely is a confirmed value to persist? | [Wikidata forecasts](docs/reports/wikidata-scores.md) and [individual history](docs/reports/wikidata-entity.md) |
| 2. Evidence | When sites disagree, how do we weigh the claims? | [Resolver and worked example](docs/methodology/evidence-framework.md) |
| 3. Revision | Does persistence help us choose which value to keep? | [Stock and Flight results](docs/reports/conflict-resolution.md) |

## Repository layout

| Directory | Contents |
|---|---|
| [src](src) | [Mutability](src/mutability), [evidence and revision](src/resolution), [baselines](src/baselines) and [dataset preparation](src/datasets) |
| [experiments](experiments) | [Forecasts and evaluation](experiments/mutability) and [resolution comparisons](experiments/resolution) |
| [tests](tests) | Unit tests and comparisons between implementations |
| [data](data) | Frozen inputs and local copies of the benchmark datasets |
| [results](results) | Published tables and calibration figure |
| [docs](docs) | Methodology and research reports |
| `outputs/` | Local rebuilds, ignored by Git |

## Reproduce the paper tables

Run from the repository root with Python 3.11 and uv. The frozen language-model estimates are included. No model service or secret is required. The first two data commands fetch missing Stock and Flight inputs from [TrustFuse](https://github.com/Orange-OpenSource/trustfuse/tree/1482b5ae2be6de0bce70b9b67c5362ad8801fc21/data/input_trustfuse). For offline runs copy its stock and flight folders to data/raw/ before running. Use the pinned snapshot rather than the latest source.

```sh
uv sync --frozen
uv run --frozen python -m src.datasets.stock_flight.data stock
uv run --frozen python -m src.datasets.stock_flight.data flight
uv run --frozen python -m experiments.mutability.persistence
uv run --frozen python -m experiments.mutability.history
uv run --frozen python -m experiments.resolution.comparison
uv run --frozen python -m experiments.resolution.feasibility
uv run --frozen python -m experiments.resolution.evaluation
uv run --frozen python -m experiments.resolution.trust
uv run --frozen python -m unittest discover -s tests
```

### 1. What determines persistence?

The bundled [Wikidata snapshot](data/raw/wikidata-2026-12-14.zip) contains six files of public structured Wikidata statements (CC0), including each query, date precision and extraction date. Five properties enter the study. The snapshot preserves the records used in the paper even if Wikidata changes. See [data and labels](docs/reports/wikidata-cases.md). The semantic condition uses the saved annual estimates in [semantic.json](data/semantic.json). No generated conflict stream enters this study.

Compare the recreated outputs/mutability files with the published [main](results/mutability/scores.csv) and [extension](results/mutability/entity_scores.csv) tables. Lower Brier scores are better. Compare the matched sample first, then the sensitivity checks.

### 2. What should a resolver believe?

We group claims by entity, property and snapshot. The first ten snapshots estimate how often observed values change. Flight excludes airline votes. Standard Stock includes Nasdaq votes, and the sensitivity run excludes them before grouping values. Both Stock runs use the same reference values.

[Eight-method comparison](results/resolution/baselines.csv) · [Hard and soft rules](results/resolution/scores.csv) · [Trust comparison](results/resolution/trust.csv) · [Failure counts](results/resolution/losses.csv)

In the eight-method table, Ours means evidence only. Ours+trust adds property-specific agreement weights. The legacy +mut columns use the older exponential waiting rule. Use the separate hard and soft tables for the controlled comparison. Higher accuracy is better. Failure counts compare adding the soft individual bonus with and without trust. Each loss is a scored answer, so one decision may account for multiple dates.

The [published tables](results) are fixed reference outputs. Rebuilds write CSVs and the calibration image under outputs/. Small floating-point or rendering differences may occur across platforms. Earlier system pilots and synthetic experiments are outside this release.
