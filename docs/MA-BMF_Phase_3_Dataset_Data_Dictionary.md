# MA-BMF Phase 3 dataset v1.0 — Data dictionary

Use [schemas.py](../experiments/phase3/schemas.py) for public records and [generator.py](../experiments/phase3/generator.py) for the evaluation contract. The [dataset report](MA-BMF_Phase_3_2_Dataset_Report.md) explains the design. All synthetic entities, sources and reports are fictional.

## Files and availability

Each split has a manifest, a `visible/` directory and a `private/` directory. Development and fixture truth are readable for research. Give the resolver only an ordered prefix of visible records and the frozen predicate table. Run evaluation in a separate process. JSONL means one UTF-8 JSON object per line. JSON files hold one object or array. All timestamps use exact UTC midnight in `YYYY-MM-DDTHH:MM:SSZ`. Calendar differences are in days. Null means unknown or inapplicable according to the field. IDs are opaque strings. Names are synthetic tokens. The unit of comparison is a single-valued entity–predicate slot.

| File | Record and reader |
|---|---|
| `visible/observations.jsonl` | One external assertion per document. Read with `load_observations`. |
| `visible/disclosures.jsonl` | Later metadata amendments. Read with `load_disclosures(path, observations)`. Empty files are valid. |
| `visible/schedule.json` | Public `start` inclusive, `end` exclusive and integer `query_days` spacing. Use `queries(schedule)`. |
| `visible/mutability.json` | Public `annual` predicate-to-number cache, `high` array of predicate IDs, `noisy` sensitivity swapping P35 and P6, `neutral` constant index 0.5. The scores are fixed inputs. |
| `visible/benchmark.json` | Array of selected process slots for the three-method text experiment. Use only for selecting inputs. |
| `visible/baselines.jsonl` | Paired argument records, one per selected document. The two benchmark files occur only in development and evaluation. |
| `private/histories.jsonl` | Evaluator-only world records and annotations. One per history. Join by `history_id` and `observation_id`. |
| `private/audit.json`, `private/validation.json` | Aggregates and validation status. Use after generation, outside the resolver. |
| `private/seed.json` | Evaluation only. Integer `seed`. Retain under custody. |
| `manifest.json` | Split metadata, generation inputs, integrity and counts. No evaluation seed in the manifest. |

## External observation

All fields are required as keys. Only fields marked nullable accept null. The complete observation becomes available at `learned_at`. Arrival order stays in the record. The dataset represents late amendments separately.

| Field | Type | Meaning |
|---|---|---|
| `version` | string | Schema `1.0`. |
| `observation_id`, `document_id` | string | Unique 24-character hexadecimal IDs for assertion and document. One assertion per document. |
| `entity`, `value` | string | Fictional subject and asserted value. Value is the target of a withdrawal for retractions. |
| `predicate` | string | P36 capital, P35 head of state, P169 CEO, P488 chairperson, P6 head of government, P286 head coach, P19 birthplace. |
| `slot` | string | Entity, vertical bar, predicate. One slot can have three evaluator worlds in the matched panel. |
| `assertion` | enum | `current`, `historical`, `future`, `correction`, `retraction` or `ambiguous`. Historical scope can also carry a correction link. |
| `source` | string or null | Observed publisher. A repeated publisher can originate a fresh report. |
| `origin` | string or null | Visible grouping token. It can be wrong in a stress case. Null leaves the origin unknown. |
| `copied_from` | string or null | Known earlier observation ID of the original. References must be available at learning time. |
| `corrects` | string or null | Existing observation ID that this report revises or withdraws. |
| `published_at` | timestamp or null | Issue time. No automatic fallback at export. |
| `reference_at` | timestamp or null | Time described by the report. A copy may concern an earlier state. |
| `valid_from`, `valid_to` | timestamp or null | Source-asserted inclusive start and exclusive end. Null leaves that boundary unspecified. |
| `precision` | enum | `day`, `month` or `unknown`. Month precision flags coarse scope even though serialization uses a day. |
| `ambiguous` | boolean | Scope or dates need review. |
| `raw_dates` | array of timestamps | Unresolved printed dates. Contradictions are preserved here with ambiguous scope and null bounds. |
| `missing` | array of strings | Ordered absent fields from `source`, `origin`, `published_at`, `reference_at`, `valid_from`, `valid_to`. |
| `arrival_at`, `learned_at` | timestamp | Receipt and availability. Receipt precedes or equals learning. |
| `sequence` | positive integer | Split-wide arrival-order key, increasing even on ties. |
| `text` | string | Deterministic supporting document from `render`. Publication is prepended in the common text adapter. |

Example from the fixture stream, with the full public record.

```json
{"ambiguous":false,"arrival_at":"2000-01-01T00:00:00Z","assertion":"current","copied_from":null,"corrects":null,"document_id":"6dee5c2cbd5152e528923afa","entity":"Gigijavunolage","learned_at":"2000-01-01T00:00:00Z","missing":["valid_from","valid_to"],"observation_id":"0895ca8d558e544f3f7a15ea","origin":"406f3022dbc8c767471db17c","precision":"day","predicate":"P169","published_at":"2000-01-01T00:00:00Z","raw_dates":[],"reference_at":"2000-01-01T00:00:00Z","sequence":1,"slot":"Gigijavunolage|P169","source":"Tehicifejubure","text":"Current report. The chief executive officer of Gigijavunolage is Bezisazozerima. Reference 2000-01-01T00:00:00Z. Source Tehicifejubure. Origin 406f3022dbc8c767471db17c. Precision day. Received 2000-01-01T00:00:00Z. Available 2000-01-01T00:00:00Z.","valid_from":null,"valid_to":null,"value":"Bezisazozerima","version":"1.0"}
```

