# Team 2 operations and grader runbook

Team 2, Pod J · December 4, 2026 · shared CRA API 1.1.0 · course test interface 0.4.2

## Identify the system

The registered [system](https://cra-phase3-api-456725640364.us-central1.run.app/docs) serves the domain API and the system role. The separate [tester](https://cra-phase3-tester-456725640364.us-central1.run.app/test) drives an approved system over HTTP. Both run in us-central1. The [deployment record](evidence/deployment.json) joins service traffic to a ready revision, image digest and Artifact Registry commit tag. The two services share a Cloud SQL instance. Application records live in `cra_grading` and test sessions in `cra_autograder`. A domain reset clears the former's grading state. The [data-flow diagram](data-flow.svg) shows the boundaries.

## Run independently on a disposable local system

Use Python 3.11, Git and Docker Compose v2. These Bash commands run from the repository root. Use a free loopback port and an unused Compose project name. A new project gets a separate database volume.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r cra-service/requirements-dev.txt
export COMPOSE_PROJECT_NAME="cra-p6-$(date +%s)"
export TEST_API_PORT=18080
export BASE_URL="http://127.0.0.1:$TEST_API_PORT"
docker compose -f cra-service/docker-compose.test.yml up --build -d --wait
python -m pytest cra-service --base-url "$BASE_URL" --allow-reset \
  --tested-commit "$(git rev-parse HEAD)" --evidence-dir artifacts/phase6 \
  --capture-http-bodies --junitxml=artifacts/phase6/results.xml
python scripts/check_contract.py --evidence-dir artifacts/phase6 --require-observations
python scripts/check_ac10_restart.py seed --base-url "$BASE_URL" --allow-reset
docker compose -f cra-service/docker-compose.test.yml restart api
python scripts/check_ac10_restart.py verify --base-url "$BASE_URL"
docker compose -f cra-service/docker-compose.test.yml down
```

For a portable direct run, select only `cra-service/test_api.py cra-service/test_phase4_api.py cra-service/test_phase5_api.py` in the pytest command. Set `BASE_URL` or pass `--base-url` to target an authorized implementation. Tests create synthetic releases and change the test clock, source and application records. The client supplies the contract's `X-User-Id`; it is an attribution label. Public course testing requires no caller credential. For infrastructure administration the team owner grants private IAM access separately.

## Use the course runner

Use Bash, curl, Python and the installed development requirements above. Coordinate an exclusive reset window with the service owner. On the hosted tester the default target is Team 2. As of 15:38 UTC on December 4 the exact Team 6 system origin was also allowlisted. Other targets require an exact approved origin, and the target owner must authorize the disposable test window in every case. Change the TARGET variable only after those steps. Local CI runs the same lifecycle against a private replica.

```bash
set -eu
TESTER=https://cra-phase3-tester-456725640364.us-central1.run.app
TARGET=https://cra-phase3-api-456725640364.us-central1.run.app
mkdir -p artifacts/phase6
curl -fsS --max-time 75 -H 'Content-Type: application/json' \
  -d "$(python -c 'import json,sys;print(json.dumps({"target_url":sys.argv[1]}))' "$TARGET")" \
  "$TESTER/test/setup" > artifacts/phase6/setup.json
SESSION=$(python -c 'import json;print(json.load(open("artifacts/phase6/setup.json"))["session_id"])')
curl -sS --max-time 1950 -H 'Content-Type: application/json' \
  --data-binary @artifacts/phase6/setup.json "$TESTER/test/run" > artifacts/phase6/run.json
curl -fsSG --data-urlencode "session_id=$SESSION" "$TESTER/test/report" > artifacts/phase6/report.json
python scripts/verify_tester_report.py artifacts/phase6/report.json --session-id "$SESSION" --target "$TARGET"
```

Setup forwards the same ID to the system and expects 201. Run executes once. A completed batch returns 200 even when individual cases fail. Retrieve the stored report by ID after an interrupted client connection. A 409 during lookup means the report is pending. If curl times out under `set -e`, use the saved setup ID for the lookup. A tester abort may return 500 but still preserve evaluated results. The verifier checks the JSON schema, session, target, denominator bounds and one result per pinned ID. It exits 0 for all pass, 1 for a valid report containing fail/error/skip and 2 for invalid evidence. Only Team 2's suite uses its 395-ID manifest. Keep peer reports in their native format.

The [configuration](../../deploy/grading-config.json) records `DATABASE_URL`'s domain role separately from the `AUTOGRADER_DATABASE_URL` report store (DSNs are secret references supplied at deployment). Grading needs `AUTOGRADER_ENABLED`, `AUTOGRADER_ALLOW_RESET`, `AUTOGRADER_APPROVED_TARGETS`, `AUTOGRADER_DEFAULT_TARGET`, `AUTOGRADER_RESET_DATABASE` on the system, `AUTOGRADER_RUN_TIMEOUT_SECONDS`, `AUTOGRADER_SETUP_TIMEOUT_SECONDS`, and `AUTOGRADER_COVERAGE_ENABLED` on the grading system. The fixture source requires `VULNERABILITY_SOURCE=fixture`, `VULNERABILITY_TEST_MODE=true` and an actual database matching `VULNERABILITY_TEST_DATABASE`. Production OSV mode uses the reviewed import process in [snapshot operations](../osv-snapshots.md).
