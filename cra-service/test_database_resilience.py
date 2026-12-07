"""Bounded DB timeouts, cleanup after failures, readiness and sanitized failure logs.

All failures are simulated deterministically with fake connections, so these tests
need no PostgreSQL server and never touch shared data.
"""

import asyncio
import json

import main
import psycopg2
import pytest
from fastapi import HTTPException
from test_observability import call, json_logs, parsed  # noqa: F401  (fixture reuse)

SECRET = "host=private-db.internal user=cra_app password=do-not-log"


class FakeCursor:
    def __init__(self, conn):
        self.conn = conn

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, query, parameters=None):
        self.conn.calls.append(query)
        if self.conn.execute_error is not None:
            raise self.conn.execute_error

    def fetchone(self):
        return None

    def fetchall(self):
        return []


class FakeConnection:
    def __init__(self, execute_error=None, commit_error=None, rollback_error=None):
        self.execute_error, self.commit_error = execute_error, commit_error
        self.rollback_error = rollback_error
        self.calls, self.events = [], []

    def cursor(self):
        return FakeCursor(self)

    def commit(self):
        self.events.append("commit")
        if self.commit_error is not None:
            raise self.commit_error

    def rollback(self):
        self.events.append("rollback")
        if self.rollback_error is not None:
            raise self.rollback_error

    def close(self):
        self.events.append("close")


@pytest.fixture
def connect(monkeypatch):
    """Replace only the low-level connect; the real database() wrapper is exercised."""
    state = {"options": [], "conn": FakeConnection(), "error": None}

    def fake(**options):
        state["options"].append(options)
        if state["error"] is not None:
            raise state["error"]
        return state["conn"]

    monkeypatch.setattr(main, "get_db_connection", fake)
    return state


def db_events(lines):
    return [entry for entry in map(json.loads, lines) if entry["event"].startswith("database_")]


# --- Configuration -----------------------------------------------------------------


def test_default_request_timeouts_are_bounded(monkeypatch):
    for variable, *_ in main.DB_TIMEOUT_SETTINGS.values():
        monkeypatch.delenv(variable, raising=False)
    assert main.db_timeout_settings() == {
        "connect_timeout": 5,
        "statement_timeout_ms": 15000,
        "lock_timeout_ms": 10000,
        "idle_in_transaction_timeout_ms": 60000,
    }


def test_timeouts_are_configurable(monkeypatch):
    monkeypatch.setenv("DB_CONNECT_TIMEOUT_SECONDS", "3")
    monkeypatch.setenv("DB_STATEMENT_TIMEOUT_MS", "2500")
    monkeypatch.setenv("DB_LOCK_TIMEOUT_MS", "750")
    monkeypatch.setenv("DB_IDLE_IN_TRANSACTION_TIMEOUT_MS", "20000")
    assert main.db_timeout_settings() == {
        "connect_timeout": 3,
        "statement_timeout_ms": 2500,
        "lock_timeout_ms": 750,
        "idle_in_transaction_timeout_ms": 20000,
    }


@pytest.mark.parametrize(
    "variable,value",
    [
        ("DB_CONNECT_TIMEOUT_SECONDS", "0"),
        ("DB_CONNECT_TIMEOUT_SECONDS", "31"),
        ("DB_STATEMENT_TIMEOUT_MS", "0"),
        ("DB_STATEMENT_TIMEOUT_MS", "120001"),
        ("DB_STATEMENT_TIMEOUT_MS", "1.5"),
        ("DB_LOCK_TIMEOUT_MS", "-1"),
        ("DB_LOCK_TIMEOUT_MS", "forever"),
        ("DB_IDLE_IN_TRANSACTION_TIMEOUT_MS", "999"),
    ],
)
def test_unbounded_or_invalid_timeouts_fail_startup(monkeypatch, variable, value):
    monkeypatch.setenv(variable, value)
    with pytest.raises(ValueError, match=variable):
        main.db_timeout_settings()

    async def start():
        async with main.lifespan(main.app):
            pytest.fail("Invalid database timeout configuration was accepted")

    monkeypatch.setattr(main, "init_db", lambda **_: pytest.fail("Must not connect"))
    with pytest.raises(ValueError):
        asyncio.run(start())


def test_defaults_apply_but_explicit_options_win(connect):
    with main.database():
        pass
    with main.database(statement_timeout_ms=1000, lock_timeout_ms=500, read_only=True):
        pass
    default, explicit = connect["options"]
    assert default == main.db_timeout_settings()
    assert explicit["statement_timeout_ms"] == 1000 and explicit["lock_timeout_ms"] == 500
    assert explicit["read_only"] is True and explicit["connect_timeout"] == 5


def test_connection_sets_session_limits_and_keepalives(monkeypatch):
    captured = {}

    def fake_connect(dsn, **kwargs):
        captured.update(kwargs)
        return "connection"

    monkeypatch.setattr(main, "DB_URL", "postgresql://example/db")
    monkeypatch.setattr(main.psycopg2, "connect", fake_connect)
    main.get_db_connection(
        connect_timeout=3,
        statement_timeout_ms=1500,
        lock_timeout_ms=700,
        idle_in_transaction_timeout_ms=9000,
    )
    assert captured["connect_timeout"] == 3
    assert captured["options"] == (
        "-c timezone=UTC -c statement_timeout=1500 -c lock_timeout=700 "
        "-c idle_in_transaction_session_timeout=9000"
    )
    assert captured["keepalives"] == 1 and captured["keepalives_idle"] > 0


# --- Transaction and connection cleanup --------------------------------------------


def test_success_commits_and_closes(connect):
    with main.database() as conn, conn.cursor() as cur:
        cur.execute("SELECT 1")
    assert connect["conn"].events == ["commit", "close"]


