"""Structured logging and request correlation for Cloud Run.

Every log line is a single JSON object on stdout. Cloud Run's logging agent maps
``severity``, ``message``, ``httpRequest`` and ``logging.googleapis.com/trace``
to the matching LogEntry fields; every other key stays in ``jsonPayload`` where
it can be filtered (for example ``jsonPayload.outcome="server_error"``).

Only request metadata is logged: never request/response bodies, SBOM contents,
query strings, credentials or database exception text.
"""

import contextvars
import datetime
import json
import logging
import math
import os
import re
import sys
import uuid
from typing import Any

REQUEST_ID_HEADER = "X-Request-Id"
# A caller-supplied ID is propagated only when it is short and plainly safe to log.
_SAFE_REQUEST_ID = re.compile(r"[A-Za-z0-9._:-]{8,128}")
_CLOUD_TRACE = re.compile(r"([0-9a-fA-F]{32})(?:/[0-9]+)?(?:;o=[01])?")
_TRACEPARENT = re.compile(r"[0-9a-f]{2}-([0-9a-f]{32})-[0-9a-f]{16}-[0-9a-f]{2}")
_SEVERITY = {
    logging.DEBUG: "DEBUG",
    logging.INFO: "INFO",
    logging.WARNING: "WARNING",
    logging.ERROR: "ERROR",
    logging.CRITICAL: "CRITICAL",
}

_request_context: contextvars.ContextVar[dict[str, str] | None] = contextvars.ContextVar(
    "cra_request_context", default=None
)


def slow_request_threshold_ms() -> float:
    """Requests at or above this duration are logged as WARNING with ``slow: true``."""
    value = float(os.getenv("SLOW_REQUEST_THRESHOLD_MS", "1000"))
    if not math.isfinite(value) or value <= 0:
        raise ValueError("SLOW_REQUEST_THRESHOLD_MS must be a positive finite number")
    return value


def request_id_from(headers) -> str:
    """Propagate a well-formed inbound ID, otherwise generate a new one."""
    supplied = headers.get(REQUEST_ID_HEADER)
    if supplied and _SAFE_REQUEST_ID.fullmatch(supplied):
        return supplied
    return uuid.uuid4().hex


def trace_id_from(headers) -> str | None:
    """Extract the trace ID Cloud Run's front end adds, so app logs nest under it."""
    match = _CLOUD_TRACE.fullmatch(headers.get("X-Cloud-Trace-Context", "").strip())
    if match:
        return match.group(1).lower()
    match = _TRACEPARENT.fullmatch(headers.get("traceparent", "").strip())
    return match.group(1) if match else None


def bind_request(request_id: str, trace_id: str | None) -> contextvars.Token:
    context = {"request_id": request_id}
    if trace_id:
        context["trace_id"] = trace_id
    return _request_context.set(context)


def unbind_request(token: contextvars.Token) -> None:
    _request_context.reset(token)


def current_request_id() -> str | None:
    context = _request_context.get()
    return context["request_id"] if context else None


def outcome_for(status: int) -> str:
    if status >= 500:
        return "server_error"
    if status >= 400:
        return "client_error"
    return "success"


def severity_for(status: int, slow: bool) -> int:
    if status >= 500:
        return logging.ERROR
    if status >= 400 or slow:
        return logging.WARNING
    return logging.INFO


class CloudRunJsonFormatter(logging.Formatter):
    """Render records as one-line JSON understood by Cloud Logging."""

    def format(self, record: logging.LogRecord) -> str:
        message = record.getMessage()
        payload: dict[str, Any] = {
            "severity": _SEVERITY.get(record.levelno, "DEFAULT"),
            "time": datetime.datetime.fromtimestamp(record.created, datetime.timezone.utc)
            .isoformat()
            .replace("+00:00", "Z"),
            "logger": record.name,
        }
        fields = getattr(record, "fields", None)
        if isinstance(fields, dict):
            payload.update(fields)
        else:
            # Existing call sites log json.dumps({...}); keep those keys top-level.
            try:
                parsed = json.loads(message)
            except ValueError:
                parsed = None
            if isinstance(parsed, dict):
                payload.update(parsed)
            else:
                payload["message"] = message
        payload.setdefault("message", payload.get("event", ""))
        context = _request_context.get()
        if context:
            payload.setdefault("request_id", context["request_id"])
            trace_id = context.get("trace_id")
            project = os.getenv("GOOGLE_CLOUD_PROJECT")
            if trace_id and project:
                payload["logging.googleapis.com/trace"] = f"projects/{project}/traces/{trace_id}"
            elif trace_id:
                payload.setdefault("trace_id", trace_id)
        if record.exc_info and record.exc_info[0] is not None:
            # Exception class only: messages and tracebacks can contain DSNs/SQL values.
            payload.setdefault("error_type", record.exc_info[0].__name__)
        # Default separators keep "key": "value" spacing that existing log checks match.
        return json.dumps(payload, default=str)


def configure_logging(level: int = logging.INFO) -> None:
    """Install the JSON formatter on the root logger once (idempotent)."""
    root = logging.getLogger()
    for handler in root.handlers:
        if isinstance(handler.formatter, CloudRunJsonFormatter):
            return
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(CloudRunJsonFormatter())
    root.addHandler(handler)
    root.setLevel(level)


def log_event(logger: logging.Logger, level: int, event: str, **fields: Any) -> None:
    logger.log(level, event, extra={"fields": {"event": event, "message": event, **fields}})
