# Project

## Goal

A small, tested data warehouse of UK electricity grid data, with a text-to-SQL agent on top that answers plain-English questions. The core of the project is still measuring rigorously how often the agent is right and why it fails.

It started as an LLM agent over two tables. That version is the v1 baseline in `experiments.md`.

## Research questions

1. How often is the agent right, and how much does that vary between identical runs?
2. Which failures dominate, and which come from the loop design rather than the SQL?
3. Does a star schema, with or without documentation, change accuracy compared with the raw tables?

## Steps

Current: Step 1, next part is 1a.

### Step 1: Publish and repair (current)

- 1a: tag the current agent as v1, pin versions (DuckDB 1.5.6, which the baseline runs used)
- 1b: GitHub Actions CI on every push: rebuild the database and run the gold check, no API key needed
- 1c: block file access from agent SQL, with a test that proves it
- 1d: run E2 (follow-up queries) and E3 (UTC to UK time) from `experiments.md`, separately
- 1e: full README with how to run and results
- Done when: a stranger can clone and run it, CI is green, file-access attacks fail, and new scores are reported beside 87/90

### Step 2: Snapshots

- Save the Elexon BM unit list when it changes, and the 48-hour carbon forecast daily with an `as_of` time
- Done when: 7 days are saved, and an unchanged list creates no new version

### Step 3: dbt star schema

- Add Elexon generation by fuel, system prices and BM units
- Facts: intensity, generation, price. Dimensions: date, settlement period, fuel, BM unit
- Done when: dbt build passes, 30 March 2025 has 46 periods, 26 October 2025 has 50, and the original gold check is unchanged

### Step 4: AWS

- S3, Lambda, EventBridge Scheduler, failure alert, DuckDB reading from S3
- Done when: rerunning a day adds no rows, a missed day repairs itself, and a broken run emails me

### Step 5: Evaluation

- About 100 harder questions with a third held back, MLflow tracking, then compare raw tables, star schema and documented star schema
- Done when: the README states one decision that came from comparing logged runs on the same questions

### Possible later

PySpark benchmark and Databricks, then a Power BI report.

## AWS rules

- Serverless and pay-per-use only. Stay on the AWS Free plan, with a $1 budget alert set on day one.
- No RDS, Redshift or always-on EC2.
- Flag anything that runs continuously or could cost money before creating it.
