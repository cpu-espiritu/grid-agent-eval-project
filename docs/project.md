# Project

## Goal

An LLM agent that answers plain-English questions about UK electricity grid data by writing SQL. The core of the project is measuring rigorously how often it's right and why it fails. It will then grow into an automated pipeline (dbt, Docker, CI, AWS).

## Research questions

1. How often is the agent right, and how much does that vary between identical runs?
2. Which failures dominate, and which come from the loop design rather than the SQL?
3. Does pointing the agent at dbt models change accuracy compared with the Stage 1 tables?
4. Does a simple model beat a seasonal-naive forecast of next-day carbon intensity?

## Stages

Current: Stage 1, improving the agent after the v1 runs.

1. Agent evaluation
   - Load 2–3 tables into DuckDB
   - I'll write a fixed 30-question test set (question, gold SQL, expected answer), covering easy, aggregation, joins, date handling and ambiguous questions
   - Build the agent as a plain Python loop with no frameworks: schema + question -> SQL -> execute -> answer
   - Evaluate against expected answers and tag every failure: wrong table, wrong filter, invented column, date handling, misread question
   - Done when: clone → one command → reproduces the accuracy figure

2. Local pipeline
   - Incremental ingestion
   - dbt models (staging → cleaned → analysis-ready) with dbt tests
   - Re-point the agent at the dbt models and compare with Stage 1
   - pytest
   - Dockerfile
   - GitHub Actions running CI on push plus a daily ingestion
   - Done when: CI is green, the pipeline updates daily and the eval reruns in one command

3. Forecast + dashboard
   - Seasonal-naive vs simple-model forecast of next-day carbon intensity, with walk-forward validation
   - One Streamlit page
   - Done when: the dashboard runs from the Docker container

4. AWS
   - S3 Parquet, Lambda + EventBridge, Athena + dbt-athena, least-privilege IAM
   - Optionally Bedrock for the LLM
   - Done when: the pipeline runs daily on AWS with no manual steps

## AWS rules

- Serverless and pay-per-use only. Stay on the AWS Free plan, with a $1 budget alert set on day one.
- No RDS, Redshift or always-on EC2.
- Flag anything that runs continuously or could cost money before creating it.
