---
paths:
  - "ingest/**"
  - "data/**"
  - "notebooks/**"
---

# Data rules

- Raw JSON in `data/raw/` is the source of truth. The database is fully rebuilt from it, so never edit `data/grid.duckdb` by hand.
- Store timestamps as naive UTC. Questions and answers use UK local time.
- Put units and timezone in column names, e.g. `actual_gco2_per_kwh`, `period_start_utc`.
- `data/raw/` is tracked but also gitignored, so new raw files need `git add -f`.
- If the data or schema changes, update `docs/data.md` and run `python -m eval.check_gold`.
- Notebooks: ask the user to save first, then change only the target cells.
