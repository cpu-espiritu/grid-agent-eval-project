# compare saved runs of different agent versions on the same questions, without calling the model
# runs are grouped by prompt version and follow_up setting; the control is prompt v1 without follow-ups
# intervals resample questions, not answers: repeated answers to one question aren't independent
# run: python -m eval.compare eval/runs/<run_id> eval/runs/<run_id> ...

import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

from eval.check_gold import load_questions
from eval.score import BOOTSTRAP_SAMPLES, BOOTSTRAP_SEED, score_answer

CONTROL = "v1"
SAME_ACROSS_RUNS = ["raw_data_sha256", "questions_sha256", "duckdb_version"]

# a period column passed straight to Europe/London, without saying it is UTC first
_COLUMN = r"(?:\w+\.)?period_(?:start|end)_utc"
WRONG_WAY = re.compile(
    rf"timezone\(\s*'Europe/London'\s*,\s*{_COLUMN}\s*(?:::\s*TIMESTAMP\s*)?\)"
    rf"|{_COLUMN}\s*(?:::\s*TIMESTAMP\s*)?\)?\s*AT\s+TIME\s+ZONE\s+'Europe/London'", re.IGNORECASE)


def version_of(settings):
    # runs from before the follow_up setting existed used the v1 loop
    return settings["prompt_version"] + ("-followup" if settings.get("follow_up", False) else "")


def load_run(run_dir, questions):
    meta = json.loads((run_dir / "meta.json").read_text())
    traces = [json.loads(line) for line in (run_dir / "traces.jsonl").read_text().splitlines()]
    if meta["subset"] or sorted(t["id"] for t in traces) != sorted(questions):
        sys.exit(f"{run_dir.name}: not a complete run of all {len(questions)} questions")
    answers = {}
    for t in traces:
        answers[t["id"]] = {
            "correct": score_answer(t["answer"], questions[t["id"]])[0],
            "answer": t["answer"],
            "status": t["status"],
            "wrong_way_sql": [a["sql"] for a in t["attempts"] if WRONG_WAY.search(str(a["sql"]))],
            "n_attempts": t["n_attempts"],
            "usage": t["usage"],
        }
    return {"name": run_dir.name, "meta": meta, "answers": answers}


def interval(per_question):
    # 95% percentile bootstrap of the mean over questions
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(per_question)
    means = sorted(sum(rng.choices(per_question, k=n)) / n for _ in range(BOOTSTRAP_SAMPLES))
    return means[int(0.025 * BOOTSTRAP_SAMPLES)], means[int(0.975 * BOOTSTRAP_SAMPLES) - 1]


def question_accuracy(runs, ids):
    return [sum(r["answers"][i]["correct"] for r in runs) / len(runs) for i in ids]


def report(version, runs, questions, control):
    ids = list(questions)
    answers = [a for r in runs for a in r["answers"].values()]
    correct = sum(a["correct"] for a in answers)
    per_run = [sum(a["correct"] for a in r["answers"].values()) for r in runs]
    accuracy = question_accuracy(runs, ids)
    lo, hi = interval(accuracy)

    print(f"\n=== {version}: {len(runs)} runs")
    print(f"accuracy: {correct}/{len(answers)} = {correct / len(answers):.1%}  (95% CI {lo:.1%} to {hi:.1%})  "
          f"per run {min(per_run)} to {max(per_run)} of {len(ids)}")
    if control and version != CONTROL:
        diffs = [a - b for a, b in zip(accuracy, question_accuracy(control, ids))]
        lo, hi = interval(diffs)
        print(f"difference from {CONTROL}: {sum(diffs) / len(diffs):+.1%}  (95% CI {lo:+.1%} to {hi:+.1%})")

    by_category = defaultdict(list)
    for r in runs:
        for i, a in r["answers"].items():
            by_category[questions[i]["category"]].append(a["correct"])
    print("by category:", {c: f"{sum(v)}/{len(v)}" for c, v in by_category.items()})
    print(f"no final answer: {sum(a['status'] == 'no_answer' for a in answers)}/{len(answers)}   "
          f"wrong-way timezone SQL: {sum(bool(a['wrong_way_sql']) for a in answers)}/{len(answers)}")
    print(f"mean SQL attempts: {sum(a['n_attempts'] for a in answers) / len(answers):.2f}   "
          f"tokens: {sum(a['usage']['input_tokens'] for a in answers):,} in / "
          f"{sum(a['usage']['output_tokens'] for a in answers):,} out")

    print("failures:")
    for r in runs:
        for i, a in r["answers"].items():
            if not a["correct"]:
                note = "  wrong-way timezone SQL" if a["wrong_way_sql"] else ""
                print(f"  {i}  {r['name']}  {a['status']}  got={json.dumps(a['answer'], default=str)}{note}")


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python -m eval.compare eval/runs/<run_id> ...")
    questions = {q["id"]: q for q in load_questions()}
    runs = [load_run(Path(d), questions) for d in sys.argv[1:]]

    # refuse to compare runs that differ in anything except the version
    first = runs[0]["meta"]
    for r in runs:
        for key in SAME_ACROSS_RUNS:
            if r["meta"][key] != first[key]:
                sys.exit(f"{r['name']}: {key} differs from {runs[0]['name']}")
        for key in ("model", "temperature", "max_attempts"):
            if r["meta"]["settings"][key] != first["settings"][key]:
                sys.exit(f"{r['name']}: {key} differs from {runs[0]['name']}")
    if len({r["meta"]["agent_code_sha256"] for r in runs}) > 1:
        print("note: these runs used different agent code")

    versions = defaultdict(list)
    for r in runs:
        errors = [i for i, a in r["answers"].items() if a["status"] == "api_error"]
        if errors:
            print(f"INVALID, not counted: {r['name']} has API errors on {errors}")
        else:
            versions[version_of(r["meta"]["settings"])].append(r)

    for version in sorted(versions, key=lambda v: (v != CONTROL, v)):
        report(version, versions[version], questions, versions.get(CONTROL))


if __name__ == "__main__":
    main()
