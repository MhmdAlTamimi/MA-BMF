# Can earlier observations explain a revision?

27 December 2026 · **No net gain on ten selected HoH cases.** With dates in both conditions, adding older answers improved correction recognition from 3/4 to 4/4 and reduced incoming error recognition from 1/3 to 0/3 by majority vote. All three successions were recognized either way.

| Order | Last two observations | All observations through revision |
|---|---:|---:|
| Forward | 8/10 | 7/10 |
| Reverse | 7/10 | 9/10 |
| Mixed | 7/10 | 6/10 |
| Majority per case | 7/10 | 7/10 |

Both had 22 correct judgments across 30 attempts on the **same ten cases**. Order and stochastic variation are confounded. Earlier reports helped identify San Diego as a correction. They also shifted the majority toward treating Tojo's incorrect 1902 date as a correction. Both sequences returned to the first value. Repetition alone cannot tell us which value was true.

## Evidence and predictions

S means succession, C correction, E incoming error and U unresolved. Predictions follow forward, reverse, mixed order. U counts as a miss. Sources below determined reference labels, hidden from the model.

| HoH row | Revision and reference | Label | Pair | History |
|---|---|---|---|---|
| 95402 | Luiji Vilain, free agent to Dallas after [Carolina waived him](https://www.footballdb.com/players/luiji-vilain-vilailu01/transactions) and [Dallas signed him](https://www.nbcsports.com/nfl/profootballtalk/rumor-mill/news/cowboys-sign-wr-seth-williams-de-luiji-vilain-to-the-practice-squad) | S | SSS | SSS |
| 49347 | Hideki Tojo, 1905 to 1902. [Military chronology](https://www.degruyterbrill.com/document/doi/10.4159/9780674303850-002/pdf?licenseType=free#page=1) dates second lieutenant promotion to 1905. | E | EEE | CEC |
| 1470 | Sudha Murty, 1951 to [19 August 1950](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2023/apr/doc202345178301.pdf#page=14) | C | CCC | CCC |
| 102047 | Shafie Apdal, [1956](https://www.straitstimes.com/asia/se-asia/who-is-shafie-apdal-0) to 1957 | E | ECC | CEC |
| 55827 | Twisted Insane, Omaha to [San Diego in his own account](https://www.faygoluvers.net/v5/2015/07/twisted-insane-interview-71815/) | C | EEE | CCC |
| 13181 | Airbus A220 orders and deliveries, [902 and 349](https://www.airbus.com/sites/g/files/jlcbta136/files/2024-08/Airbus-Commercial-Aircraft-presentation-August2024.pdf#page=12) to [912 and 354](https://www.airbus.com/sites/g/files/jlcbta136/files/2024-09/Airbus-Commercial-corporate-presentation-September2024.pdf#page=12) | S | SSS | SSS |
| 19309 | Jeff Koons, Woodsboro to [York, Pennsylvania](https://whitney.org/education/schools-educators/k-12/teaching-materials/teacher-guides/jeff-koons) | C | CCC | CCC |
| 102679 | Michael Böllner, [1958 per IMDb](https://www.imdb.com/name/nm0093183/bio/) to 1957. Provisional secondary source. | E | CCC | CCC |
| 94543 | Corliss Waitman, [Chicago](https://www.chicagobears.com/news/roster-moves-bears-reach-53-man-roster-limit-2024) to [Pittsburgh](https://www.steelers.com/news/steelers-sign-waitman) | S | SSS | SSU |
| 2369 | Josep Maria Subirachs, 1920–2019 to [1927–2014](https://sagradafamilia.org/en/-/l-obra-de-subirachs-a-la-sagrada-familia-declarada-be-cultural-d-interes-nacional) | C | CCC | CCC |

## Design and limits

The [earlier pilot](hoh-assessment.md) had no additional original observations for its seven decisions. From 111,972 raw rows, 5,448 have at least three observations passing the existing usable filter before question deduplication. Purposefully selected ten distinct subjects with checkable references. Each sequence ends at the one-based observation in the through column of [the labels](hoh-history-gold.csv). Later revisions of Tojo and Böllner were excluded. This is exploratory retrospective selection by one reviewer.

Each batch used the same article titles, questions and dated answer pairs. History prepended one to three earlier dated answers from the same Wikipedia page. Six fresh tool-disabled Claude Sonnet 5.5 calls at low effort, one per order and condition. No explicit mutability feature, edited copies, evidence passages or answer keys were sent. This tests raw history in the prompt, not fitted MA-BMF or downstream writes.

All seven fixed facts exhibit a return and none of the three changing properties do. This confounds property type and return status. The sample cannot establish population accuracy or the independent effect of either feature. Excluding the provisional Böllner case leaves both at 7/9. A useful next comparison would include genuine returns and independent dated corroboration.

## Reproduce

Run ./scripts/hoh_history.ps1 -Replay in PowerShell 7.5+ to score [archived predictions](hoh-history-predictions.csv) offline. To rebuild from the [pinned HoH release](../README.md), run .venv/Scripts/python scripts/hoh_history_pool.py then ./scripts/hoh_history.ps1 -Run. The latter calls the signed-in Claude CLI for missing batches only. New outputs may vary. Without switches the script reads local cached replies.
