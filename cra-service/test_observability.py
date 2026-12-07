"""Structured request logs: correlation, latency, failure visibility and redaction.

Requests are driven through the real ASGI stack (middleware, routing, exception
handlers) without a database or network; DB access is replaced where needed.
"""

import asyncio
import json
import logging
import re
from contextlib import contextmanager

import main
import observability
import psycopg2
import pytest


def call(method, path, headers=(), body=b"", query=b""):
    """Run one request through main.app; return (status, headers, body)."""
    sent = []
    messages = [{"type": "http.request", "body": body, "more_body": False}]
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "path": path,
        "raw_path": path.encode(),
        "query_string": query,
        "headers": [(k.lower().encode(), v.encode()) for k, v in headers],
        "client": ("testclient", 50000),
        "server": ("testserver", 80),
        "scheme": "http",
        "root_path": "",
    }

    async def receive():
        if messages:
            return messages.pop(0)
        await asyncio.sleep(3600)  # Client stays connected until the app finishes.

    async def send(message):
        sent.append(message)

    asyncio.run(main.app(scope, receive, send))
    start = next(m for m in sent if m["type"] == "http.response.start")
    response_headers = {k.decode().lower(): v.decode() for k, v in start["headers"]}
    payload = b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body")
    return start["status"], response_headers, payload


@pytest.fixture
def json_logs():
    """Capture lines exactly as the production formatter renders them."""
    lines = []

    class Capture(logging.Handler):
        def emit(self, record):
            lines.append(self.format(record))

    handler = Capture()
    handler.setFormatter(observability.CloudRunJsonFormatter())
    root = logging.getLogger()
    root.addHandler(handler)
    try:
        yield lines
    finally:
        root.removeHandler(handler)


def parsed(lines, event="http_request"):
    entries = [json.loads(line) for line in lines]
    return [entry for entry in entries if entry.get("event") == event]


def failing_database(exc):
    @contextmanager
    def database(**options):
        logging.getLogger("cra.test").warning("about to fail")
        raise exc
        yield  # pragma: no cover

    return database


def test_successful_request_is_logged_with_route_latency_and_correlation(json_logs):
    status, headers, _ = call("GET", "/health/live")
    assert status == 200
    [entry] = parsed(json_logs)
    assert re.fullmatch(r"[0-9a-f]{32}", headers["x-request-id"])
    assert entry["request_id"] == headers["x-request-id"]
    assert entry["severity"] == "INFO" and entry["outcome"] == "success"
    assert entry["method"] == "GET" and entry["route"] == "/health/live"
    assert entry["status"] == 200 and entry["slow"] is False
    assert isinstance(entry["duration_ms"], float) and entry["duration_ms"] >= 0
    http_request = entry["httpRequest"]
    assert http_request["status"] == 200 and http_request["requestMethod"] == "GET"
    assert re.fullmatch(r"[0-9]+\.[0-9]{6}s", http_request["latency"])


def test_route_template_groups_parameterised_paths(json_logs, monkeypatch):
    monkeypatch.setattr(main, "database", failing_database(psycopg2.OperationalError("down")))
    call("GET", "/api/v1/releases/rel-abc123/components")
    [entry] = parsed(json_logs)
    assert entry["route"] == "/api/v1/releases/{releaseId}/components"
    assert entry["path"] == "/api/v1/releases/rel-abc123/components"


@pytest.mark.parametrize("supplied", ["abcdef12", "client-trace:0001.A_b", "x" * 128])
def test_wellformed_inbound_request_id_is_propagated(json_logs, supplied):
    _, headers, _ = call("GET", "/health/live", headers=[("X-Request-Id", supplied)])
    assert headers["x-request-id"] == supplied
    assert parsed(json_logs)[0]["request_id"] == supplied


@pytest.mark.parametrize(
    "supplied", ["", "short", "has space 1234", "x" * 129, 'quote"injection1', "a\tbcdefghij"]
)
def test_unsafe_inbound_request_id_is_replaced(json_logs, supplied):
    _, headers, _ = call("GET", "/health/live", headers=[("X-Request-Id", supplied)])
    assert headers["x-request-id"] != supplied
    assert re.fullmatch(r"[0-9a-f]{32}", headers["x-request-id"])
    assert supplied not in json_logs[0] or supplied == ""


def test_client_error_is_warning_and_body_and_query_are_not_logged(json_logs):
    secret_body = b'{"product": "do-not-log-body", "password": "hunter2-secret"}'
    status, headers, _ = call(
        "POST",
        "/api/v1/releases",
        headers=[("Content-Type", "application/json"), ("Authorization", "Bearer tok-secret")],
        body=secret_body,
        query=b"token=query-secret",
    )
    assert status == 400  # Missing X-User-Id / support_end_date: rejected before any DB access.
    [entry] = parsed(json_logs)
    assert entry["severity"] == "WARNING" and entry["outcome"] == "client_error"
    assert entry["route"] == "/api/v1/releases" and headers["x-request-id"] == entry["request_id"]
    for secret in ("do-not-log-body", "hunter2", "tok-secret", "query-secret", "Authorization"):
        assert secret not in "\n".join(json_logs)


