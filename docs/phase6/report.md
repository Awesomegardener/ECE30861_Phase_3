# Phase 6 final delivery · CRA Vulnerability Response Service

**Team 2, Pod J (West Lafayette)** · Prepared December 4, 2026 · Submission due December 13, 2026, 11:59 p.m. Eastern. Team members listed in the project record: Chris Feng, Pataraphol Keeraswangporn, Jared Dong and Ansh Kothari. Purdue usernames and individual pledge entries are reserved for the team. Repository: [Awesomegardener/ECE30861_Phase_3](https://github.com/Awesomegardener/ECE30861_Phase_3).

## Q1.1 Complete-system summary

Product security engineers register shipped releases, record the end of support and upload CycloneDX inventories. They query a CVE to locate affected releases, including those still supported. Compliance staff record an incident's awareness and fix times, inspect its reporting deadlines, prepare stage-specific report data and review the change history. These workflows support selected manufacturer tasks under the Cyber Resilience Act, particularly Article 13, Annex I Part II, and Article 14; people still assess reportability, perform remediation and file with authorities. [1–3] The engineering release is `0590083c827ab4979bcc59300de8f590f9a86a8a` on the Phase 6 delivery branch, with shared domain spec 1.1.0 and tester protocol 0.4.2; Q5.1 identifies the two independently verified serving builds. [3–6]

| Requirement | Delivery and supporting evidence |
|---|---|
| REQ-01 Release/support | Delivered. UTC inclusive support-end boundary, missing input and duplicate product/version checked in AC-01. [2–4] |
| REQ-02 SBOM inventory | Delivered. CycloneDX 1.4–1.6, nested components, isolation and transactional replacement checked in AC-02/03. [2–4] |
| REQ-03 Affected releases | Partial operationally. Exact seeded sets and latency pass AC-04. The real-data sample recognized affected requests 2.30.0 and excluded fixed 2.31.0. Broad production feed coverage/refresh remain open. [2–4,7] |
| REQ-04 Source errors | Partial operationally. In AC-05 known/unaffected, unknown and unavailable have distinct responses; the isolated OSV stack also rejects stale inputs. Hosted grading uses fixtures; real-feed availability at scale is unverified. [3,4,6,7] |
| REQ-05 Incident intake | Delivered. AC-06 checks attribution, awareness, classification and rationale, including rejected input. [2–4] |
| REQ-06 Deadline tracking | Delivered for the scoped vulnerability workflow. AC-07 checks UTC boundaries, three independent stage statuses, anchor changes and duplicate refusal. [2–4] |
| REQ-07 Report data | Delivered for Team 2's implementation. AC-08 checks stage fields, missing values, GET without side effects and PUT replacement. Cross-team null retention is unresolved (Q6.2). [3,4] |
| REQ-08 Audit/persistence | Delivered for ordinary app use and restart. AC-09 checks the ordered immutable HTTP log; AC-10 compared complete stored records across a real process restart. Grading reset and database administration have different privileges (Q9). [2–4] |

## Q1.2 Final scope and limitations

Phase 2 planned release/SBOM registration in Phase 3, impact queries and deadlines in Phase 4, then reports, immutable audit and cross-testing in Phase 5. Team 2 delivered those API groups. The original Dependency-Track and Compose hosting design evolved into a PostgreSQL OSV matcher and Cloud Run/Cloud SQL deployment. The repository ADR records the design choice; no instructor-approved reduction of shared requirements is evidenced. [2,3,6,7]

| Gap / deviation | Impact and disposition |
|---|---|
| REQ-03/04, source operations | Graders can exercise deterministic cases, but a real unsupported range may return 503 and an out-of-scope CVE can be unknown. Limit claims to recorded generation/scope. Select ecosystems, refresh ownership, retention and a joint ground truth before production acceptance. [2,7] |
| REQ-02/07 interoperability | Two latest recorded peer mismatches affect missing SBOM media type and retention of a null supplied field. Q6 names the owner and retest for each. [3,8] |
| Test controls | Team 2 adds a protective 503 when reset is refused or fixture injection is disabled, outside shared grading responses. Use the explicitly disposable configuration to run the common suite. [3,6,7] |
| REQ-06/07 workflow limits | Deadlines appear on read; the operator must monitor them. No ENISA transmission or severe-incident one-month workflow. Use the external reporting process and retain receipts. [1–3] |
| REQ-08 operational limits | Audit listing is unpaged; a large history can increase latency/memory. Planned work is paging with pod agreement, verified authentication and external retention. Test resets erase the grading log. [3,6] |
| Final verification | Current branch tester contains a corrected observation path. Its assembled CI run is complete. The public tester still serves an earlier build; a public final-run window and Team 6 results remain open. [4,6,8] |

## Q2.1 Completed specification and models

| Artifact and version | Location and purpose |
|---|---|
| Phase 2 shared requirements and ACs | [Phase 2 Q3–5](../ECE30861%20Phase%202%20document.pdf), REQ-01–08, AC-01–10 and shared workflows. [2] |
| Domain interface 1.1.0; adapter interface 0.4.2 | [Domain OpenAPI](../openapi.yaml), [tester schema](../autograder-openapi.yaml), [system schema](../system-test-openapi.yaml). Define inputs, success/error bodies, tester role separation and report output. [3,5] |
| Architecture, deployment, dependencies and trust boundaries | [Phase 6 DFD](data-flow.svg) and [active revisions/settings](evidence/deployment.json). Identify the independently deployed API and tester, two logical DBs on one SQL instance, and the separate OSV operating mode. [6] |
| Data and behavior models | [Persisted data, SBOM replacement, query/deadline and report/audit flows](../models.md); [design requirements phase5-1](../design-requirements.md). These models describe the same retained domain implementation at the engineering release. [3,4] |

Compared the four route modules against all 17 OpenAPI operations, then verified their observed statuses and response schemas in CI. SQL DDL and transactions in `main.py`, `phase4.py`, `reports.py`, `audit.py` and `osv_source.py` account for the records shown in the models. Live service configuration and traffic identify the two roles and common SQL dependency; the new topology depicts fixture mode on the grader and OSV as an alternative. Older Phase 2 diagrams and historical README sections still mention Dependency-Track or a planned Compose host, and the old serving system's coverage label says six files although its provenance contains eight. Use the versioned final artifacts above. [2–4,6,7]

![Team 2 data-flow and deployment boundaries](data-flow.svg)

## Q2.2 Completed engineering records

| Record | Coverage |
|---|---|
| [Operations and grader runbook](operations.md), Phase 6 | Local/hosted execution, setup, stored reports, paired build and rollout, rollback, probes, request error rate/p95, per-query latency, CPU/memory, SQL connections/disk and source age. [4–7] |
| [Resource limits](limits.md) and [deployment evidence](evidence/deployment.json), December 4 | Measured settings, boundary behavior and the older storage-cap discrepancy. [6] |
| [ADR 0001](../adr-0001-osv-snapshots.md), [OSV runbook](../osv-snapshots.md), [decisions](../decisions.md) | Source choice, reviewed import, atomic activation, known match limits and original pod decisions. [7] |
| [Coverage definitions](../coverage-measures.md) and [design mappings](../design-requirements.md) | How the runner accounts for source, component, system and model coverage; AC-10 is a separate restart. [3–5] |

Phase 6 adds the measured limits, final topology, fault tree, review examples, verifier for stored tester reports and CI enforcement of evidence for each operation. Shared scope and interface version remain at 1.1.0. Maintenance debt includes unbounded audit reads, a full candidate-inventory scan, production snapshot refresh/retention, an undefined pod component coverage denominator and old milestone documents with superseded instructions. Q7–9 describe consequences and proposed treatments. [3–7]

## Q3.1 Final implementation traceability

The release above contains the FastAPI service, separate HTTP tester and grader fixtures. The table in Q3.2 maps **each** method/path to its module and requirement; prefixes are expanded there. Python 3.11 and PostgreSQL 16 back the service. Direct dependencies include FastAPI 0.104.1, Uvicorn 0.24.0, psycopg2-binary 2.9.9, Pydantic 2.5.2, cyclonedx-python-lib 11.12.0, packageurl-python 0.17.6 and jsonschema 4.26.0. See [runtime pins](../../cra-service/requirements.txt), [test/lint pins](../../cra-service/requirements-dev.txt) and [coverage pin](../../cra-service/requirements-coverage.txt). Direct pins do not freeze all transitive packages. ADR 0001 selects schema-validated local OSV generations so request processing does not depend on a live network feed. The final domain implementation retains that decision and its restricted comparison coverage. [3,4,7]

## Q3.2 Interface conformance

All paths below are under `/api/v1`. “Input → output/effect” summarizes the schema and state assertion. Statuses are the actual observed responses, including failure paths. For this run every specified status was observed, with 2,214 recorded HTTP exchanges, zero invalid responses and zero extra statuses on the selected grading configuration. Identifiers in the last column refer to Q4.2 and the [per-operation record](evidence/validation.json). This measures the tested examples, not all possible inputs. [3,4]

| Operation | REQ · module in cra-service | Input → output / state | HTTP observed · check |
|---|---|---|---|
| POST /releases | 01,08 · main, audit | Actor + product/version/end → release with UTC status; insert + audit; reject invalid or duplicate. | 201,400,409 · AC-01/09 |
| GET /releases/{releaseId} | 01 · main | ID → release/status evaluated at current clock; unknown ID fails; read-only. | 200,404 · AC-01 |
| PUT /releases/{releaseId}/sbom | 02,08 · main, sbom_validation, audit | Actor + supported CycloneDX JSON/media type → count; replace inventory atomically or retain prior rows. | 200,400,404 · AC-02/03/09 |
| GET /releases/{releaseId}/components | 02 · main | ID → that release's component rows; missing release fails. | 200,404 · AC-02/03 |
| GET /vulnerabilities/{cveId}/affected-releases | 03,04 · phase4, osv_source, purl_matching | CVE → matched components grouped by support; malformed, unknown and source-unavailable are distinct; read-only. | 200,400,404,503 · AC-04/05; Q1.2 |
| POST /incidents | 05,06,08 · phase4, audit | Actor/awareness/classification/rationale → persistent incident, derived deadlines and audit; invalid request rejected. | 201,400 · AC-06/07/09 |
| GET /incidents/{incidentId} | 05,06 · phase4 | ID → stored values plus deadlines/status at read time; unknown fails. | 200,404 · AC-06/07 |
| PATCH /incidents/{incidentId} | 06,08 · phase4, audit | Actor + fix anchor → updated incident, recomputed final deadline and audit; reject bad time or unknown ID. | 200,400,404 · AC-07/09 |
| POST /incidents/{incidentId}/submissions | 06,08 · phase4, audit | Actor/stage/time → recorded submission, returned incident and audit; reject invalid, unknown or duplicate without overwrite. | 201,400,404,409 · AC-07/09 |
| PUT /incidents/{incidentId}/report-data/{stage} | 07,08 · reports, audit | Actor + stage object → generated report; replace only that stage's data and audit; reject invalid fields or unknown incident. | 200,400,404 · AC-08/09; Q6.2 |
| GET /incidents/{incidentId}/reports/{stage} | 07 · reports | ID/stage → data, generated timestamp and missing fields; invalid stage/unknown incident fails; no write. | 200,400,404 · AC-08 |
| GET /audit-logs | 08 · audit | No input → all events in timestamp/recording order; read-only. Only 200 specified; DB-outage response on this route unmeasured. | 200 · AC-09 |
| PATCH /audit-logs/{eventId} | 08 · audit | Any event ID → method refusal, preserved history. No success mutation defined. | 405 · AC-09 |
| DELETE /audit-logs/{eventId} | 08 · audit | Any event ID → method refusal, preserved history. | 405 · AC-09 |
| POST /test/reset | Test control · main, phase4, audit | Empty request → clear disposable state and restore baseline; no body. Non-disposable refusal is a local safety extension. | 204 · repeat reset; AC-02/09 |
| PUT /test/clock | Test control · main, timestamps | UTC instant → reference clock; malformed time preserves previous value. | 200,400 · AC-01/07 |
| PUT /test/vulnerability-source | Test control · phase4 | Fixture mode/records → replace source, invalid input preserves prior state. Disabled-mode 503 is outside grading configuration. | 200,400 · AC-04/05 |

## Q4.1 Automated test runner and execution instructions

Team 2's runner is the [tester service](https://cra-phase3-tester-456725640364.us-central1.run.app/test). Its serving image is tagged `440136b`; the exact source of the Phase 6 CI runner is `0590083`. The [runbook](operations.md) gives both complete recipes, prerequisites, variable names and reset scope. The following is the hosted recipe; Python dependencies come from `python3.11 -m venv .venv && . .venv/bin/activate && python -m pip install -r cra-service/requirements-dev.txt` run from the release checkout. No public caller credentials are required. Only select a target approved by its owner for an exclusive reset. [3–6]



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



## Q4.2 Final functional and system validation

Run 47363837144 on December 4, 2026 built the selected release in GitHub Actions on Ubuntu, started FastAPI with Docker Compose and PostgreSQL 16, and ran `python -m pytest cra-service --allow-reset --base-url http://127.0.0.1:18080 --capture-http-bodies --tested-commit "$GITHUB_SHA" --junitxml=artifacts/results.xml`. JUnit recorded **758 passed, 0 failed, 0 errors, 0 skipped** in 47.813 s. All 395 portable cases belong to those 758. In separate assembled tester/system runs against an ordinary private container origin and a TLS bridge, the tester returned 395/395 each. The TLS bridge mapped the registered hostname to a private service; its 359/964 source statement count concerns this CI instance. [4]

| AC / requirements | Actual test or script (pytest function names) | Scope, oracle and result |
|---|---|---|
| AC-01 / 01 | `test_ac01_shared_release_cases`, `test_ac01_support_boundary`, `test_release_invalid_types_save_nothing` | HTTP+DB. Shared past/boundary/future cases, rejected input and UTC day rollover passed. |
| AC-02 / 02 | `test_ac02_shared_25_components_are_isolated`, `test_ac02_nested_inventory_counts_isolation_and_replacement` | HTTP+DB. Exact 25-row fixture only on its release, nested inventory and replacement isolation passed. |
| AC-03 / 02 | `test_ac03_invalid_sbom_never_changes_inventory`, `test_ac03_unknown_release_stores_nothing`, `test_q7_other_or_missing_content_type_is_400` | HTTP+DB. Malformed, invalid, wrong media type and absent release reject without overwriting an existing inventory. Passed; examples available for the rubric's human error-message review. |
| AC-04 / 03 | `test_ac04_five_cves_exact_precision_recall_grouping_and_latency` | HTTP+DB. All five exact sets and supported/unsupported groups matched the seed oracle (100% precision/recall). Recorded HTTP durations 0.0101–0.0110 s; all end-to-end test assertions below 10 s. Small fixture population. |
| AC-05 / 04 | `test_ac05_known_unaffected_unknown_and_outage_are_distinct`, `test_ac05_invalid_source_configuration_preserves_previous_records` | HTTP+DB with controlled source. Known-empty 200, unknown 404 and outage 503 distinguished; bad fixture update preserves data. Passed. |
| AC-06 / 05 | `test_ac06_create_read_preserves_awareness_actor_classification_rationale`, `test_ac06_invalid_incident_fields` | HTTP+DB. Valid mandatory/voluntary rationale and awareness round-trip, validation rejects invalid input. Passed. Inspect returned raw examples for human review. |
| AC-07 / 06 | `test_ac07_exact_acceptance_sequence_and_independent_statuses`, `test_ac07_unsubmitted_exact_clock_boundaries`, `test_ac07_concurrent_duplicate_submissions_have_one_winner` | HTTP+DB. Exact deadline, one second late, day 13 after fix, duplicate 409 and stage independence passed. |
| AC-08 / 07 | `test_ac08_complete_case_has_every_field_and_no_missing_fields`, `test_ac08_incomplete_case_lists_exactly_the_two_missing_72h_fields`, `test_ac08_bad_field_returns_400_naming_it_and_stores_nothing` | HTTP+DB. Complete three-stage data; incomplete notification listed exactly exploit_nature and user_mitigations. Validation and side-effect checks passed. Team 2's null proposal is tested only as its own behavior. |
| AC-09 / 08 | `test_ac09_every_change_is_logged_chronologically_with_user_and_clock`, `test_ac09_audit_entries_cannot_be_edited_or_deleted`, `test_ac09_failures_reads_and_test_controls_record_nothing` | HTTP+DB and static inspection of audit DDL. Mutation and audit share a transaction; tie order and PATCH/DELETE 405 passed. |
| AC-10 / 01,02,05,06,08 | `scripts/check_ac10_restart.py seed` → actual container restart → `verify` | Outside the single-session tester. Identical values for 2 releases, 25 components, 1 incident, 3 reports and 8 audit events. The script restores the same test clock for comparison; it does not independently prove persistence of that injected clock. Passed. |

The ordinary adapter integration stage ran 4 checks and skipped 4 that require additional isolated services. The contract-enabled stage ran all 9 checks with zero skips. The 395-case report covers AC-01–09; its 9/10 system and model measures exclude AC-10 by construction. Component coverage is unavailable until the pod defines a denominator. One real advisory passed a separate HTTPS/schema/matcher smoke test. CI's OSV database run used synthetic raw OSV records. No production-scale latency, fresh public final self-run, or completed human sign-off is inferred. For AC-03/06/08, the [review extracts](evidence/review-examples.json) retain the actual error messages, actor/rationale and generated reports for team inspection. [2–5,7]

## Q4.3 Regression validation

The 157 Phase 3, 196 Phase 4 and 42 Phase 5 portable cases passed against the final engineering release, covering previously delivered release/SBOM, impact/incident, report and audit behavior. The new evidence gate initially exposed a stale Phase 4 test adapter: it hard-coded “undocumented” for three responses already described in 1.1.0. Reusing the common schema-validating request path corrected the defect and retained all 395 distinct test IDs. Both complete assembled tester reports then passed, as did the explicit restart; public and pod-wide regressions remain subject to Q5–6. [3,4]

## Q4.4 Static validation

| Check | Scope and final-release result | Analysis limit |
|---|---|---|
| Ruff 0.11.13 lint and format | `ruff check cra-service tester-service scripts` and matching `format --check` passed. Project configuration uses Python 3.11, 100 columns and E4/E7/E9/F/I rules. [4] | Style and selected error patterns only. |
| mypy 1.15.0 | `python -m mypy` passed on the module list in [pyproject.toml](../../pyproject.toml), including domain modules, grading adapter and tester entry point. Untyped function bodies are checked. [4] | Missing third-party stubs may be ignored; not full strict typing. |
| Domain OpenAPI 3.1 and fixtures | `scripts/check_contract.py` validated shared and proposed documents, checked the locked 25-package fixture and found all 17 routes. Post-run mode checked all operation observations. [3,4] | AST route discovery alone establishes presence only. HTTP evidence supplies schema and status checks separately. |
| Runner contracts and manifest | OpenAPI validator accepted both role schemas; `scripts/update_suite_plan.py --check` independently collected 395 unique IDs and checked source hashes. Saved-report verifier accepted the two CI reports and rejected a deliberately duplicated result ID in a local negative check. [4,5] | A schema-valid report still requires outcome inspection. No full dependency CVE scan, formal verification or penetration test is claimed. |
