# grid-agent-eval-project
The goal is to build a small, tested data warehouse of UK electricity data with an LLM agent on top that answers plain-English questions by writing SQL, and to measure how often the agent gets answers right and why it fails.

So far the agent runs over two DuckDB tables and has been evaluated on 30 questions. The warehouse is the next part of the plan.

## Docs

- [Project](docs/project.md): goals, research questions and steps
- [Architecture](docs/architecture.md): the design and what's built so far
- [Data](docs/data.md): what the data looks like
- [Experiments](docs/experiments.md): plan and results
- [Decisions](docs/decisions.md): design choices and why

## Backlog

Parked ideas:

- Next-day carbon intensity forecast
- Streamlit dashboard
- Docker
- Athena
- Bedrock

Known issues:

- `agent/schema.py` will crash on tables without `period_start_utc`. Fix at the start of Step 3.
- `ingest.load` exits successfully even when raw data is missing. It prints the gap but doesn't fail, so CI only notices if a gold answer changes.