def test_database_failure_is_error_and_correlated_with_inner_logs(json_logs, monkeypatch):
    monkeypatch.setattr(
        main,
        "database",
        failing_database(psycopg2.OperationalError("host=private-db password=leak")),
    )
    status, headers, body = call("GET", "/api/v1/releases/rel-1")
    assert status == 500
    assert json.loads(body)["error"]["code"] == "DATABASE_ERROR"  # Unchanged contract body.
    [entry] = parsed(json_logs)
    assert entry["severity"] == "ERROR" and entry["outcome"] == "server_error"
    inner = [json.loads(line) for line in json_logs if "about to fail" in line]
    assert inner and inner[0]["request_id"] == entry["request_id"] == headers["x-request-id"]
    assert "private-db" not in "\n".join(json_logs) and "leak" not in "\n".join(json_logs)


def test_unhandled_exception_logs_type_only(json_logs, monkeypatch):
    monkeypatch.setattr(main, "database", failing_database(ValueError("dsn=secret-value")))
    with pytest.raises(ValueError):
        call("GET", "/api/v1/releases/rel-1")
    [entry] = parsed(json_logs)
    assert entry["status"] == 500 and entry["severity"] == "ERROR"
    assert entry["error_type"] == "ValueError"
    assert "secret-value" not in "\n".join(json_logs)


def test_slow_requests_are_flagged(json_logs, monkeypatch):
    monkeypatch.setenv("SLOW_REQUEST_THRESHOLD_MS", "0.0001")
    call("GET", "/health/live")
    [entry] = parsed(json_logs)
    assert entry["slow"] is True and entry["severity"] == "WARNING"
    assert entry["outcome"] == "success"


@pytest.mark.parametrize("value", ["0", "-5", "nan", "inf", "fast"])
def test_invalid_slow_threshold_is_rejected(monkeypatch, value):
    monkeypatch.setenv("SLOW_REQUEST_THRESHOLD_MS", value)
    with pytest.raises(ValueError):
        observability.slow_request_threshold_ms()


@pytest.mark.parametrize(
    "header",
    [
        ("X-Cloud-Trace-Context", "0123456789ABCDEF0123456789abcdef/123;o=1"),
        ("traceparent", "00-0123456789abcdef0123456789abcdef-0123456789abcdef-01"),
    ],
)
def test_cloud_trace_is_attached_when_project_is_known(json_logs, monkeypatch, header):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "example-project")
    call("GET", "/health/live", headers=[header])
    [entry] = parsed(json_logs)
    assert entry["logging.googleapis.com/trace"] == (
        "projects/example-project/traces/0123456789abcdef0123456789abcdef"
    )


def test_malformed_trace_header_is_ignored(json_logs, monkeypatch):
    monkeypatch.delenv("GOOGLE_CLOUD_PROJECT", raising=False)
    call("GET", "/health/live", headers=[("X-Cloud-Trace-Context", "not-a-trace\n")])
    [entry] = parsed(json_logs)
    assert "trace_id" not in entry and "logging.googleapis.com/trace" not in entry


def test_formatter_keeps_legacy_json_events_and_their_spacing():
    record = logging.LogRecord(
        "cra.service",
        logging.WARNING,
        __file__,
        1,
        json.dumps({"event": "database_not_ready", "attempt": 1, "attempts": 30}),
        None,
        None,
    )
    line = observability.CloudRunJsonFormatter().format(record)
    # scripts/check_deployment_runtime.py matches this exact substring in container logs.
    assert '"event": "database_not_ready"' in line
    entry = json.loads(line)
    assert entry["severity"] == "WARNING" and entry["attempt"] == 1
    assert entry["message"] == "database_not_ready"


def test_formatter_plain_message_and_exception_type_only():
    try:
        raise psycopg2.OperationalError("password=leaked-in-traceback")
    except psycopg2.OperationalError:
        import sys

        record = logging.LogRecord(
            "cra.test", logging.ERROR, __file__, 1, "plain %s", ("text",), sys.exc_info()
        )
    entry = json.loads(observability.CloudRunJsonFormatter().format(record))
    assert entry["message"] == "plain text" and entry["severity"] == "ERROR"
    assert entry["error_type"] == "OperationalError"
    assert "leaked" not in json.dumps(entry)


def test_configure_logging_is_idempotent():
    root = logging.getLogger()
    before = len(root.handlers)
    observability.configure_logging()
    observability.configure_logging()
    assert len(root.handlers) == before