@pytest.mark.parametrize(
    "error,kind",
    [
        (
            psycopg2.errors.QueryCanceled("canceling statement due to statement timeout"),
            "statement_timeout",
        ),
        (
            psycopg2.errors.LockNotAvailable("canceling statement due to lock timeout"),
            "lock_timeout",
        ),
    ],
)
def test_timeouts_roll_back_close_and_log(connect, json_logs, error, kind):  # noqa: F811
    connect["conn"] = FakeConnection(execute_error=error)
    with pytest.raises(type(error)):
        with main.database() as conn, conn.cursor() as cur:
            cur.execute("SELECT pg_sleep(60)")
    assert connect["conn"].events == ["rollback", "close"]
    [entry] = db_events(json_logs)
    assert entry["event"] == "database_timeout" and entry["failure"] == kind
    assert entry["severity"] == "ERROR" and entry["statement_timeout_ms"] == 15000


def test_lost_connection_is_not_masked_by_failed_rollback(connect, json_logs):  # noqa: F811
    lost = psycopg2.OperationalError("server closed the connection unexpectedly " + SECRET)
    connect["conn"] = FakeConnection(
        execute_error=lost, rollback_error=psycopg2.InterfaceError("connection already closed")
    )
    with pytest.raises(psycopg2.OperationalError) as raised:
        with main.database() as conn, conn.cursor() as cur:
            cur.execute("INSERT INTO releases VALUES (1)")
    assert raised.value is lost  # The original failure reaches the error handler.
    assert connect["conn"].events == ["rollback", "close"]
    assert [e["event"] for e in db_events(json_logs)] == [
        "database_connection_lost",
        "database_rollback_failed",
    ]
    assert "private-db" not in "\n".join(json_logs) and "do-not-log" not in "\n".join(json_logs)


def test_commit_failure_rolls_back_and_closes(connect):
    connect["conn"] = FakeConnection(commit_error=psycopg2.OperationalError("lost at commit"))
    with pytest.raises(psycopg2.OperationalError):
        with main.database():
            pass
    assert connect["conn"].events == ["commit", "rollback", "close"]


def test_application_errors_roll_back_without_database_failure_logs(connect, json_logs):  # noqa: F811
    with pytest.raises(HTTPException):
        with main.database():
            raise HTTPException(status_code=404)
    with pytest.raises(psycopg2.errors.UniqueViolation):
        with main.database():
            raise psycopg2.errors.UniqueViolation("duplicate key")  # Expected 409 path.
    assert connect["conn"].events == ["rollback", "close", "rollback", "close"]
    assert db_events(json_logs) == []


def test_connect_failure_is_logged_without_details(connect, json_logs):  # noqa: F811
    connect["error"] = psycopg2.OperationalError("could not connect: " + SECRET)
    with pytest.raises(psycopg2.OperationalError):
        with main.database():
            pytest.fail("Body must not run without a connection")
    [entry] = db_events(json_logs)
    assert entry["event"] == "database_connect_failed" and entry["connect_timeout_s"] == 5
    assert entry["error_type"] == "OperationalError" and entry["elapsed_ms"] >= 0
    assert "private-db" not in "\n".join(json_logs) and "password" not in "\n".join(json_logs)


# --- Readiness and HTTP behaviour --------------------------------------------------


def test_readiness_reports_unavailable_when_connect_fails(connect, json_logs):  # noqa: F811
    connect["error"] = psycopg2.OperationalError("timeout expired " + SECRET)
    status, headers, body = call("GET", "/health/ready")
    assert status == 503 and json.loads(body) == {"status": "unavailable"}
    [failure] = db_events(json_logs)
    [request] = parsed(json_logs)
    assert failure["event"] == "database_connect_failed" and failure["connect_timeout_s"] == 2
    assert failure["request_id"] == request["request_id"] == headers["x-request-id"]
    assert request["severity"] == "ERROR" and SECRET not in "\n".join(json_logs)


def test_readiness_reports_unavailable_when_query_times_out(connect):
    connect["conn"] = FakeConnection(execute_error=psycopg2.errors.QueryCanceled("timeout"))
    status, _, body = call("GET", "/health/ready")
    assert status == 503 and json.loads(body) == {"status": "unavailable"}
    assert connect["conn"].events == ["rollback", "close"]
    assert connect["options"][0]["statement_timeout_ms"] == 1000


def test_readiness_recovers_once_database_returns(connect):
    connect["error"] = psycopg2.OperationalError("down")
    assert call("GET", "/health/ready")[0] == 503
    connect["error"] = None
    assert call("GET", "/health/ready")[0] == 200


def test_api_timeout_keeps_contract_error_body(connect, json_logs):  # noqa: F811
    connect["conn"] = FakeConnection(execute_error=psycopg2.errors.QueryCanceled("timeout"))
    status, headers, body = call("GET", "/api/v1/releases/rel-12345678")
    assert status == 500
    assert json.loads(body) == {
        "error": {"code": "DATABASE_ERROR", "message": "Database operation failed"}
    }
    assert [e["event"] for e in db_events(json_logs)] == ["database_timeout"]
    assert connect["conn"].events == ["rollback", "close"]


def test_unexpected_sql_error_is_logged_once_by_handler(connect, json_logs):  # noqa: F811
    connect["conn"] = FakeConnection(execute_error=psycopg2.ProgrammingError("bad SQL " + SECRET))
    status, _, _ = call("GET", "/api/v1/releases/rel-12345678")
    assert status == 500
    [entry] = db_events(json_logs)
    assert entry["event"] == "database_error" and entry["error_type"] == "ProgrammingError"
    assert "private-db" not in "\n".join(json_logs)
