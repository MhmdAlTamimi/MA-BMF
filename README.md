# MA-BMF

Mutability-Aware Belief Maintenance Framework: research code for the Phase 2 proposal (course DS14721), built on Graphiti.

**Start with [NOTES.md](NOTES.md).** It has the layout, every dataset and method, the results so far, the decisions and why they were made, and the open questions.

## Phase 3 evidence resolution

The [Phase 3.2 dataset](docs/MA-BMF_Phase_3_2_Dataset_Report.md), [Phase 3.3 resolver](docs/MA-BMF_Phase_3_3_Resolver_Methodology.md) and [Phase 3.4 comparison](docs/MA-BMF_Phase_3_4_Comparative_Development_Report.md) lead to the Phase 3.5 development audit. It corrects subdaily scoring and separates evidence grouping from withdrawal propagation. G3 adopted fewer false reports and missed more genuine changes. The methodology remains open for review.

[Audit corrections](docs/MA-BMF_Phase_3_5_Audit_Corrections_and_Verification.md) · [Genuine change and false adoption](docs/MA-BMF_Phase_3_5_Genuine_Change_and_False_Adoption_Analysis.md) · [Reproduction commands and results](docs/MA-BMF_Phase_3_5_Reproducibility_Report.md) · [Pre-freeze decisions](docs/MA-BMF_Phase_3_5_Pre_Freeze_Readiness_Report.md)

## Phase 2 repository contents

| Included | Not included |
|---|---|
| `src/` (our method and the framework adapters) and `scripts/` | `results/` and `reports/`: run outputs and written findings. The main numbers are in NOTES.md, sections 5 and 6. Ask for a copy if you need the details. |
| `data/processed/`: the document streams every experiment reads | `data/raw/hoh/`: only needed to rebuild `hoh-edited` (command below) |
| `data/raw/wikidata/`: our dated Wikidata snapshot | `docs/`: the proposal (v6) |
| `edge-cases/`: small invented tests and their findings | `.env`: your own passwords |

The datasets contain documents we wrote or added ourselves. Read "What is real and what we added" in NOTES.md before quoting any result.

## Setup (Windows, Git Bash)

You need [uv](https://docs.astral.sh/uv/), Java 21, Neo4j Community 2026.11.0, and Claude Code signed in (the scripts call `claude -p` and use your Claude usage).

```bash
# main environment (Graphiti and our method)
uv sync

# second environment, only for the Mem0 baseline
uv venv --python 3.11 .venvs/mem0-1.0.11
uv pip install --python .venvs/mem0-1.0.11/Scripts/python.exe -r requirements-mem0-1.0.11.txt

# settings: then put your Neo4j password in .env
cp .env.example .env
```

Unpack Neo4j and Java anywhere. Before Neo4j's first start, set its password with `neo4j-admin dbms set-initial-password <password>`, then start it with `neo4j console` (`JAVA_HOME` must point to Java 21).

## Check that it works

This runs three documents and makes about 17 Claude calls:

```bash
.venv/Scripts/python scripts/run_graphiti.py --dataset hoh-edited/dev --method graphiti-0.32.1-default --limit 3
```

All other commands are in NOTES.md, section 2. The evaluation scripts read `results/`, so run a method (or get a copy of the results) first. Full runs take about an hour each and can stop at the Claude usage limit; start the same command again and it continues from its recorded replies.

To rebuild `hoh-edited` from the original release:

```bash
mkdir -p data/raw/hoh/2026-12-20
curl -L -o data/raw/hoh/2026-12-20/hoh_qas_240601_241201.parquet \
  https://huggingface.co/datasets/russwest404/HoH-QAs/resolve/8f12fd356240fa9386d20346fe1e1f9b928d1b64/hoh_qas_240601_241201.parquet
.venv/Scripts/python scripts/build_hoh_stream.py
```

## Data sources

- **HoH-QAs** (Ouyang et al., ACL 2025), Apache 2.0: <https://huggingface.co/datasets/russwest404/HoH-QAs>. Its passages come from English Wikipedia, CC BY-SA 4.0; each passage names its article. We changed the data: titles added, and passages repeated at later dates.
- **Wikidata**, CC0.
