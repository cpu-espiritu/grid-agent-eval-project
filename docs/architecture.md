# Architecture

The target design, with a status for each part: **Built**, **In progress** or **Planned**. Step details and "done when" criteria are in `project.md`.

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

### File access

The read-only connection doesn't stop SQL from touching files, so agent SQL has two more limits:

- `connect()` turns off DuckDB's file and network access and locks the settings. This stops a query reading other files, such as `.env`.
- `run_sql()` accepts only a single `SELECT`. This is needed because DuckDB still lets `COPY` overwrite the open database file.

A `SELECT` can still read the raw bytes of the database file itself, which holds only data the agent can already query. `tests/test_file_access.py` covers the attacks and runs in CI.

### Run records

Each run folder holds `meta.json` (settings, git SHA, hashes of code, prompt, data and questions), `traces.jsonl` (every attempt), `summary.json` (scores) and `failures.csv` (for tagging by hand). The agent only ever sees the question text.

## Next steps

| Part | Step | Status |
| --- | --- | --- |
| v1 tag and pinned versions | 1a | Built |
| GitHub Actions CI (`.github/workflows/ci.yml`): rebuild the database, run the gold check and tests | 1b | Built |
| File access blocked for agent SQL, with a test | 1c | Built |
| Follow-up queries (E2) and UTC to UK time (E3) | 1d | Planned |
| Full README | 1e | Planned |
| Snapshots: Elexon BM unit list, 48-hour carbon forecast | 2 | Planned |
| Elexon sources: generation by fuel, system prices, BM units | 3 | Planned |
| dbt star schema: intensity, generation and price facts; date, settlement period, fuel and BM unit dimensions | 3 | Planned |
| S3 storage, with DuckDB reading from it | 4 | Planned |
| Lambda, EventBridge Scheduler and failure alert | 4 | Planned |
| About 100 harder questions, a third held back | 5 | Planned |
| MLflow tracking, and comparison of raw tables, star schema and documented star schema | 5 | Planned |
