---
paths:
  - "agent/**"
---

# Agent rules

- Keep the agent a plain Python loop with no frameworks.
- Open the database read-only.
- Record every setting that can affect an answer in the trace (`Agent.settings`).
- Any prompt change bumps `PROMPT_VERSION` in `agent/prompts.py`. Never overwrite a version after seeing its results.
- `PROMPT_VERSION` doesn't cover loop changes. Describe those in `docs/experiments.md`; `agent_code_sha256` in `meta.json` identifies the code.
- The schema prompt is generated from the live database. Don't hand-write it.
- Never give the agent gold SQL or expected answers.
