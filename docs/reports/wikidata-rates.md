# Yearly chances of change

Each number is the estimated chance that the holder changes at least once in a year. They were fixed on 2 January 2027, before any prediction or score.

| Property | Global | Semantic | Historical | Combined | Changed / known training years |
|---|---:|---:|---:|---:|---:|
| CEO | 0.113 | 0.13 | 0.061 | 0.095 | 339 / 5,573 |
| Head coach | 0.113 | 0.33 | 0.161 | 0.245 | 547 / 3,401 |
| Head of state | 0.113 | 0.12 | 0.095 | 0.107 | 107 / 1,130 |
| Chairperson | 0.113 | 0.22 | 0.117 | 0.169 | 2,515 / 21,477 |
| Head of government | 0.113 | 0.25 | 0.179 | 0.215 | 151 / 843 |

- **Global:** changed years divided by known years, all properties together (3,659 / 32,424). Two thirds of these years are chairpersons.
- **Semantic:** the language model's answer. It saw only the kind of fact, such as "the head coach of the sports team".
- **Historical:** the same division as Global, for one property.
- **Combined:** 0.5 × Semantic + 0.5 × Historical. The plan calls this E4 Refined.

The language model expects more change than the training years record, for every property.

Run `python -m src.mutability.rates` after [the cases](wikidata-cases.md). It reads `training.csv` and the saved answers, never the cases or labels, and writes `outputs/mutability/rates.csv`.

<details>
<summary>Why the weight is 0.5, where the answers come from, and limits</summary>

## The weight

Combined = (1 − w) × Semantic + w × Historical, with w = 0.5 for every property. All three are yearly probabilities, so nothing is converted.

- **Why not the earlier rules.** The `phase2-experiments` branch uses w = T / (T + 5), with T the years of history. The `ma-bmf` branch lets the model's answer count as one change, which on the yearly scale is w = T / (T + 1 / Semantic). Both were made for short histories. With 843 to 21,477 known years they give w above 0.99, and Combined would differ from Historical by less than 0.0005. Comparing the two would then test nothing.
- **Why one half.** It favours neither source. The training years cannot choose the weight, because Historical is calculated from them and would always win.
- **Status.** Confirmed by the team on 2 January 2027 for this experiment. A weight that adapts to the history is left for the later extension.
- **What was known.** The case label counts were known when the weight was set. No prediction had been scored.

## The language model's answers

[semantic.json](../../data/semantic.json) holds the exact prompt, settings and answers. They are the team's saved answers from the `ma-bmf` branch, recorded in December 2026 before this study, so no new calls were made. Model `claude-opus-5-5`, effort low, run through `claude -p` without tools.

## Limits

- There is one answer per property. Asking again could give a slightly different number.
- The model was trained on text written after 2012, so its answers may reflect later years.
- Unknown training years are skipped, not counted as "no change". Every property has known years.

</details>
