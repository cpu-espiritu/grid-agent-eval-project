# Architecture

The target design, with a status for each part: **Built**, **In progress** or **Planned**. Stage details and "done when" criteria are in `project.md`.

## Flow today

`Carbon Intensity API -> data/raw/*.json -> ingest.load -> data/grid.duckdb -> agent -> eval/runs/<run_id>/`

## Stage 1: agent evaluation

| Part | Where | Status | Design |
| --- | --- | --- | --- |
| Raw data cache | `ingest/fetch.py` | Built | Downloads the API in 30-day chunks and skips chunks already on disk |
| Database load | `ingest/load.py` | Built | Rebuilds both DuckDB tables from the raw JSON every time |
| Shared config | `ingest/config.py` | Built | Paths and date range, used by every package |
| Agent | `agent/` | In progress | Plain Python loop, v1 evaluated. Improvements are planned in `experiments.md` |
| Gold check | `eval/check_gold.py`, `eval/run_gold.py` | Built | Confirms the gold SQL still gives the stored expected answers |
| Evaluation | `eval/run_agent.py`, `eval/score.py` | Built | Running and scoring are separate, so saved runs can be rescored without calling the model |

### Agent loop (v1)

1. The system prompt includes a schema description generated from the live database.
2. The model replies in JSON with either `sql` or `answer`.
3. SQL runs on a read-only connection. After an error or empty result the model can try again, up to 3 queries in total.
4. The first query that returns rows ends the loop, and the model must then answer. This causes the "no final answer" failures in `experiments.md`.

### Run records

Each run folder holds `meta.json` (settings, git SHA, hashes of code, prompt, data and questions), `traces.jsonl` (every attempt), `summary.json` (scores) and `failures.csv` (for tagging by hand). The agent only ever sees the question text.

## Later stages

| Part | Stage | Status |
| --- | --- | --- |
| Incremental ingestion | 2 | Planned |
| dbt models and tests, agent re-pointed at them | 2 | Planned |
| pytest, Dockerfile, GitHub Actions (CI and daily ingestion) | 2 | Planned |
| Next-day forecast with walk-forward validation | 3 | Planned |
| Streamlit page | 3 | Planned |
| S3 Parquet, Lambda + EventBridge, Athena + dbt-athena, least-privilege IAM | 4 | Planned |
| Bedrock for the LLM | 4 | Planned (optional) |
