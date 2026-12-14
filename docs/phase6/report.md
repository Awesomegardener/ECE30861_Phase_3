# Phase 6 final delivery

**CRA Vulnerability Response Service · Team 2 · Pod J · West Lafayette · December 13, 2026**

Assigned regulation: EU Cyber Resilience Act. Repository: [Awesomegardener/ECE30861_Phase_3](https://github.com/Awesomegardener/ECE30861_Phase_3).

| Team member in course record | Purdue username |
|---|---|
| Chris Feng | Member to enter |
| Pataraphol Keeraswangporn | Member to enter |
| Jared Dong | Member to enter |
| Ansh Kothari | Member to enter |

**Individual pledge.** “As Boilermakers pursuing academic excellence, we pledge to be honest and true in all that we do. Accountable together – We are Purdue.” Each member must type their own name in the submission. The roster above records membership only.

## Q1.1 Complete-system summary

Product security engineers use this service to track which supported product releases contain a component affected by a vulnerability. They register a release, upload its CycloneDX inventory and look up affected releases by CVE. Compliance staff record when they became aware of an incident and when a fix became available, review the resulting deadlines, prepare a report for each stage and inspect the audit history. This supports selected vulnerability-handling and reporting duties under the CRA, particularly Annex I Part II and Article 14(2). [1] Pod J’s Phase 2 requirements are the acceptance baseline, domain OpenAPI **1.1.0** defines the operations, and the December 11 CI run tested engineering release **9c75c34d44c825e0c1adce447081eba078ce0df2**. [2–4] The final submitted code is [fee04ef](https://github.com/Awesomegardener/ECE30861_Phase_3/tree/fee04efc903f2d2b81270025f81f677ca3817bba), with the AC-08 correction verified in [release CI](https://github.com/Awesomegardener/ECE30861_Phase_3/actions/runs/49188230681). The consolidated report is on the [submission branch](https://github.com/Awesomegardener/ECE30861_Phase_3/tree/phase-6-submission-dec13). The separate system/tester interface is **0.4.2**. Q5.1 identifies the serving images, and Q6 reports precisely which builds exchanged requests on December 13. [5,6]

| Requirement | Delivery and supporting evidence |
|---|---|
| REQ-01 Release/support | Delivered. UTC inclusive support-end boundary, missing input and duplicate product/version checked in AC-01. [2–4] |
| REQ-02 SBOM inventory | Delivered. CycloneDX 1.4–1.6, nested components, isolation and transactional replacement checked in AC-02/03. [2–4] |
| REQ-03 Affected releases | Partial operationally. Exact seeded sets and latency pass AC-04. The recorded real-advisory sample recognized affected requests 2.30.0 and excluded fixed 2.31.0. Broad production feed coverage/refresh remain open. [2–4,7] |
| REQ-04 Source errors | Partial operationally. In AC-05 known/unaffected, unknown and unavailable have distinct responses; the isolated OSV stack also rejects stale inputs. Hosted grading uses fixtures; real-feed availability at scale is unverified. [3,4,6,7] |
| REQ-05 Incident intake | Delivered. AC-06 checks attribution, awareness, classification and rationale, including rejected input. [2–4] |
| REQ-06 Deadline tracking | Delivered for the scoped vulnerability workflow. AC-07 checks UTC boundaries, three independent stage statuses, anchor changes and duplicate refusal. [2–4] |
| REQ-07 Report data | Delivered for Team 2's implementation. AC-08 checks stage fields, missing values, GET without side effects and PUT replacement. The final report generator omits null fields and the portable check accepts omission (Q6.2). [3,4] |
| REQ-08 Audit/persistence | Delivered for ordinary app use and restart. AC-09 checks the ordered immutable HTTP log; AC-10 compared complete stored records across a real process restart. Grading reset and database administration have different privileges (Q9). [2–4] |

## Q1.2 Final scope, deviations, and known limitations

Phase 2 planned the inventory first, vulnerability and deadline processing second, and reporting, audit and cross-testing last. All three increments are present. The team replaced the planned Dependency-Track integration with locally imported OSV generations and moved the public service from a proposed Compose host to Cloud Run with Cloud SQL. The ADR documents the technical substitution. The records contain no approved reduction in the shared requirements. [2,3,6,7]

| Requirement or workflow | User impact and disposition |
|---|---|
| REQ-03/04, vulnerability source | Hosted grading uses deterministic fixtures. The optional OSV database supports a reviewed scope and some version-range types. A stale generation or unsupported comparison can prevent a complete answer. Use the operator’s scope and generation timestamp when interpreting results. Production refresh, representative load and broad advisory coverage remain open. [3,7] |
| REQ-06/07, reporting | Deadlines appear when read. Operators still decide legal reportability, arrange reminders and transmit through the official channel. The severe-incident workflow and external receipts are outside this delivery. [1,2] |
| REQ-07, interoperability | In the public December 13 sessions the hosted builds serialized null severity differently. The submitted source omits nulls and corrects the portable assertion. The corrected system and tester are deployed. The earlier cross-team sessions retain their measured counts. [3,8] |
| REQ-08, history | An ordinary client cannot edit an audit event. Grading resets intentionally clear domain data. Open actor labels, unpaged audit retrieval and a shared database limit use with real sensitive records. Use disposable records here. Production use needs authenticated roles, retention and paging. [3,6] |
| Grading and release identity | The final hosted images match the corrected code release fee04ef. Team 2’s source safety checks may refuse reset/injection with 503 outside disposable mode. The final reverse run passed all 114 required checks. Independent human review of AC-03/06/08 remains outstanding. [4–6,8] |

## Q2.1 Completed specification and system models

| Artifact | Version, location and use |
|---|---|
| Requirements, ACs and interfaces | [Phase 2 plan](../ECE30861%20Phase%202%20document.pdf), [domain API](../openapi.yaml), [tester](../autograder-openapi.yaml) and [system](../system-test-openapi.yaml). Domain 1.1.0 and course 0.4.2 define fields, statuses, roles and stored reports. [2,3,5] |
| Architecture, topology and dependencies | Figure 1 and the [deployment record](evidence/dec13/final-deployment.json) identify clients, two Cloud Run services, two logical databases sharing one SQL instance, operator and optional snapshot path. [6] |
| Data and behavior | [Release, inventory, incident, stage, audit and request models](../models.md), [design-to-test mappings](../design-requirements.md) and Figure 2 below. The sequence is illustrated by the AC-08 and AC-09 HTTP traces. [3,4] |

The final domain models were checked against the release, incident, submission, report and audit database operations, then against the observed request and response schemas for every specified operation. The figure distinguishes the API’s domain writes from the tester’s session metadata and shows the separate OSV operating mode. The live traffic record confirms the two serving roles and their respective limits. Older figures in the historical subsection still describe a proposed Dependency-Track deployment. The December 13 topology and the role discovery responses describe the running system. [3,4,6]

![Figure 1. Deployment, data flows and trust boundaries for the grading service and optional OSV path.](data-flow.svg)

![Figure 2. Domain records and the behavior of a report-data write.](domain-model.svg)

## Q2.2 Completed design and engineering records

| Engineering record | How an operator or maintainer uses it |
|---|---|
| [Operations and grader runbook](operations.md) | Build the grading API and independent tester, render no-traffic deployment commands, probe each role, promote verified revisions, or restore the prior pair. Check client-visible errors and p95 latency by revision, per-CVE elapsed time, CPU, memory, SQL disk and connections. [3,6] |
| [Decision log](../decisions.md), [ADR 0001](../adr-0001-osv-snapshots.md), [OSV operations](../osv-snapshots.md) | Understand why queries use local reviewed snapshots, how to activate a generation and what an unknown or stale source means. [3,7] |
| [Limits](limits.md), [coverage definitions](../coverage-measures.md) and [design requirements](../design-requirements.md) | Interpret measured versus unknown quotas, coverage denominators and the separately run persistence check. [3–6] |

Since Phase 5 the team tightened operation-evidence validation, preserved both peer origins in the deployment configuration and compared the two implementations on December 13. Leaving the old single-origin template in a redeployment would have disabled Team 6 as a tester target. The submission includes the deployment renderer and tests from merged change 5a502c6. Five deployment checks passed locally. Ruff lint and formatting, mypy on 20 source files, the 17-operation contract check and 395-ID manifest validation also passed on the submission checkout. Remaining maintenance work includes indexing large inventory searches, defining a shared component coverage denominator and assigning responsibility for snapshot refresh and external audit retention. [3,4,6–8]

## Q3.1 Final implementation traceability

The source tree contains the CRA HTTP service in cra-service, the independent runner in tester-service, and portable fixtures and the restart tool in fixtures and scripts. [3,4] The operation index below links each method and route to the code that implements it. Q3.2 adds the per-route evidence. The three domain test controls implement the pod OpenAPI control routes and support deterministic checks of the listed domain requirements. The [final code](https://github.com/Awesomegardener/ECE30861_Phase_3/tree/fee04efc903f2d2b81270025f81f677ca3817bba) incorporates the reviewed deployment configuration and omits null-valued fields from generated reports on PUT and GET, including when reading existing stage data. The portable suite now accepts an omitted null. See Q6.2 and [final code CI](https://github.com/Awesomegardener/ECE30861_Phase_3/actions/runs/49188230681).

Python 3.11 and PostgreSQL 16 run the service. Direct pins include FastAPI 0.104.1, Uvicorn 0.24.0, psycopg2-binary 2.9.9, Pydantic 2.5.2, cyclonedx-python-lib 11.12.0, packageurl-python 0.17.6 and jsonschema 4.26.0. Build and test versions are recorded in [runtime requirements](../../cra-service/requirements.txt) and [development requirements](../../cra-service/requirements-dev.txt). ADR 0001 keeps dependency matching off the network request path by activating a validated local OSV generation. The final code retains that choice and returns a source failure if it cannot make a complete determination in its supported scope. [3,7]



| Core operation under /api/v1 | Requirement and module (cra-service) |
|---|---|
| POST /releases | 01,08 · main, audit |
| GET /releases/{releaseId} | 01 · main |
| PUT /releases/{releaseId}/sbom | 02,08 · main, sbom_validation, audit |
| GET /releases/{releaseId}/components | 02 · main |
| GET /vulnerabilities/{cveId}/affected-releases | 03,04 · phase4, osv_source, purl_matching |
| POST /incidents | 05,06,08 · phase4, audit |
| GET /incidents/{incidentId} | 05,06 · phase4 |
| PATCH /incidents/{incidentId} | 06,08 · phase4, audit |
| POST /incidents/{incidentId}/submissions | 06,08 · phase4, audit |
| PUT /incidents/{incidentId}/report-data/{stage} | 07,08 · reports, audit |
| GET /incidents/{incidentId}/reports/{stage} | 07 · reports |
| GET /audit-logs | 08 · audit |
| PATCH /audit-logs/{eventId} | 08 · audit |
| DELETE /audit-logs/{eventId} | 08 · audit |
| POST /test/reset | Test control · main, phase4, audit |
| PUT /test/clock | Test control · main, timestamps |
| PUT /test/vulnerability-source | Test control · phase4 |

## Q3.2 Interface conformance

All paths in the table follow /api/v1. On December 13 the corrected assembled release recorded **2,214 exchanges across 17 operations**, with all specified statuses observed and zero invalid or extra responses. For the audit modification paths, rejection is the specified behavior. Reset and audit listing define only success in the shared interface. Their operational failure conditions and gaps appear in Q1.2 and Q5.3. The evidence archive identifies the individual test, method, route, status, timestamp and schema verdict. [3,4]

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

[Operation summary](evidence/dec13/final-operation-status.json) · [Individual exchanges](evidence/dec13/final-operation-observations.json)

## Q4.1 Automated test runner and execution instructions

Use Bash, curl, Python 3.11 and the supplied source tree. In its root run the following prerequisite commands. The public course tester requires no user credential. The target must be disposable and available for an exclusive session because setup resets its grading data. To target Team 6, use TARGET=http://136.116.160.182:8080 in the recipe. The public tester and the submitted suite both run corrected code fee04ef. The historical cross-team sessions in Q6.1 identify the build that actually ran each session. For a peer run, set TARGET to the authorized **system** origin, including its port. Team 6’s system uses 8080. [3–6,8]

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r cra-service/requirements-dev.txt
```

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

The tester forwards setup and its session ID to the system (201), runs once, and returns a JSON object containing session_id, target_url, results and coverage. Every pinned case carries its test_id and outcome. A communication error records its source. A completed run returns 200 even if a check failed. Unknown session is 404, invalid input 400 and a conflicting or pending operation 409 as applicable. For a dropped connection, retrieve the stored report with the saved ID before starting another session. A tester-level abort may return 500 and preserve partial results. The local verifier returns 0 for all pass, 1 for a valid report containing non-pass outcomes and 2 for invalid evidence. A null coverage count means unavailable. [4,5,8]

For local execution, the [runbook](operations.md) gives the Compose setup, BASE_URL, TEST_API_PORT, pytest invocation and restart sequence. The deployment sets DATABASE_URL and AUTOGRADER_DATABASE_URL via secret references. AUTOGRADER_ENABLED, AUTOGRADER_ALLOW_RESET, AUTOGRADER_APPROVED_TARGETS, AUTOGRADER_DEFAULT_TARGET, AUTOGRADER_RESET_DATABASE, AUTOGRADER_RUN_TIMEOUT_SECONDS, AUTOGRADER_SETUP_TIMEOUT_SECONDS and AUTOGRADER_COVERAGE_ENABLED control roles and sessions. Fixture mode requires VULNERABILITY_SOURCE, VULNERABILITY_TEST_MODE and VULNERABILITY_TEST_DATABASE. No credentials are included in this submission. [3,5,6]

## Q4.2 Final functional and system validation

GitHub Actions run 49188230681 built fee04ef on December 13 Eastern time in isolated Ubuntu CI, started the Docker Compose API with PostgreSQL 16, then executed the following from the repository. The JUnit record shows **759 passed, 0 failed, 0 errors, 0 skipped in 59.639 s**. The 395 portable cases are included in this count. Both separate assembled tester/system runs produced 395/395. Their session IDs and execution environments appear in Q6.1. [4]

```bash
python -m pytest cra-service --allow-reset --base-url http://127.0.0.1:18080 \
  --capture-http-bodies --tested-commit "$GITHUB_SHA" --junitxml=artifacts/results.xml
```

| AC / requirements | Actual test or script (pytest function names) | Scope, oracle and result |
|---|---|---|
| AC-01 / 01 | `test_ac01_shared_release_cases`, `test_ac01_support_boundary`, `test_release_invalid_types_save_nothing` | HTTP+DB. Shared past/boundary/future cases, rejected input and UTC day rollover passed. |
| AC-02 / 02 | `test_ac02_shared_25_components_are_isolated`, `test_ac02_nested_inventory_counts_isolation_and_replacement` | HTTP+DB. Exact 25-row fixture only on its release, nested inventory and replacement isolation passed. |
| AC-03 / 02 | `test_ac03_invalid_sbom_never_changes_inventory`, `test_ac03_unknown_release_stores_nothing`, `test_q7_other_or_missing_content_type_is_400` | HTTP+DB. Malformed, invalid, wrong media type and absent release reject without overwriting an existing inventory. Passed; examples available for the rubric's human error-message review. |
| AC-04 / 03 | `test_ac04_five_cves_exact_precision_recall_grouping_and_latency` | HTTP+DB. All five exact sets and supported/unsupported groups matched the seed oracle (100% precision/recall). Recorded HTTP durations 0.0136–0.0159 s; all end-to-end test assertions below 10 s. Small fixture population. |
| AC-05 / 04 | `test_ac05_known_unaffected_unknown_and_outage_are_distinct`, `test_ac05_invalid_source_configuration_preserves_previous_records` | HTTP+DB with controlled source. Known-empty 200, unknown 404 and outage 503 distinguished; bad fixture update preserves data. Passed. |
| AC-06 / 05 | `test_ac06_create_read_preserves_awareness_actor_classification_rationale`, `test_ac06_invalid_incident_fields` | HTTP+DB. Valid mandatory/voluntary rationale and awareness round-trip, validation rejects invalid input. Passed. Inspect returned raw examples for human review. |
| AC-07 / 06 | `test_ac07_exact_acceptance_sequence_and_independent_statuses`, `test_ac07_unsubmitted_exact_clock_boundaries`, `test_ac07_concurrent_duplicate_submissions_have_one_winner` | HTTP+DB. Exact deadline, one second late, day 13 after fix, duplicate 409 and stage independence passed. |
| AC-08 / 07 | `test_ac08_complete_case_has_every_field_and_no_missing_fields`, `test_ac08_incomplete_case_lists_exactly_the_two_missing_72h_fields`, `test_ac08_bad_field_returns_400_naming_it_and_stores_nothing` | HTTP+DB. Complete three-stage data; incomplete notification listed exactly exploit_nature and user_mitigations. Validation and side-effect checks passed. The submitted generator omits null report values and retains the missing-field indication. |
| AC-09 / 08 | `test_ac09_every_change_is_logged_chronologically_with_user_and_clock`, `test_ac09_audit_entries_cannot_be_edited_or_deleted`, `test_ac09_failures_reads_and_test_controls_record_nothing` | HTTP+DB and static inspection of audit DDL. Mutation and audit share a transaction; tie order and PATCH/DELETE 405 passed. |
| AC-10 / 01,02,05,06,08 | `scripts/check_ac10_restart.py seed` → actual container restart → `verify` | Outside the single-session tester. Identical values for 2 releases, 25 components, 1 incident, 3 reports and 8 audit events. The script restores the same test clock for comparison; it does not independently prove persistence of that injected clock. Passed. |

AC-05 simulates a source outage through the shared source control rather than stopping an external provider. Isolated OSV checks separately exercise unavailable storage and a stale generation. This establishes error handling but leaves a real live-provider outage outside the hosted test. [2–4,7]

The ordinary adapter stage recorded four passes and four skips where a separate service was required. The contract-enabled stage ran all nine checks with zero skips. Portable coverage records AC-01–09 dispatched, irrespective of outcome. AC-10 required an actual API restart against the same database, documented separately. Component counts are null because the pod never defined a common denominator. The isolated TLS run reports 359/964 executable statements in eight Team 2 domain files, scoped to requests since setup. [4,5]

The [current human-review extracts](evidence/dec13/human-review-examples.json) preserve the actual HTTP bodies for AC-03, AC-06 and AC-08. For example, malformed input returned INVALID_JSON and “Malformed JSON payload,” the mandatory incident read back its actor and rationale, and the incomplete notification identified exploit_nature and user_mitigations. The machine checks passed. A team member still needs to review whether the messages, rationale and resulting reports are useful to their intended users. [2–4]

The December 13 evidence review checked all 36 captured AC-03 errors, both AC-06 classifications and four AC-08 reports. Field-level schema errors identify the offending component and field. Malformed JSON returns a generic parse error. Both classifications preserved the supplied actor and rationale, including whitespace. All three complete stage reports had empty missing-field lists. The incomplete notification correctly named exploit_nature and user_mitigations. These are agent-verified observations for the team's human inspection. [2–4]

## Q4.3 Regression validation

The December 13 final code regression run retained all 157 Phase 3 release/SBOM cases, all 196 Phase 4 impact/deadline cases and all 42 Phase 5 reporting/audit cases. All 395 passed against the final assembled Team 2 implementation. A previously over-strict assertion about the spelling of a missing-incident error and a stale Phase 4 status classifier were corrected against the shared contract; the final operation trace gives the observed status and schema result for each exchange. The corrected portable suite also passed all 395 cases on a disposable local instance of the peer revision cdf86de. Restart persistence has its own procedure. [3,4,8]

## Q4.4 Static validation

| Check | Scope and final-release result | Analysis limit |
|---|---|---|
| Ruff 0.11.13 lint and format | `ruff check cra-service tester-service scripts` and matching `format --check` passed. Project configuration uses Python 3.11, 100 columns and E4/E7/E9/F/I rules. [4] | Style and selected error patterns only. |
| mypy 1.15.0 | `python -m mypy` passed on the module list in [pyproject.toml](../../pyproject.toml), including domain modules, grading adapter and tester entry point. Untyped function bodies are checked. [4] | Missing third-party stubs may be ignored; not full strict typing. |
| Domain OpenAPI 3.1 and fixtures | `scripts/check_contract.py` validated shared and proposed documents, checked the locked 25-package fixture and found all 17 routes. Post-run mode checked all operation observations. [3,4] | AST route discovery alone establishes presence only. HTTP evidence supplies schema and status checks separately. |
| Runner contracts and manifest | OpenAPI validator accepted both role schemas; `scripts/update_suite_plan.py --check` independently collected 395 unique IDs and checked source hashes. Saved-report verifier accepted the two CI reports. [4,5] | A schema-valid report still requires outcome inspection. Dependency vulnerability scanning and full formal verification are outside this analysis. |

Run 49188230681 completed the checked-in CI workflow on the corrected code release. For the submission’s imported deployment changes, the dedicated local deployment tests also passed (5/5). The wider local tester unit suite recorded 122 passes, zero failures, errors or skips, with the five deployment checks included. See the [local JUnit record](evidence/dec13/local-tester-junit.xml). The local Docker daemon was unavailable. GitHub Actions ran the full corrected Compose suite and both tester integrations. The promoted Cloud Run services passed a separate public self-test. [Final CI evidence](evidence/dec13/final-code-ci.json) · [Public self-test](evidence/dec13/final-hosted-summary.json). [3,4,6]

## Q5.1 Final deployment and operation

Team 2 deployed both roles from commit fee04efc903f2d2b81270025f81f677ca3817bba to Google Cloud Run in us-central1 on December 13. The [system](https://cra-phase3-api-456725640364.us-central1.run.app) serves revision cra-phase3-api-00016-dis. The [tester](https://cra-phase3-tester-456725640364.us-central1.run.app/test) serves revision cra-phase3-tester-00018-kaz. Each had 100% of its service’s public traffic at 8:01 PM EST. Cloud Build produced two digest-pinned images; the [deployment record](evidence/dec13/final-deployment.json) contains the build IDs, full image digests, revision names, settings and traffic readback. [3,6]

We staged both images without traffic, verified the database secret bindings, SQL attachment, service identity, memory, CPU, concurrency, timeouts, allowed origins and public role discovery, then promoted the verified revisions. Both candidate and public readiness checks returned 200. A full hosted self-test passed all 395 cases, session 87b1a9e0-f6e8-4cda-bca6-f99a3141cbc4. The per-session API coverage source hashes matched all eight files in the deployed commit. The previous API and tester revisions are recorded for rollback. [4,6]

Domain records and session reports occupy separate databases on the same PostgreSQL 16 Cloud SQL instance. The hosted source is in fixture mode. Operators use request IDs and revision logs, error rate, p95 latency, CPU, memory, SQL connections, and disk growth to diagnose problems. See the [operations runbook](operations.md) and Q2.1 topology. [3,6]

## Q5.2 Resource-limit inventory

The provider configuration establishes each role’s memory, CPU, per-request timeout and concurrency. December 13 pre- and post-rollout readbacks confirmed the active Cloud Run settings. The SQL storage and memory values are dated December 4. The recorded evidence contains no total-runtime-hours balance or effective connection count. IDs carry through to Q5.3 so that each quota can be matched to its operational consequence. [6,9–13]

| ID | Resource, component and value | Enforcement and reset |
|---|---|---|
| L1 | Cloud Run memory, 1 GiB per system instance and 1 GiB per tester instance | Hard container memory limit, per instance lifetime |
| L2 | SQL persistent disk: 10 GB provisioned, automatic increase enabled, configured increase limit 0. The older proposed 20 GB cap is absent. On Dec 4 at 15:22 UTC Monitoring showed 92,053,504 bytes used of 10,464,022,528 usable bytes. | Service grows storage near the threshold; 0 means no operator-set growth limit. Provider machine/storage limits still apply. Allocated disk persists and does not reset each month. |
| L3 | HTTP request time: system 900 s; tester 1,900 s per request | Cloud Run deadline, renewed for each request |
| L4 | Tester run 1,800 s, forwarded setup call 60 s; system-side configured run budget 600 s (system role exposes setup/report only) | Application deadline per operation or session |
| L5 | Total cloud runtime hours | No configured cumulative-hours cutoff in either service specification; project/billing-account quotas, remaining credits and any course allowance are unknown. A monthly budget or free usage allowance is distinct from a request deadline. |
| L6 | Cloud Run CPU: 1 vCPU per instance for each role; Cloud SQL: shared-core db-f1-micro, measured RAM quota 643,825,664 bytes | Scheduler allocation while serving requests; SQL resources per database instance. No periodic reset. |
| L7 | 8 concurrent requests per system instance; 4 per tester; grading configuration max 1 instance per role, minimum 0 | Per-instance concurrency, autoscaler and pending-request queue. Slots return when requests finish. A scaling cap may briefly be exceeded during operational transitions. |
| L8 | PostgreSQL connections shared across the domain and report DBs. Effective numeric `max_connections` and reserved slots unknown; no explicit override in inspected SQL flags. | Database admits sessions up to applicable server/role limit; a disconnect frees a slot. |
| L9 | OSV operator import: up to 64 MiB upstream, 2 MiB per ZIP record, 256 MiB expanded bundle, 50,000 records. Default maximum snapshot age seven days. | Fetch/import rejection per input; age measured with wall-clock UTC at lookup. Only applies to OSV mode. |
| L10 | Network/API throughput and project regional quota headroom unknown; graded CVE requests perform no outbound feed calls. Budget threshold and remaining credits unverified. | Platform/project limits vary; reset interval depends on quota. A Cloud Billing budget sends alerts and does not stop spending. |

## Q5.3 Behavior at each limit and supporting evidence

The service was available for grading, so the assessment used provider settings and documented behavior for cloud saturation. Two boundaries have direct execution evidence: the historical hosted runner timeout, and connection refusal in an isolated SQL environment. The OSV runtime checks also exercise expiry and failed activation. A client-side timeout leaves the commit status uncertain, so read back the resource or session before retrying a write. [3,4,6–13]

| Limit | Effect on the next operation, continuity, cost, recovery and evidence |
|---|---|
| L1 | Exceeding the limit terminates the instance. In-flight requests may fail with 5xx; a later request can start a replacement. Committed SQL records survive and uncommitted transactions roll back. An interrupted test batch may lack a terminal report. Replacement uses normal billable resources. Config and [Cloud Run memory documentation](https://docs.cloud.google.com/run/docs/configuring/services/memory-limits); OOM was not induced. |
| L2 | If automatic expansion succeeds, writes can continue and the larger disk is billable. If growth cannot keep up or a provider ceiling is reached, writes and availability can fail until capacity is restored. A failed SQL transaction cannot partially commit an SBOM. Exhaustion, behavior of the next write and recovery time on this instance are unmeasured. [Cloud SQL storage settings](https://docs.cloud.google.com/sql/docs/postgres/instance-settings#storage-capacity) |
| L3 | A timed-out client normally receives 504. The container can continue processing, including writing data, and billable processing can continue. Read the saved session before attempting recovery. Subsequent requests can succeed. Cloud deadlines were not induced; the shorter tester job timeout in L4 is separate. [Request timeout](https://docs.cloud.google.com/run/docs/configuring/request-timeout) |
| L4 | Historical 600 s tester limit aborted a hosted batch after 222 passes. The subsequent 1,800 s configuration completed 395. An abort saves available outcomes, marks remaining work and normally returns a tester 500; a new authorized session can proceed. A transport/setup error also identifies its source. Running another batch costs compute. Isolated timeout test: `test_abort_preserves_partial_results_and_rejects_later_runs`; live evidence in [Phase 5](../phase5-implementation.md#hosted-self-test). |
| L5 | If only a monthly free allocation is used up, normal billable usage can continue with billing enabled. A binding project quota or billing suspension can restrict new work until resolved; exact user response and continuity depend on that restriction. Project-specific behavior at exhaustion is untested. No evidence that exceeding a budget erases SQL data. [Cloud Run quotas](https://docs.cloud.google.com/run/quotas), [billing budgets](https://docs.cloud.google.com/billing/docs/how-to/budgets) |
| L6 | CPU demand above allocation ordinarily increases latency; requests can continue until queue or time budgets expire. SQL memory pressure can increase I/O, reject work or trigger restart. Committed state stays in SQL storage; outstanding transactions can be lost on restart. Longer requests consume billable time. Live configuration and measured memory quota; CPU contention and database OOM unmeasured. [Cloud Run CPU](https://docs.cloud.google.com/run/docs/configuring/services/cpu), [Cloud SQL instance settings](https://docs.cloud.google.com/sql/docs/postgres/instance-settings) |
| L7 | Extra requests can queue; once pending capacity/time is exhausted clients can receive 429. Work on admitted requests can continue. Capacity returns as requests complete; retries consume normal usage. The tester also serializes execution, so an overlapping run can receive 409 before platform saturation. No load test of the public queue. [Autoscaling](https://docs.cloud.google.com/run/docs/about-instance-autoscaling) |
| L8 | A refused connection prevents new SQL work. Existing sessions can finish; ready can return 503, vulnerability lookup maps source failure to 503, other operations can return a generic 500. After capacity returns the next request opens a fresh connection. No special fee for rejection; a larger tier costs more. Isolated OSV experiment limits the app role to zero connections, observes source-unavailable and restores access. This verifies handling, not production capacity. [Runtime experiment](../../scripts/check_osv_runtime.py), [Cloud SQL flags](https://docs.cloud.google.com/sql/docs/postgres/flags) |
| L9 | Excess input is refused before activation. Prior generation can serve until expiry; stale or missing snapshots cause 503 until a valid fresh import. No fee imposed by the guard; a new import uses compute/storage. The isolated suite checks stale generation, failed activation and rollback. Maximum-size memory consumption and ecosystem-wide coverage remain unmeasured. [OSV operations](../osv-snapshots.md), [runtime experiment](../../scripts/check_osv_runtime.py) |
| L10 | Excess ingress or a provider API quota may slow or reject requests, build or deployment operations. Existing committed records persist. Operators inspect quota metrics, wait for replenishment or request a limit change, which may permit more spend. Routine traffic can continue after a budget alert. No public saturation, quota-exhaustion or billing experiment. [Quotas](https://docs.cloud.google.com/run/quotas), [budget behavior](https://docs.cloud.google.com/billing/docs/how-to/budgets) |

The December 13 system readiness timeout was recovered on repeat. It does not identify which resource, if any, reached a limit. [6]

## Q6.1 Shared contract and cross-team execution

Team 2 and Team 6 are the two independent implementations in Pod J. Both use the pod’s CRA domain contract 1.1.0. The course defines tester and system roles separately under interface 0.4.2. The matrix gives native case counts wherever a completed result is available. All December 13 live timestamps below are Eastern time; the stored UTC timestamps fall on December 14. [2,3,5,8]

| Suite → system | Release, environment, date and evidence |
|---|---|
| Team 2 → Team 2 | Final public pair fee04ef, December 13, session 87b1a9e0-f6e8-4cda-bca6-f99a3141cbc4: **395 pass, 0 fail, 0 errors, 0 skips**. [Stored report](https://cra-phase3-tester-456725640364.us-central1.run.app/test/report?session_id=87b1a9e0-f6e8-4cda-bca6-f99a3141cbc4). Final CI sessions 79c276fc-2cd2-4768-ad81-de35bf439e84 (private) and 4ea608c0-1b38-4e01-a118-839299af75ea (TLS bridge) also each passed 395/395. An independent CI API restart passed AC-10. [4,6] |
| Team 2 → Team 6 | December 13, hosted Team 2 tester 440136b → Team 6 live system. At about 7:29 p.m. the stable run recorded **394 pass, 1 fail, 0 error, 0 skip**. Team 6 /health returned cdf86de16366e5bc32e613d8997dd12f47b266c9 before and after. Session **f3c24266-877b-43fe-aa6a-b3fbee64a34e**. The earlier complete run had 393 pass, 1 fail, 1 communication error, 0 skip, session **041d8c0d-0752-4bf6-a6ff-8ce41d5522a4**. The first run cannot be pinned to one peer SHA. [8] |
| Team 6 → Team 2 | Team 6 ran suite cdf86de against Team 2’s public system on December 13, 2026, from 7:44:13 to 7:44:26 p.m. Eastern (December 14, 00:44:13–00:44:26 UTC). Session f783d5d0-1f4d-40b1-a914-9c752063af09 recorded **114 required checks passed, 0 failed, 0 errors, 0 skipped** across AC-01–09 and the contract. Team 2’s system report confirms 333/964 executable statements. Team 6 counted 14/14 domain operations exercised and 9/10 system criteria. AC-10 requires a separate restart. Team 2 was serving 1be3408 at the time of this reverse run. Q5.1 records the subsequent rollout. [6,8] |
| Team 6 → Team 6 | The [VM run](https://github.com/sanjayriram44/ReleaseGate/blob/cdf86de16366e5bc32e613d8997dd12f47b266c9/docs/test-reports/2026-12-13-deploy-full.md) on 0b6b5b7 at about 22:50 UTC December 13 recorded 122/122 checks and run steps, including 114/114 required tester cases. AC-10 seeds state, restarts the API, waits for health and compares exact JSON including the clock. It passed outside the harness and has no session ID. A source comparison from 0b6b5b7 to cdf86de showed no changes under the peer app/ or tester/ directories. The [CI container-smoke job](https://github.com/sanjayriram44/ReleaseGate/actions/runs/49184502174/job/151305417854) at cdf86de also passed verification after an explicit restart and again after autoheal. [8] |

The corrected Team 2 suite at fee04ef was run directly over HTTP against a disposable local instance of the peer source cdf86de on December 13. All 395 cases passed, including AC-08 null severity. This was a local retest using the peer dependency lock and a new SQLite database; the original public sessions retain the counts above. [Replica JUnit](evidence/dec13/team2-on-peer-replica.xml) · [Run details](evidence/dec13/peer-final-verification.json). [8]

[Stable stored peer report](https://cra-phase3-tester-456725640364.us-central1.run.app/test/report?session_id=f3c24266-877b-43fe-aa6a-b3fbee64a34e) · [First stored peer report](https://cra-phase3-tester-456725640364.us-central1.run.app/test/report?session_id=041d8c0d-0752-4bf6-a6ff-8ce41d5522a4) · [Final-release CI sessions](evidence/dec13/release-ci.json)

## Q6.2 Cross-team findings and disposition

| Finding and contract | Classification, disposition and retest |
|---|---|
| Null severity, REQ-07 / AC-08 | Team 6’s [1.1.0 contract](https://github.com/sanjayriram44/ReleaseGate/blob/cdf86de16366e5bc32e613d8997dd12f47b266c9/docs/openapi.yaml) treats null as unsupplied, returns supplied fields only and types severity as a string. Team 2’s schema permits null. Requiring a null key rejected a valid peer response. The submitted portable test accepts omission while checking severity is missing and all other supplied fields survive. Team 2’s submitted generator omits null fields and retains blank strings. The corrected suite passed 395/395 on an isolated copy of cdf86de. [3,8] |
| Wrong or absent SBOM Content-Type, REQ-02 / AC-03 | November’s absent-header case returned 200 where the pod specified 400 INVALID_REQUEST. The absent-header check passed in both December sessions. In the first run, the application/xml case reached the expected error-response check, then the subsequent component read used to check preserved state encountered connection refused. The entire case passed on the stable rerun. Classify the initial error as communication. We observed a different health SHA around that run, but the cause of the refusal is unknown. [3,8] |
| 404 for missing incident, REQ-07 / AC-08 | Previously Team 2’s test required an unagreed internal error-code spelling. It was narrowed to the shared 404. The full December rerun had no failure on this check. [3,8] |
| Report availability and coverage, course interface 0.4.2 | After the first run the peer system returned 404 for that session; Team 2’s tester retained the full result. External code counts were unavailable. The stable run returned peer code coverage of 643/698 eligible source lines, component counts unavailable and 9/10 ACs dispatched. This describes exercise, separate from the 394 passing assertions. [5,8] |

Team 6’s own AC-10 result relies on its owner-controlled restart. Team 2 did not restart the peer’s service. The reverse run had no failed assertions. Its 14/14 component coverage uses Team 6’s definition of a component as a domain API operation called at least once, excluding test-support routes. Team 2’s suite leaves the component count unavailable because the pod had not agreed on a common definition. The AC-08 failure is resolved in the submitted source and verified on the peer replica. The original public cross-team sessions used the older tester. The newly promoted public pair then passed all 395 checks in its own self-test. [5,8]

## Q7.1 Failure mode and effects analysis (FMEA)

The boundary starts at a grader or domain client and includes the two Cloud Run roles, their shared Cloud SQL dependency, and the OSV import path when enabled. The external reporting platform is outside the request path. We consider bad human input where it changes an internal result. No production incident-frequency dataset was available; occurrence and ease of detection are qualitative. [3,4,6,7]

| Mode and cause | Local effect → user effect | Detection and mitigation | Severity / occurrence / detectability |
|---|---|---|---|
| F1. SQL instance unavailable or connection slots exhausted | Inventory, incident and audit reads/writes lose their common dependency. A request fails or cannot complete in budget. Tester reports can also be unavailable because the two logical DBs share one instance. | Compare live and ready probes, SQL connections and request errors. SQL transactions roll back on failure; source reads return explicit 503. Reduce concurrency or restore SQL capacity. An ordinary process restart cannot repair a failed SQL instance. | High severity across workflows; plausible under shared-core contention; easy to detect a sustained outage, harder to attribute intermittent slowdowns. |
| F2. OSV import absent, stale, or outside supported scope | A lookup returns 503 for missing/stale data or unsupported comparisons. An unrepresented CVE can be unknown within the chosen scope. Operators cannot establish complete affected inventory. | Inspect active generation, age, scope and a known CVE. Import validates before atomic activation; retain a prior usable generation after a rejected import. A freshness alarm and coverage policy remain proposed. | High severity for triage; likely eventually without refresh; expiry detectable on lookup, scope omissions harder to see. Applies to OSV mode. |
| F3. Large candidate inventory and repeated PURL/range work | Current join selects all components carrying PURLs. Python matches rows and constructs the response. A valid answer can exceed AC-04 latency or container memory. | Measure per-query elapsed time, SQL latency, row count and memory on representative inventory. Candidate mitigation in Q7.3. | High severity for incident response; occurrence depends on inventory distribution, unmeasured at production scale; visible latency, difficult attribution without profiling. |
| F4. Tester deadline or process loss during a run | A partial batch or inaccessible terminal report leaves a grader without a complete evaluation. Re-running blindly can reset evidence or collide with another session. | Check session-specific report and execution state. Stored reports and the one-run lock protect completed sessions. Use the 1,800 s budget and coordinate a new session after an abort. | Medium severity for grading; observed at the older 600 s limit; straightforward to detect a controlled timeout, less so after abrupt process loss. |
| F5. Missed or incorrect awareness/fix input | The service computes internally consistent deadlines from an incorrect starting time; the operator may miss a filing deadline. | Validate UTC timestamps, review recorded actor and audit trail, compare with the source incident record. Independent human review and deadline notifications remain operational controls to add. | High consequence for reportable events; input-error rate unknown; hard to detect a plausible timestamp automatically. |

Highest priority is the shared SQL instance: one failure can remove both domain access and grading history. An expired or incomplete advisory generation comes next because responders can misinterpret missing results. Initial connection refusal during the peer run illustrates the need to distinguish a transport failure from a domain assertion; the evidence cannot identify which peer component failed. [4,6–8]

## Q7.2 Fault-tree analysis (FTA)

**Representative request.** An engineer asks for the releases affected by a well-formed CVE already known to the selected source. Success means HTTP 200, a complete correct match set grouped by support status, and a response within AC-04’s 10-second bound. A quick but incorrect empty response fails the correctness check. The tree assumes reference fixtures and matching rules are correct and focuses on failure to obtain a timely valid response. [2–4,7]

![Figure 3. The system cannot produce a successful response within 10 seconds for a known CVE.](fault-tree.svg)

Any OR branch can cause the top event. Saturation or a cold instance needs a delay longer than the remaining time budget; a large candidate set needs enough scan, match and serialization work to exhaust that budget. Fixture and OSV branches describe different modes. Both depend on SQL, so their failure paths cannot be treated as independent for a probability calculation. A replacement instance may recover later; a 900-second platform deadline cannot ensure a 10-second application result. The observed five seeded HTTP durations were 13.6–15.9 ms in CI. Larger inventories and network conditions remain unmeasured. [3,4,6,7]

## Q7.3 Reliability decision and validation

F3 in the FMEA maps to the large-inventory AND branch in Figure 3. Add an index on normalized package identity to narrow SQL candidates before applying the existing exact-version and range matcher. This trades index storage and slower SBOM replacement for fewer rows to scan on each CVE request, and assumes package normalization preserves every supported match. The mitigation is proposed and untested. To validate it, compare complete results and source errors before and after on the same inventories, increase inventory size, and record query plans, peak memory and every request’s elapsed time against 10 seconds. [2–4,7]

## Q8.1 Regulatory compliance evidence

Phase 1 selected manufacturer vulnerability handling and reporting. The Phase 2 specification translates selected obligations into internal records, decisions and workflow support. Each status below concerns what this software can demonstrate. Only the manufacturer can establish actual awareness, assess reportability or prove a notification reached the appropriate authority. [1,2]

| Established obligation or supporting task | Implemented control and evidence | Disposition and consequence |
|---|---|---|
| Establish/support a product through its support period, Art. 13(8) | REQ-01: store supplied support end and compute supported through its UTC boundary; AC-01 tests past, current and future. | Supported for release tracking. The manufacturer still determines the appropriate period and provides updates. |
| Identify/document components and vulnerabilities, Annex I Part II(1); address/remediate vulnerabilities, Part II(2) | REQ-02 validates and stores a release-specific CycloneDX inventory (AC-02/03). REQ-03/04 use affected components and explicit source errors (AC-04/05). | Component inventory supported. Vulnerability handling partial. Coverage depends on SBOM quality, PURLs and advisory scope. Engineers must assess, test, patch and distribute updates; a 404 cannot certify safety. |
| Record awareness and classify actively exploited vulnerabilities, Art. 14(1); voluntary reports, Art. 15 | REQ-05 stores awareness, actor label, mandatory/voluntary classification and rationale. AC-06 verifies round-trip and rejects invalid cases. | Internal recording supported. The service cannot independently determine exploitation, awareness time or legal reportability. |
| Early warning within 24 h, vulnerability notification within 72 h, final report within 14 d of availability of corrective/mitigating measure, Art. 14(2)(a–c) | REQ-06 derives three deadlines from awareness/fix and recorded submissions. AC-07 checks equality at deadline, lateness, missing anchor and duplicate submission. | Deadline calculation supported for the selected vulnerability workflow. Actual filing and substantiation are manual. Severe incidents have a separate Art. 14(3)–(4) path; the one-month final deadline is outside the agreed workflow. |
| Prepare required notification material and transmit through the single reporting platform, Arts. 14(2), 16 | REQ-07 stores stage-specific fields and lists missing values (AC-08). A recorded submission timestamp is supplied by a user. | Preparation partial. No transmission, relay to CSIRT/ENISA, receipt validation or proof of a timely filing. A human must review completeness and retain the external receipt. |
| Preserve evidence of vulnerability handling, Art. 13 and Annex VII technical documentation; audit supports Art. 14 accountability | REQ-08 commits time/actor/action with each change, rejects log edits and preserves application data across restart (AC-09/10). | Supported for application history in ordinary operation. Resets on the grading DB deliberately erase it; actor identity is self-asserted. Durable production retention, verified identity and off-system evidence require additional controls. |

The dated HTTP and restart evidence is sufficient to examine field handling, deadlines and persistence. It does not supply a receipt from an authority, evidence of delivery of a patch, or external authentication of the recorded actor. [1,3,4]

## Q9.1 Threat model and security controls

Figure 1 in Q2.1 locates the external clients, tester, system, two data stores and optional import path at their trust boundaries. Protect the release inventory, incident classification and timestamps, stage reports, attribution history, session results and availability. The public course caller can submit JSON and choose an actor label. The service operator and database administrator have additional privileges; the advisory publisher can affect decisions through an imported generation. [3,6,7]

| Threat and affected path | Security requirement and existing control | Assumption or gap |
|---|---|---|
| T1. A caller reads or alters another user's incident data or supplies a false actor | REQ-05/08 need accurate history. Required nonempty actor header records the claimed user; SQL audit associates it with the mutation. | Open course service has no verified caller identity or tenant authorization. Attribution alone cannot establish identity. Keep synthetic data; deploy identity-based authorization before production use. |
| T2. Reset or clock change corrupts another grading run | REQ-08 isolation and deterministic test controls. Fixture injection/reset check actual DB/mode; session locking prevents overlapping adapter-managed runs; separate metadata DB preserves reports. | Direct public domain test controls can still interfere within the approved grading DB. Limit access and use per-session isolated state for a multi-tenant deployment. |
| T3. A supplied target causes the tester to send state-changing requests to an unintended service | Test runner isolation. Exact approved origins, loopback system target, bounded client calls and child transport guards reject redirect and proxy-based destination changes. | Depends on correct allowlist, DNS, trusted service administration and exclusive peer authorization. No assessment of arbitrary external targets. |
| T4. Malformed or contradictory SBOM/report writes damage inventory or history | REQ-02/07/08 integrity. Packaged schemas, validation, parameterized SQL and transactional replacement bind a change and audit event together. API returns 405 on audit modification; database triggers reject row update/delete. | Database owner can change schema; permitted reset can truncate. External tamper-evident archival remains a production gap. |
| T5. Stale or untrusted advisory data yields an incorrect decision | REQ-03/04 provenance. Official HTTPS origins, pinned schema checksum, reviewed import digest and transactional generation switch keep failed imports out of the active generation. Expired snapshots fail closed. | Digest integrity does not prove completeness or independent publisher authenticity. Source scope/refresh responsibility remains with operator. |
| T6. Sensitive diagnostics leak or resource demand interrupts the service | Confidentiality/availability of supporting workflows. Secret references keep DB credentials out of source; error handlers redact database failures; evidence recorder masks selected credentials. Resource and time controls in Q5 bound some work. | Free-text content can itself be sensitive. Unpaged audit reads and inventory scans still have resource risk. Restrict logs, review retention and measure realistic loads. |

## Q9.2 Security evidence and residual risk

| Control | Evidence method and result | Limit of conclusion |
|---|---|---|
| Actor validation and audit association (T1) | HTTP `test_release_requires_nonempty_user` and `test_ac09_every_change_is_logged_chronologically_with_user_and_clock` passed; actor and timestamp were checked. | No identity proof or role authorization tested or implemented. |
| DB identity, fixture isolation and session locking (T2) | Unit `test_legacy_reset_is_limited_to_disposable_databases`; HTTP `test_system_direct_setup_report_and_duplicate_session`; separate metadata store in topology. CI checks refusal, conflict and retained reports. | Cannot prevent direct changes on a legitimately selected public disposable DB. |
| Restricted tester transport (T3) | `tester-service/tests/test_transport_safety.py` plus isolated system/tester HTTPS contract integration. The tests verify target checks, rejected redirects and the exact registered target string against a local TLS bridge. | Coverage is of implemented guard paths and configuration, with no peer intrusion or live adversarial exercise. |
| Input, SQL and audit integrity (T4) | AC-03 negative SBOM cases, AC-08 invalid field, AC-09 immutability and the SQL rollback experiment passed. Review of `audit.py` identifies PostgreSQL triggers. The unit DDL assertion is static; the two 405 probes test the HTTP boundary. | A privileged database owner or grading reset remains outside ordinary append-only protection. |
| OSV source assurance (T5) | `test_official_schema_and_hash_validate_osv_not_fixture_format`, `test_snapshot_freshness_uses_wall_clock` and `check_osv_runtime.py` exercise rejected imports, stale activation and recovery in isolation. | Hosted service uses fixtures. Local checks do not establish completeness or continuous refresh of an operational feed. |
| Secrets, diagnostics and availability (T6) | Read-only Cloud Run/SQL configuration, generic readiness/DB failure tests, `test_evidence_records_provenance_and_redacted_json`, measured tester abort and recovery in the runner suite. | Redaction covers specified keys/patterns. Runtime IAM least privilege, dependency vulnerability coverage, resource saturation and real-data retention need separate assessment. |

The December 13 service configuration confirms the hosted tester’s exact two permitted system origins. The locally checked deployment renderer preserves both and rejects the tester port as a system target. Final CI exercised the ordinary and isolated TLS flows. Residual production risks include unauthenticated access, direct interference with grading state, privileged changes to stored history, advisory completeness and the cost of large scans. Resolve them with authenticated roles, isolated state per session, external retention, monitored source freshness and representative performance measurements. [3,4,6,7]

## Q10.1 Use, oversight, and retained work

Earlier phase records describe ChatGPT/Codex assistance with API implementation and tests, Gemini assistance with acceptance criteria and edge cases, and Claude assistance with Phase 5 reporting, audit and deployment changes. Chris checked CI and unpromoted revisions, Pataraphol compared fixtures and expected responses with the pod agreement, Ansh checked cloud configuration and traffic, and Jared compared diagrams with implementation and storage. These are historical review records. [8,14]

One accepted result was the grading deployment after the team rebuilt the correct grading target and checked startup before promotion. An earlier suggested build configuration produced a failed startup and was corrected. Another correction narrowed an agent-assisted test that asserted an internal error-code spelling beyond the shared 404 requirement. These decisions required a person to distinguish contract obligations from implementation details. [3,8,14]

For this submission Codex prepared the report and figures, inspected the active service revisions, verified the December 11 CI artifacts, ran the hosted suite twice against Team 6, and checked the deployment configuration against the two live target origins. When a check encountered a refused connection and the peer health SHA changed, a second complete run bracketed by health probes established which failure persisted. Codex reviewed the saved AC-03/06/08 examples against their expected values, checked the peer contract and AC-10 records, and verified the corrected portable tests against a local copy of the peer implementation. The team’s own human inspection and individual pledge entries remain open. No member’s approval of this December 13 report is asserted. [4,6,8]

## Q11.1 Sources and artifact references

The author, version and date accompany each source. Provider documentation was consulted for the December 4 resource inventory; the December 13 release and traffic checks are dated independently. The source package preserves the local evidence files even if classroom services or CI artifacts expire.

1. European Parliament and Council. *Regulation (EU) 2024/2847*, 23 October 2024. Arts. 13(8), 14(1)–(4), 15, 16, Annex I Part II and Annex VII. [Official text](https://eur-lex.europa.eu/eli/reg/2024/2847/oj).
2. Purdue ECE 30861 Team 2 and Pod J. *Phase 1* Q1.2 and *Phase 2* Q3–9, fall 2026. [Phase 1](../ECE30861%20Project%20Phase%201%20document.pdf) · [Phase 2](../ECE30861%20Phase%202%20document.pdf) · [pod shared specification](https://docs.google.com/document/d/1jRBiYWWyYGn-SjoQ4pHxduenk8bkCmpJAyVD0Wt8SP8/edit).
3. Pod J and Team 2. *CRA domain OpenAPI 1.1.0*, implementation, dependencies and persistence models. [Contract](https://github.com/Awesomegardener/ECE30861_Phase_3/blob/9c75c34d44c825e0c1adce447081eba078ce0df2/docs/openapi.yaml) · [engineering release](https://github.com/Awesomegardener/ECE30861_Phase_3/tree/9c75c34d44c825e0c1adce447081eba078ce0df2) · [design mappings](../design-requirements.md).
4. Team 2. *Final release validation*, GitHub Actions run 48883268960, 11 Dec 2026, SHA 9c75c34d44c825e0c1adce447081eba078ce0df2. [CI run](https://github.com/Awesomegardener/ECE30861_Phase_3/actions/runs/48883268960) · [release inventory and archive SHA-256](evidence/dec13/release-ci.json) · [JUnit](evidence/dec13/results.xml) · [restart log](evidence/dec13/ac10-restart.log) · [per-operation results](evidence/dec13/final-operation-status.json). [Corrected release results](evidence/dec13/final-code-ci.json) and [GitHub Actions run 49188230681](https://github.com/Awesomegardener/ECE30861_Phase_3/actions/runs/49188230681).
5. Purdue ECE 30861. *Student-facing Cross-team Testing Interface*, v0.4.2. [Course document](https://docs.google.com/document/d/1GhEVTw3a2tNJY2arfDyWgWS94kVYfgC7/edit) · [tester schema](../autograder-openapi.yaml) · [system schema](../system-test-openapi.yaml).
6. Team 2. *Deployed services, traffic and limits*, 4 and 13 Dec 2026. [Promoted builds, public checks and digests](evidence/dec13/final-deployment.json) · [Hosted report](evidence/dec13/final-hosted-tester.json) · [Pre-rollout record](evidence/dec13/live-revisions.json) · [initial probes](evidence/dec13/endpoint-checks.json) · [repeat probes](evidence/dec13/endpoint-followup.json) · [image-to-source and SQL measurements](evidence/deployment.json) · [merged configuration](https://github.com/Awesomegardener/ECE30861_Phase_3/tree/5a502c62ac6a7c20011f47926caab8162dd543a7/deploy).
7. Team 2. *ADR 0001: Local OSV snapshots*, 1 Nov 2026, and operator verification. [Decision](../adr-0001-osv-snapshots.md) · [runbook](../osv-snapshots.md) · [recorded real advisory sample](evidence/osv-sample.json) · [advisory GHSA-j8r2-6x86-q33q](https://osv.dev/vulnerability/GHSA-j8r2-6x86-q33q).
8. Teams 2 and 6. *Pod J test records*, Nov–Dec 2026. [Phase 5 results](../phase5-implementation.md) · [first December run](https://cra-phase3-tester-456725640364.us-central1.run.app/test/report?session_id=041d8c0d-0752-4bf6-a6ff-8ce41d5522a4) · [stable rerun](https://cra-phase3-tester-456725640364.us-central1.run.app/test/report?session_id=f3c24266-877b-43fe-aa6a-b3fbee64a34e) · [before](evidence/dec13/retest-before.json) and [after](evidence/dec13/retest-after.json) health checks. The peer supplied its suite revision in correspondence. [Archived reverse tester report](evidence/dec13/team6-on-team2-report.json) and [Team 2 system coverage](evidence/dec13/team6-on-team2-system.json) were independently retrieved for the same session. [Team 6 live AC-10 record](https://github.com/sanjayriram44/ReleaseGate/blob/cdf86de16366e5bc32e613d8997dd12f47b266c9/docs/test-reports/2026-12-13-deploy-full.md) · [Team 6 restart and autoheal CI](https://github.com/sanjayriram44/ReleaseGate/actions/runs/49184502174/job/151305417854) · [Peer OpenAPI](https://github.com/sanjayriram44/ReleaseGate/blob/cdf86de16366e5bc32e613d8997dd12f47b266c9/docs/openapi.yaml) · [Corrected suite on peer replica](evidence/dec13/peer-final-verification.json).
9. Google Cloud. *Configure memory limits* and *Configure service CPU limits*, Cloud Run. [Memory](https://docs.cloud.google.com/run/docs/configuring/services/memory-limits) · [CPU](https://docs.cloud.google.com/run/docs/configuring/services/cpu).
10. Google Cloud. *About instance settings* and *Configure database flags*, Cloud SQL for PostgreSQL. [Storage and machine](https://docs.cloud.google.com/sql/docs/postgres/instance-settings) · [flags](https://docs.cloud.google.com/sql/docs/postgres/flags).
11. Google Cloud. *Configure request timeout for services*. [Cloud Run request timeout](https://docs.cloud.google.com/run/docs/configuring/request-timeout).
12. Google Cloud. *About instance autoscaling* and *Quotas and limits*. [Autoscaling](https://docs.cloud.google.com/run/docs/about-instance-autoscaling) · [quotas](https://docs.cloud.google.com/run/quotas).
13. Google Cloud. *Create, edit, or delete budgets and budget alerts*. [Cloud Billing](https://docs.cloud.google.com/billing/docs/how-to/budgets).
14. Purdue ECE 30861 Team 2. *Gradescope submissions, Phases 3, 4 and 5*, Q8 on tools and review, fall 2026. Supplied course records. *Project Phase 6 — Final Delivery*, Gradescope Q1–11, accessed 13 Dec 2026.
