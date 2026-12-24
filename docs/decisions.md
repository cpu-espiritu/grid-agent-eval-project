# Decisions

Running log of design choices, with newest at the bottom. This file was `DECISIONS.md` in the repo root until 2026-12-22.

---

## 1

/generation mix -> `generationmix` long for stability (API adds category e.g fuel) + natural GROUP BY/ranking
Rejected wide because of awkward cross-fuel queries for LLM e.g LLM has to infer column names

## 2

Timezones stored in UTC -> agent will convert to either GMT or BST depending on date

## 3

Fixed the date range (2025-01-01 to 2025-12-31 UTC) whilst building, saved raw JSON for reproducability

## 4

Database is rebuilt from the raw JSON each load, same files -> same database, stage 2 is when we add new data

## 5

Column names have their units, prevents agent from guessing units/timezone incorrectly + API names 'from' and 'to' that would break the SQL queries

## 6

Timestamps with no timezone automatically get UTC, DuckDB would default to laptop timezone causing errors to the agents response

## 7

Seperate raw JSON (source of truth), the build (loader) and ground truth (saved gold SQL results), so accuracy is only dependent on model changes

## 8

Model selected is gpt-6-luna

## 9

A06 reworded (2026-10-11) -> edited before the first commit, new wording ("average difference") changed the meaning to a signed mean but gold answer stayed as mean absolute error. Restored intended meaning: "On average, how far was the forecast carbon intensity from the actual in 2025, in either direction?", gold SQL and expected (9.282) unchanged
Found after first eval run (20261011T1950Z), that run is superseded but kept in eval/runs/ (no deleting runs)
Rejected keeping the wording and accepting the signed answer (0.978), that was the agent's answer so it would move the test towards the model

## 10

2026-12-22: changed the project to a small, tested data warehouse with the text-to-SQL agent on top. The five steps in `project.md` replace the old four stages (entry 4's "stage 2" is from the old plan)
Reason: adds data modelling and cloud work, and lets me test whether better-modelled data helps the agent
Rejected Athena, because DuckDB on S3 keeps the agent's SQL dialect
Parked the forecast and dashboard to protect the scope, along with Docker and Bedrock (README Backlog)

## 11

2026-12-22: tagged commit `6163d6f` as v1, because it is the exact code behind the 87/90 baseline
Rejected tagging `2e3929e`, which contains the run outputs but isn't the commit the runs used

## 12

2026-12-22: pinned the direct dependencies in `requirements.txt` to exact versions, so installs don't change when a new release comes out
Rejected a full `pip freeze`, because the local environment has packages this project doesn't use. Trade-off: indirect dependencies can still change

## 13

2026-12-22: CI runs on every push and pull request, rebuilds the database from the committed raw JSON and runs `eval.check_gold`
Rejected fetching from the API in CI (would fail when the API does), `eval.run_gold` (same comparison, but rewrites `gold_outputs.json`) and running the agent (costs money, needs a key, varies between runs)
CI shows that the data and gold answers reproduce, not that the agent is accurate

## 14

2026-12-24: agent SQL can no longer touch local files. `connect()` turns off file and network access and locks the settings, and `run_sql()` accepts only a single `SELECT`
Reason for both: with the settings alone, `COPY` with `USE_TMP_FILE false` still overwrote the open database file, even on a read-only connection
Rejected searching the SQL text for bad keywords, because it is easy to get around
Tests use pytest and were committed before the fix, so CI was seen failing (9 failed, 4 passed) and then passing (13 passed)

## 15

2026-12-24: E2 and E3 get 10 runs per version, with a fresh v1 control, all run side by side from the same commit
Reason: v1 failed only 3 of 90, so three runs can't separate a real improvement from luck. The October runs also used older agent code
Rejected three runs per version, and comparing with the old 87/90 directly
The rule for adopting a change was written in `experiments.md` before any runs
