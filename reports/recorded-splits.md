# Does resistance to replacement help on recorded updates?

**The local records measure missed updates. They cannot establish how often an incoming conflict is false in deployment.** When we replay only recorded revisions, latest follows every revision, and the training-free rule delays some. The edited streams test whether avoiding deliberately inserted errors offsets those delays.

Both policies receive dated, identified values. Latest means taking the last claim, with no Graphiti extraction or detection. The training-free rule uses the [frozen assumptions](training-free.md) and a 50% threshold, without fitting or tuning on either split. No new errors or reports were generated. The Wikidata v2 test split has been evaluated before. This is a diagnostic replay.

## 1. Recorded Wikidata value periods

Take the v2 development and test slots. Read periods directly from timelines.json without using the document generator. Start at the first active value in the 2000–2025 window and supply each different value at the recorded start of its period. Ignore empty intervals, consecutive identical values and undated birthplace controls. Gaps can occur. Dates may be rounded and early tenures are truncated at the window boundary. There are no confirmations, fabricated values, reporting delays or source metadata in this replay.

| Split | Dated slots | Genuine updates | Latest accepted | Rule accepted | Rule correct after each record | Rule correct at end |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dev | 43 | 62 | 62 | 60 (96.8%) | 103/105 | 41/43 |
| Test | 51 | 57 | 57 | 52 (91.2%) | 103/108 | 50/51 |

Acceptance is measured against the previous verified value. Online accuracy and final values use each policy's own past decisions. Latest is 100% correct by construction on this positive-only task. A false acceptance rate is undefined. The dev miss on the sole capital change (Q836, 2005-11-06) scored 33.4%. Test has no genuine capital change. These splits cannot support a rare-fact effectiveness claim.

## 2. What difference do the added false reports make?

Keep the v2 document schedule, including generated publication delays and confirmations. Compare the existing edited stream with a filtered replay that drops only claims marked false at publication. Tracking accuracy after each document gives a different view from evaluating each conflict in isolation.

| Stream | Split | True / false conflicts | Rule accepted true / false | Fixed correct, latest → rule | Online correct, latest → rule |
| --- | --- | ---: | ---: | ---: | ---: |
| Accurate scheduled reports | Dev | 61 / 0 | 54 / 0 | 61 → 54 of 61 | 286 → 276 of 286 |
| Accurate scheduled reports | Test | 57 / 0 | 42 / 0 | 57 → 42 of 57 | 280 → 265 of 280 |
| All scheduled reports | Dev | 61 / 31 | 54 / 6 | 61 → 79 of 92 | 286 → 292 of 315 |
| All scheduled reports | Test | 57 / 38 | 42 / 14 | 57 → 66 of 95 | 280 → 276 of 318 |

Two dev documents have no active timeline value and are excluded from online accuracy. They remain labeled negatives in the fixed decision comparison. The direct replay and the scheduled replay have different time gaps and observation histories. A recent confirmation can sharply lower the score of a true new claim. This explains why the number of missed changes can increase even without added false reports.

**Break-even sensitivity.** Distinguish how often documents conflict from the fraction of conflicts that are genuine. With equal costs on fixed decisions, write p for the genuine fraction, r for true acceptance and s for false refusal. Latest scores p. The rule scores pr + (1−p)s. They tie at p = s/(1−r+s). Holding the edited test rates fixed (r = 42/57, s = 24/38), latest overtakes the rule above **70.6% genuine conflicts**. Dev gives 87.5%. These are illustrative calculations, not population estimates. They do not predict online accuracy, which depends on subsequent observations and recovery.

## 3. Original HoH Wikipedia revisions

From the 80 selected questions per split, keep only origin HoH. Checked all 160 version lists against the local raw HoH-QAs release, including dates, answers and evidence. This sample contains changing answers over June–December 2024, including corrections. It is not representative of all Wikipedia facts. We score agreement with the revised answer, not independently verified real-world truth. Answer strings are used directly, with no extraction or paraphrase matching.

HoH supplies no annual mutability estimates. To avoid inferring them from future revisions, use the same fixed input for every question in each sensitivity run. These hypothetical values are not validated priors.

| Annual input | Dev revisions accepted / 88 | Test revisions accepted / 83 |
| --- | ---: | ---: |
| 1% | 0 | 0 |
| 13% | 1 | 1 |
| 33% | 6 | 3 |
| 50% | 7 | 3 |
| 90% | 86 | 83 |
| Latest | 88 | 83 |

For a first conflict with one report and no earlier turnover, the default rule requires at least 1/9 change probability. With M = 33%, this takes about 93 days. Many HoH revisions arrive after one monthly snapshot. The rule also treats a correction to a wrong stored value as if it required a change in the world. Higher M can force quicker acceptance but these positive-only records cannot tell us how many false claims it would admit.

## Decision

Do not replace latest globally on this evidence. Evaluate a consecutive sample of incoming reports with independently assessed labels. Record the denominator of all reports, including confirmations, then count genuine updates, corrections, stale statements and wrong values among conflicts. Measure how long memory remains wrong after a refusal. The current data do not estimate the natural prevalence of these categories.

Run `.venv/Scripts/python.exe scripts/compare_recorded.py`. The [runner](../scripts/compare_recorded.py) writes summary.csv and decisions.csv in results/recorded-splits, including the separately labeled edited HoH sensitivity run. For edited HoH, the most recent snapshot answer at publication determines the label, including when a previously held answer returns. The [dataset walkthrough](../docs/dataset-generation.md) describes the added Wikidata reports.
