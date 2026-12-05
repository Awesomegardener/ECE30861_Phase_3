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
