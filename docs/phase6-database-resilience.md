# Phase 6 — database resilience and failure handling

Branch `phase-6-alternate`, December 6, 2026. Local engineering change only: nothing
was deployed and no shared, hosted or Cloud SQL database was touched. The shared
OpenAPI contract (`docs/openapi.yaml`) and every endpoint's status codes and bodies
are unchanged.

Code: `database()`, `get_db_connection()`, `db_timeout_settings()` and the
`psycopg2.Error` handler in `cra-service/main.py`. Tests:
`cra-service/test_database_resilience.py`. Request correlation for the log events
below comes from the Phase 6 structured logging change
(`cra-service/observability.py`, [operations guide §8](deployment-google-cloud.md#8-monitor-request-latency-errors-and-service-health)).

## Starting point (inspected before the change)

| Area | Before | Gap |
|---|---|---|
| Connections | One psycopg2 connection per `database()` block, closed in `finally`. No pool. | — |
| Startup | Retries, 180 s budget, 5 s connect / 5 s statement / 3 s lock caps. | — |
| Readiness | Read-only `SELECT 1`, 2 s connect, 1 s statement, 500 ms lock; generic 503. | Failure cause not logged. |
| Request path (`database()` with no options — most endpoints) | 5 s connect timeout only. | **No statement, lock or idle-in-transaction limit**; a blocked lock or runaway query could hold a worker thread indefinitely. |
| Cleanup | `with conn:` commit/rollback, then `close()`. | If the connection died, the rollback's `InterfaceError` **replaced the original error**. |
| Logging | DB failures turned into 500 `DATABASE_ERROR` silently. | Operators could not tell outage vs. timeout vs. SQL bug. |

## Changes

1. **Bounded request-path defaults.** Any option a caller does not pass explicitly
   takes a configured, range-checked default. Existing explicit callers (startup,
   readiness, OSV refresh 30 s, Phase 4 3 s, scripts) keep their values.
2. **Server-side abandoned-transaction cleanup.** `idle_in_transaction_session_timeout`
   makes PostgreSQL terminate a session that holds a transaction open but idle
   (e.g. a stuck worker), releasing its locks.
3. **TCP keepalives** (`keepalives=1`, idle 30 s, interval 10 s) so a vanished
   database host on a TCP DSN is detected instead of blocking forever.
4. **Explicit transaction cleanup.** `commit()` on success; on *any* exception
   (including `HTTPException` and commit failures) `rollback()` is attempted; a
   failed rollback is logged and never masks the original exception;
   `close()` always runs.
5. **Sanitized failure logs**, all correlated with the request's `request_id`:

   | Event | Severity | Trigger |
   |---|---|---|
   | `database_connect_failed` | WARNING | Connect refused, timed out, authentication/DNS failure |
   | `database_timeout` (`failure`: `statement_timeout` / `lock_timeout`) | ERROR | SQLSTATE 57014 / 55P03 |
   | `database_connection_lost` | ERROR | Other `OperationalError`/`InterfaceError` mid-transaction |
   | `database_rollback_failed` | WARNING | Rollback after a failure itself failed |
   | `database_error` | ERROR | Any other psycopg2 error reaching the 500 handler (logged once) |

   Fields: `error_type` (class name), `sqlstate`, `elapsed_ms` and the effective
   timeouts. Never the exception message, DSN, host, user, password or SQL values.
   Expected errors such as `UniqueViolation` (→ 409) are not logged as failures.
6. **Fail-fast configuration.** Invalid or out-of-range values stop startup in the
   lifespan hook (before any connection), like the existing `DB_STARTUP_*` checks.

## Configuration

| Variable | Default | Allowed | Applies to |
|---|---|---|---|
| `DB_CONNECT_TIMEOUT_SECONDS` | 5 | 1–30 | Request-path connection establishment |
| `DB_STATEMENT_TIMEOUT_MS` | 15000 | 100–120000 | Each SQL statement |
| `DB_LOCK_TIMEOUT_MS` | 10000 | 100–120000 | Each lock wait (keep below the statement timeout) |
| `DB_IDLE_IN_TRANSACTION_TIMEOUT_MS` | 60000 | 1000–600000 | Server-side kill of abandoned open transactions |

Defaults are generous relative to observed latency (slowest request in the local
808-test run: ~156 ms) so normal operation, `test/reset` TRUNCATE waits and report
generation are not affected. The settings are per-connection session options
(`-c name=value`), not server or role defaults.

## Failure scenarios and behaviour

| Scenario | Behaviour | Recovery |
|---|---|---|
| Database down / unreachable | Connect fails within `DB_CONNECT_TIMEOUT_SECONDS`; API → 500 `DATABASE_ERROR`; `/health/ready` → 503 `{"status":"unavailable"}`; `/health/live` stays 200 | Automatic: the next request opens a fresh connection; no API restart |
| Long/blocked statement | Cancelled by PostgreSQL at the statement timeout; transaction rolled back; 500 | Immediate; no state change was committed |
| Lock contention (e.g. concurrent reset) | Lock wait abandoned at the lock timeout; rolled back; 500 | Retry by the client |
| Worker stalls mid-transaction | Server terminates the idle transaction, releasing its locks for other requests | Automatic |
| Connection dies mid-transaction | Original error propagates (500); rollback failure logged; connection closed | Automatic |
| Invalid timeout configuration | Startup fails with a `ValueError` naming the variable | Fix the environment variable |

SBOM replacement atomicity (REQ-02) is preserved: delete + insert + audit run in
one transaction, so a timeout or disconnect at any point commits nothing.

## Connection pooling decision

There is no connection pool, so a pool-acquisition timeout does not apply. A pool
was **not** introduced: with Cloud Run scaling instances and Cloud SQL connection
limits, per-instance pools need sizing/eviction work and stale-connection handling
that is out of scope, and connection-per-request already guarantees a failed
connection is never reused. Concurrency remains bounded by Starlette's threadpool
and the Cloud Run concurrency setting. Revisit if connection setup latency shows
up in the new `duration_ms` logs.

## Validation results (actually executed, December 6, 2026)

Environment: macOS, Python 3.11, local throwaway PostgreSQL **16.2** (`pgserver`
binaries installed only in a scratch virtualenv, not a project dependency) with a
`cra_test` database, Uvicorn on `127.0.0.1:18080` with the same environment as
`cra-service/docker-compose.test.yml`. Docker was not available on this machine.

- `ruff check`, `ruff format --check` (cra-service, tester-service, scripts) and
  `mypy`: pass.
- New deterministic tests `test_database_resilience.py`: **24 passed**, no DB needed.
- Whole `cra-service` suite including the 395 reset-guarded HTTP acceptance tests
  against the local stack: **808 passed** (baseline before Phase 6: 363 unit
  passed; HTTP tests require `--allow-reset`). After the run `pg_stat_activity`
  showed **0** leftover connections and **0** idle-in-transaction sessions, and no
  `database_*` failure events were logged.
- Live fault injection against the real server (statement 1000 ms, lock 300 ms,
  idle 1000 ms, connect 2 s):

  | Check | Observed |
  |---|---|
  | `SELECT pg_sleep(5)` | `QueryCanceled` SQLSTATE 57014 after **1.005 s**; `database_timeout` logged |
  | Table held `ACCESS EXCLUSIVE` by another session | `LockNotAvailable` 55P03 after **0.306 s** |
  | Transaction left idle 1.6 s | Terminated by server; its lock released (next query succeeded) |
  | Closed port | `OperationalError` in 0.002 s |
  | Unroutable host `10.255.255.1` | `OperationalError` in **2.017 s** (bounded by connect timeout) |
  | Connections before / after | 0 / 0 |
  | Host, port, password in logs | none found |

- Outage and recovery with the API running: release created; PostgreSQL stopped
  → `/health/ready` **503** in 7 ms, `/health/live` **200**, `GET /api/v1/releases/{id}`
  **500** `DATABASE_ERROR` whose `X-Request-Id` matched its `database_connect_failed`
  log line. PostgreSQL restarted (API **not** restarted) → readiness **200** and
  the same release returned **200** with unchanged data.

Not executed here: the Docker Compose CI jobs (including
`scripts/check_startup_schema.py`, which by design refuses to run outside the CI
Compose host `db`, and `scripts/check_release_reset_race.py`), and any Cloud Run /
Cloud SQL test. These run in GitHub Actions on push.

## Remaining limitations

- A database that accepts TCP but whose backend freezes without closing sockets
  is not covered by server-side timeouts; keepalives detect only dead peers (about
  60 s) and do not apply to Unix-socket connections (Cloud SQL connector). Cloud
  Run's probe timeout still marks the instance unready.
- No automatic retry of failed requests: a retried write could double-apply, so
  clients retry; startup alone retries (existing behaviour).
- Timeouts surface as 500 `DATABASE_ERROR`, as the shared contract defines no 503/504
  for these operations; distinguishing them is visible only in logs.
- No circuit breaker: during an outage every request still attempts one bounded
  connection.
- The autograder report store (`autograder/store.py`) has its own fixed timeouts
  and was intentionally not changed.
