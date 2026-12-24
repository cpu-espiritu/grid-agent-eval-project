# CLAUDE.md

A text-to-SQL agent over UK electricity grid data, being extended into a small, tested data warehouse with the agent on top. The core of the project is measuring rigorously how often the agent is right and why it fails.

`data/raw/*.json` -> `ingest` -> `data/grid.duckdb` -> `agent` -> `eval/runs/<run_id>/`

## Commands

Run from the repo root with `.venv` active.

- Install: `pip install -r requirements.txt`
- Ingest: `python -m ingest.fetch && python -m ingest.load`
- Check gold answers: `python -m eval.check_gold`
- Rebuild DB, run gold SQL, save outputs: `python -m eval.run_gold`
- Ask one question: `python -m agent.ask "..." --sql` (`--trace` for the full trace)
- Full evaluation: `python -m eval.run_agent` (selected questions: `--only E05 D03`)
- Run tests: `python -m pytest` (free, no API key)
- Rescore a saved run: `python -m eval.score eval/runs/<run_id>`

`agent.ask` and `eval.run_agent` call the OpenAI API and cost money. There is no linter yet.

## Docs (open only when needed)

- `docs/project.md`: goals, research questions, steps, AWS rules
- `docs/architecture.md`: design and status of each part
- `docs/data.md`: tables, ranges, gaps
- `docs/experiments.md`: experiment plan and every reported number
- `docs/decisions.md`: decision history

## Always

- Never edit test questions or expected answers to improve scores. Report every failure.
- Keep to the current step (see `docs/project.md`). New ideas go in the README Backlog.
- Keep secrets in `.env`. Never hardcode API keys.
- Flag anything that could cost money or run continuously before creating it.
- Don't read these whole: `data/raw/` (query the DuckDB file instead), `notebooks/explore.ipynb` (1.4 MB, extract cell sources), `traces.jsonl` and `eval/gold_outputs.json` (filter by question id).
