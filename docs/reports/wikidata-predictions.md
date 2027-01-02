# Predictions

**40,764 predictions: 10,191 cases under four conditions.** Each is the chance that the holder on 31 December 2012 is still there, without a break, after 1, 3 or 5 years. Nothing has been scored yet.

The formula is B = (1 − m)^t, with m the [yearly chance of change](wikidata-rates.md) and t the years. Each cell gives B after 1 / 3 / 5 years.

| Property | Global | Semantic | Historical | Combined |
|---|---:|---:|---:|---:|
| CEO | 0.887 / 0.698 / 0.550 | 0.870 / 0.659 / 0.498 | 0.939 / 0.828 / 0.731 | 0.905 / 0.740 / 0.606 |
| Head coach | 0.887 / 0.698 / 0.550 | 0.670 / 0.301 / 0.135 | 0.839 / 0.591 / 0.416 | 0.755 / 0.430 / 0.245 |
| Head of state | 0.887 / 0.698 / 0.550 | 0.880 / 0.681 / 0.528 | 0.905 / 0.742 / 0.608 | 0.893 / 0.711 / 0.567 |
| Chairperson | 0.887 / 0.698 / 0.550 | 0.780 / 0.475 / 0.289 | 0.883 / 0.688 / 0.536 | 0.831 / 0.575 / 0.397 |
| Head of government | 0.887 / 0.698 / 0.550 | 0.750 / 0.422 / 0.237 | 0.821 / 0.553 / 0.373 | 0.785 / 0.485 / 0.299 |

**This table holds every value there is.** A prediction depends only on the property and the years. Two companies always get the same number, whatever their own past.

Run `python -m src.mutability.predictions` after [the rates](wikidata-rates.md). It reads `cases.csv` and `rates.csv`, never the labels, and writes `outputs/mutability/predictions.csv` with the case, condition, m, t and B.

<details>
<summary>Checks</summary>

- **Formula:** B(m, 0) = 1, B(0, t) = 1, B(1, t) = 0 for t above 0, and B(0.2, 3) = 0.512.
- **The plan's four histories** (stays, replaced, returns, unknown between) get the same predictions when they share the same past, while their labels differ.
- **Later events:** we changed every date after the cutoff in the real timelines at random, three times, and rebuilt everything. About 6,000 cases got different labels. No prediction changed.
- **Recalculation:** separate code gives the same 40,764 values.
- **Without the labels file** the command writes the same file.

All cases get a prediction, including those with unknown labels. Only the 8,103 cases with both labels enter the main comparison.

</details>