## Metadata amendments and internal operations

A `Disclosure` has version, unique string `update_id`, string `target` observation ID, timestamp `learned_at` and nullable `origin`, `copied_from` and `reference_at` with the same semantics as above. Apply at learning time. Preserve earlier as-known snapshots. `events(observations, disclosures)` orders by learning time, then observation sequence, followed by same-time amendments. Use the schedule for silent reads. A disclosure adds no testimony.

A `Decision` contains `slot`, timestamp `at`, nullable `value` and a string `trigger`. A `GraphChange` contains `slot`, timestamp `at`, string `operation` and `value`. The graph fixture records `invalidate`. The observation validator rejects these internal types. `last_observed` reports the latest external non-withdrawal learning time for a value by a cutoff. It is a provenance check independent of eligibility.

## Evaluator-only histories

| Field | Type and meaning |
|---|---|
| `history_id`, `slot` | Unique history ID and visible slot key. Use history ID when scoring a counterfactual world. |
| `panel`, `family` | Strings. Panel `fixture`, `A`, `B` or `C`. Family is the fixture name, matched pattern, dependence regime or stress family. |
| `matched`, `outcome` | Nullable strings. Panel A alone has a triple ID and `genuine`, `incorrect` or `outdated` probe world. |
| `regime` | Nullable enum. B alone has `aligned`, `neutral` or `reversed`. |
| `parameters` | A uses integer `gap` (0 short, 1 long), `lag` days and `initial_origins`. B uses annual `rate`, annual `frequency` and integer `quality` (0 uniform, 1 mixed). C uses string `case`. Fixtures use an empty object. |
| `periods` | Ordered array of `start`, `end`, nullable `value`, string `episode` and nullable `transition`. Half-open partition of the horizon. Null value means unknown truth. A later episode with the same value receives a new ID. Period transition IDs mark boundaries, including unknown coverage boundaries. |
| `transitions` | Known-to-known changes only. Each has ID `id`, timestamp `at`, `destination` value, boolean `silent` and nullable `first_report` observation ID. Silent means no report arrived in that episode. First report is the first current or corrective assertion of the new value arriving during that tenure. |
| `initial_error` | Boolean. First current or corrective report disagreed with known arrival truth. This is an opportunity for recovery independent of policy. |
| `labels` | Array of annotations in learning order. See below. |
| `sources` | Object mapping true publisher names to probabilities of correct reporting in B. Other panels use an empty object. |
| `opportunities` | B array. Each has `day`, `source`, `status` (`silent`, `late`, `delivered`) and `reports` array of observation IDs. Late means the primary delivery falls outside the horizon. |
| `checkpoints` | Array of timestamps. A records first and final probe arrivals. Empty elsewhere. |
| `graph_changes` | Array of internal operations, populated in the graph fixture. |
| `description`, `raw_dates` | Optional fixture explanation and optional stress-case raw date pair, respectively. |

Each label contains the following fields.

| Fields | Semantics |
|---|---|
| `observation_id`, `episode` | External observation and arrival episode IDs. |
| `source`, `origin`, `root` | Actual publisher, origin group and originating observation ID. A root points to itself. |
| `cause` | Nullable hidden shared-cause ID. Independent witnesses have null. Syndications inherit the root cause. |
| `accuracy` | Number in [0,1] for a simulated primary reporting draw or drift case. Null for scripted or derived assertions. |
| `false_link` | Boolean. An observed linkage joins distinct origins in the adversarial case. |
| `reference_at` | True report reference timestamp, including when withheld from the public view. |
| `truth_reference`, `truth_arrival` | Nullable true values at the named times. |
| `true_at_reference`, `true_at_effective` | Nullable booleans. Compare assertion to truth at reference and at effective start for future claims. For other claims effective follows reference. Ambiguous reports, retractions and unknown targets yield null. These flags evaluate points, not whole claimed intervals. |
| `incorrect`, `outdated` | Booleans for false current or corrective reports at arrival. Outdated requires an earlier tenure of that value. Incorrect covers other false values, including a premature claim. |
| `historical` | Boolean for explicit historical scope, independent of present-day truth. |
| `correction` | Boolean. A current or corrective report supports the true value in the initial episode after a wrong initial assertion. Repeated opportunities can qualify. This differs from an explicit correction link. |

Example from the returning-value fixture in relative days. The true path is A on [0,30), B on [30,90), A on [90,1460). A report naming A at day 90 joins the third episode. A classifier joining on the value alone would confuse the two tenures.

## Adapter, audit and manifest fields

The paired text payload has `graphiti` with string `name`, `episode_body`, `source`, `source_description` and UTC `reference_time`. Convert the latter and the source enum with `graphiti_arguments`. The `mem0` object has `messages` with one `role` and `content` pair, `user_id` and `metadata` with `episode` and date-only `published`. Supply an isolated run namespace. Both bodies contain the same dated text.

The audit groups by panel, predicate, family, regime and process factors. Counts are integers. `skills` counts primary draws by accuracy. `repeats` holds probe, later-any, same-episode and independent counts by outcome. Three-element summaries are minimum, median and maximum in days or initial origin counts. `metadata_diagnostic` maps observed-to-predicted binary classes to counts. The validation record reports panel counts, physical documents, slots, disclosures, benchmark counts, cross-split overlap and status.

The manifest records `version`, `split`, `configuration`, `configuration_sha256`, `generator_sha256` by module, `created_at`, interpreter version `python`, `dependencies`, `source`, `limitations`, `seed_commitment`, optional public `seed`, `files` mapping relative paths to SHA-256 and `validation`. The public commitment hashes the complete private evaluation manifest. File hashes cover exact bytes. Generation time is run metadata.
