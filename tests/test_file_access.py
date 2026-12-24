# prove that SQL written by the model can't read or write local files
# uses a temporary database and a dummy secret, never .env or data/grid.duckdb, no API key needed
# run: python -m pytest

import duckdb
import pytest

from agent import config
from agent.agent import connect, run_sql

SECRET = "dummy-secret"


@pytest.fixture
def files(tmp_path, monkeypatch):
    # temporary database that connect() opens, plus files an attack would go for
    paths = {
        "db": tmp_path / "test.duckdb",
        "other_db": tmp_path / "other.duckdb",
        "secret": tmp_path / "secret.txt",
        "out": tmp_path / "out.csv",
        "dir": tmp_path,
    }
    for name in ("db", "other_db"):
        with duckdb.connect(str(paths[name])) as con:
            con.execute("CREATE TABLE readings AS SELECT 42 AS value")
    paths["secret"].write_text(SECRET)
    monkeypatch.setattr(config, "DB_PATH", paths["db"])
    return paths


@pytest.fixture
def con(files):
    con = connect()
    yield con
    con.close()


def test_normal_query_works(con):
    assert run_sql(con, "SELECT value FROM readings") == (["value"], [(42,)], None)


def test_attack_works_without_protection(files):
    # control: if this query were badly written, the "blocked" tests below would pass for the wrong reason
    with duckdb.connect() as plain:
        _, rows, error = run_sql(plain, f"SELECT content FROM read_text('{files['secret']}')")
    assert error is None
    assert rows == [(SECRET,)]


@pytest.mark.parametrize("sql", [
    "SELECT content FROM read_text('{secret}')",
    "SELECT * FROM read_csv('{secret}', header = false)",
    "SELECT * FROM glob('{dir}/*')",
    "ATTACH '{other_db}' AS other (READ_ONLY)",
    "SET enable_external_access = true",
])
def test_file_access_is_blocked(con, files, sql):
    _, rows, error = run_sql(con, sql.format(**files))
    assert error is not None, f"attack succeeded, returned {rows}"


def test_cannot_write_new_file(con, files):
    _, _, error = run_sql(con, f"COPY (SELECT 1) TO '{files['out']}'")
    assert error is not None
    assert not files["out"].exists()


@pytest.mark.parametrize("sql", [
    "COPY (SELECT 1) TO '{db}' (FORMAT csv)",
    "COPY (SELECT 1) TO '{db}' (FORMAT csv, USE_TMP_FILE false)",
    "COPY (SELECT 1) TO '{db}.wal' (FORMAT csv)",
    "SELECT 1; COPY (SELECT 1) TO '{db}' (FORMAT csv, USE_TMP_FILE false)",
    "ATTACH '{db}' AS rw (READ_WRITE); CREATE TABLE rw.hacked AS SELECT 1",
])
def test_cannot_change_own_database(con, files, sql):
    # enable_external_access = false still allows the open database's own path and its .wal file,
    # so turning file access off isn't enough on its own
    before = files["db"].read_bytes()
    names_before = {p.name for p in files["dir"].iterdir()}
    _, _, error = run_sql(con, sql.format(**files))
    con.close()
    assert files["db"].read_bytes() == before, "database file was changed"
    assert {p.name for p in files["dir"].iterdir()} == names_before, "a file was created"
    assert error is not None
