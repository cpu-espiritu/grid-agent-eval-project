# check the agent loop with a fake model that sends scripted replies, so no API key or cost
# run: python -m pytest

import hashlib
import json
from types import SimpleNamespace

import duckdb
import pytest

from agent import config
from agent.agent import Agent, connect
from agent.prompts import PROMPT_V1, PROMPT_V2
from eval.compare import WRONG_WAY

GOOD = {"sql": "SELECT count(*) FROM readings"}
OTHER = {"sql": "SELECT max(value) FROM readings"}
BAD = {"sql": "SELECT missing FROM readings"}
ANSWER = {"answer": 42, "explanation": "test"}


class FakeClient:
    # stands in for OpenAI(): returns the scripted replies in order and keeps the messages it was sent
    def __init__(self, replies):
        self.replies = list(replies)
        self.sent = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, messages, **kwargs):
        self.sent.append(messages[-1]["content"])
        message = SimpleNamespace(content=json.dumps(self.replies.pop(0)))
        return SimpleNamespace(choices=[SimpleNamespace(message=message)], usage=None)


@pytest.fixture
def ask(tmp_path, monkeypatch):
    db = tmp_path / "test.duckdb"
    with duckdb.connect(str(db)) as con:
        con.execute("CREATE TABLE readings AS SELECT 42 AS value, TIMESTAMP '2025-01-01' AS period_start_utc")
    monkeypatch.setattr(config, "DB_PATH", db)

    def run(replies, follow_up):
        client = FakeClient(replies)
        con = connect()
        try:
            return Agent(client=client, con=con, follow_up=follow_up).ask("question"), client
        finally:
            con.close()
    return run


@pytest.mark.parametrize("follow_up", [False, True])
def test_query_then_answer(ask, follow_up):
    result, _ = ask([GOOD, ANSWER], follow_up)
    assert (result["status"], result["answer"], result["n_attempts"]) == ("answered", 42, 1)
    assert result["follow_up"] is follow_up


def test_v1_loop_stops_after_a_successful_query(ask):
    result, client = ask([GOOD, OTHER], follow_up=False)
    assert (result["status"], result["n_attempts"]) == ("no_answer", 1)
    assert client.sent[-1].endswith("Now give your final answer.")


def test_follow_up_query_is_run(ask):
    result, client = ask([GOOD, OTHER, ANSWER], follow_up=True)
    assert (result["status"], result["n_attempts"]) == ("answered", 2)
    assert result["final_sql"] == OTHER["sql"]
    assert "[[42]]" in client.sent[-1]


def test_follow_up_stops_at_the_query_limit(ask):
    result, client = ask([GOOD, OTHER, GOOD, ANSWER], follow_up=True)
    assert (result["status"], result["n_attempts"]) == ("answered", config.MAX_ATTEMPTS)
    assert "Query result:" in client.sent[-1] and "No query attempts left" in client.sent[-1]


@pytest.mark.parametrize("follow_up", [False, True])
def test_retry_after_an_error(ask, follow_up):
    result, client = ask([BAD, GOOD, ANSWER], follow_up)
    assert (result["status"], result["n_attempts"]) == ("answered", 2)
    assert client.sent[1].startswith("Query failed:")


def test_v1_prompt_is_unchanged():
    # v1 has reported results, so its text must never change
    assert hashlib.sha256(PROMPT_V1.encode()).hexdigest() == \
        "9643b4e2c4fea5ccd380f7d55978b9104917f956bbe499250956780a9a1d4df4"


def test_v2_prompt_only_adds_to_v1():
    v1, v2 = PROMPT_V1.splitlines(), PROMPT_V2.splitlines()
    assert len(v2) == len(v1) + 3
    assert [line for line in v2 if line in v1] == v1


@pytest.mark.parametrize("sql, wrong", [
    ("timezone('Europe/London', period_start_utc)", True),
    ("i.period_start_utc AT TIME ZONE 'Europe/London'", True),
    ("timezone('Europe/London', timezone('UTC', period_start_utc))", False),
    ("period_start_utc AT TIME ZONE 'UTC' AT TIME ZONE 'Europe/London'", False),
    ("period_start_utc >= timezone('UTC', timezone('Europe/London', TIMESTAMP '2025-03-30'))", False),
])
def test_wrong_way_timezone_detection(sql, wrong):
    assert bool(WRONG_WAY.search(sql)) is wrong
