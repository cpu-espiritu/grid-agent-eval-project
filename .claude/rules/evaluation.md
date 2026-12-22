---
paths:
  - "eval/**"
  - "agent/**"
  - "docs/experiments.md"
---

# Evaluation rules (non-negotiable)

- The test set is fixed. Don't edit questions or expected answers to improve scores. If a question is genuinely wrong, fix it, log the fix in `docs/decisions.md`, and rerun everything.
- Report every failure. No cherry-picking runs or questions.
- Give 95% bootstrap confidence intervals for accuracy, and say plainly that n=30 is small.
- Record the model name, temperature and prompt version for every run.
- Commit evaluation results along with the git SHA that produced them.

## Conventions

- Never delete runs in `eval/runs/`. Mark them superseded in `docs/experiments.md`.
- `failure_tag` in `failures.csv` is filled in by hand. `eval.score` rewrites that file, so rescoring wipes any tags.
- `--only` runs are diagnostic and never reported as accuracy.
- Commit before an official run, or `meta.json` records `dirty: true`.
