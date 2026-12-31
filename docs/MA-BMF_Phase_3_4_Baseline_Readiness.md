# MA-BMF Phase 3.4 — External baseline readiness

The Phase 2 methodology selects Graphiti and Mem0. The present study compares structured policies. For the academic submission, use one shared text experiment with those two external baselines and the approved resolver. The [dataset report](MA-BMF_Phase_3_2_Dataset_Report.md) identifies the frozen 18-history benchmark. Its development subset has 352 documents. The protected subset's public commitment reports 294 documents. Use only the approved subset and the same denominators for every method.

## Existing adapter and blockers

The [paired adapter](../experiments/phase3/adapters.py) prepares identical text bodies, including dates, provenance and visible links. Graphiti needs its text enum and a UTC reference timestamp. Mem0 receives the body as a user message and publication metadata. The historical runners load truth-bearing records and have different readout code. Use the clean adapter payloads in a dedicated harness. Preserve separate evaluator files.

- [ ] Provision Graphiti 0.32.1 and the separate Mem0 1.0.11 graph environment, with pinned dependencies. The main project's 2.2.1 Mem0 setup is a different implementation.
- [ ] Configure Neo4j with isolated graph namespaces and local storage, authenticated Claude CLI, compatible embedding model and the provider settings recorded in the [method registry](../src/mabmf/methods.py). Verify cache identity and record errors, retries and token use.
- [ ] Smoke-test one chronological development history with fresh state in each method. Confirm that duplicate documents, invalidated edges and competing values are read consistently. Measure extraction and call cost before committing to the study.

## Shared protocol

- [ ] Fix the selected slot list, original document order and text hashes. Give each system the same evidence prefix. Keep separate state for each history, using distinct graph groups and Mem0 user IDs and stores. Never carry a previous method's memory into another history.
- [ ] Ingest by learning time. Retain publication and reference dates as content and metadata. Process same-time documents in the frozen order, then read at the common scheduled time. Do not provide future corrections or hidden transitions.
- [ ] Use the same text with a documented extraction pipeline for MA-BMF. Score extraction, entity resolution, time interpretation and provenance separately from downstream decisions. Retain an optional frozen shared-extraction experiment for the mechanisms.
- [ ] Freeze a common current-state readout. Normalize public entity and predicate aliases, filter explicitly invalidated values, represent missing answers as unresolved and report multiple incompatible answers separately. Record how a restored relation is recognized. Keep source reports separate from graph deltas.
- [ ] Check withdrawal, correction, future activation and late copies on authored fixtures. The process subset lacks many of these conditions. Report unsupported features and count their effects rather than silently dropping affected cases.
- [ ] Record post-report outputs and daily served states. Use a common local reconstruction from stored changes where feasible. Daily reads over 18 histories require 26,280 checkpoints per method. Generating a new answer for every checkpoint has a different cost profile.
- [ ] Use identical time denominators, report-level adoption, detection, 90-day recall, recovery, unresolved time and final-state metrics. Preserve observed intermediate decisions and re-query after expiry. Measure wall time, provider calls, tokens, local computation, storage and failures.
- [ ] Freeze code, versions, cost limits, eligibility, readout, evaluator and custody before opening protected inputs. Run all methods under one approved plan and release paired outputs together.

The [Graphiti runner](../scripts/run_graphiti.py) and [Mem0 runner](../scripts/run_mem0.py) provide integration references. The [Wikidata evaluator](../scripts/evaluate_wikidata.py) uses name matching and graph reconstruction. Existing historical results concern different streams and cannot establish relative performance here. The paired payload format has been tested. Live ingestion and common readout remain open.
