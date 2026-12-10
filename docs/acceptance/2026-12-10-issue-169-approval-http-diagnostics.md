# Issue 169: Approval HTTP diagnostics acceptance

## Scope and baseline
Base main: `698d8c5cf86508dda7b56e0d995dcdf0cef5eb68`. PR #215 is merged.
The fixed Collector blob from the consumed one-shot request was
`5c8dc8153050abddca29e1ad32cbb978fdfca497`; this change has distinct bytes
and a new SHA256. Owner grant 7576457508 has an ExecuteOnce invocation record
and is never reused.

Changed files: Collector, its pure Mock suite, and this design/acceptance record.
`SafeEvidence.ps1` was not changed. No local `.local/cim-onequery-v1` directory
was created or prepared.

## Source identity
| File | Bytes | SHA256 |
|---|---:|---|
| `scripts/Collect-CimEvidenceOnce.ps1` | 29923 | `8b81b25656262caed9082b1ace589adef37ef672ceebdedc05126055793c49b6` |
| `scripts/Test-Collect-CimEvidenceOnce.ps1` | 36790 | `45b49603f24e326272f9acf2addac53361e155e75914b7c27a2c85f709400e81` |
| `scripts/SafeEvidence.ps1` unchanged | 15991 | `057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb` |

## Design and implementation
Added stable `HttpRequestStage` values `OwnerCommentGet` and
`IssueCommentsPageGet`, with `ApprovalPhase` `Initial` or `Revalidate`.
Issue-comment requests record only page numbers 1–5. Diagnostic values are fixed
scalar fields: HTTP status, supported .NET `HttpRequestError` enum when
available, bounded CLR exception types, signed HResults, elapsed milliseconds
capped at 60,000, and EvidenceStatus. Missing values are `NotObserved`;
throwing property getters are `Unreadable`.

Extraction does not read message text, body, URL, headers, credentials, process
details or paths. Records are depth 1 and capped at 2,048 UTF-8 bytes. Diagnostic
extraction errors are caught and cannot replace the original failure. Initial
Approval failure stays Blocked before reservation/query; Revalidate failure
stays Blocked before query. Existing authorization and cleanup gates remain.

## Regression-first evidence
The final suite contains 83 existing authorization, fail-closed and cleanup
regressions plus 20 new HTTP-diagnostic checks.

| Stage | Tests | PASS | FAIL | Result |
|---|---:|---:|---:|---|
| Unchanged Collector + final regression suite (RED) | 103 | 87 | 16 | expected diagnostic assertions failed |
| Modified Collector + same final suite (GREEN) | 103 | 103 | 0 | pass |

New checks cover owner-comment, comment-list and pagination request stages;
401/403/404/429/500; statusless HttpRequestException; timeout; synthetic DNS,
TLS and connection exceptions; unreadable InnerException/HResult extraction;
sensitive-string exclusion; Initial and Revalidate Blocked behavior; zero
query/reserve on initial failure; zero query on revalidation; propagation into
the result; and mismatch between consumed Collector identity and changed bytes.

PowerShell 7.6.9 Core executed the pure Mock suite. Synthetic network exceptions
are test fixtures only and are not a real Windows network diagnosis. The suite
reported zero real HTTP, CIM, context observation, diagnostic directories,
Worker, SQLite, DDL or Construct calls. The AST check retained exactly one
module-qualified CIM call site, unchanged and unreachable from tests.

## Verification limits and delivery state
No GUI, offline installation/UAT or SafeEvidence disk scenario was run. The
Draft PR's standard Windows CI run is
[48521555432](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/48521555432),
at implementation commit `cbbae2daa8196afd293025cacfc232c63b89677f`:
.NET restore/format/build/test **PASS**; Tauri build and startup checks **PASS**;
Python backend job **FAIL** (1,375 tests, 1 failure). The failing test was
`test_full_pipe_deadline_cancels_only_own_io_and_cannot_retry`; its close
cancellation returned 1168 instead of expected 0. This PR changes only the
Collector PowerShell, its tests and Markdown; the failing pipe test's code was
not changed, and the failure is not attributed to this slice. No rerun was made.
The preceding main run on the same base, [48467632964](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/48467632964),
completed all 3 jobs successfully with 1,375 Python tests. That is comparison
evidence, not proof of the failure's cause.

The standard PR workflow also built its Windows installer and uploaded a
private offline acceptance-kit artifact. No portable ZIP release asset, GitHub
Release or merge was created.

```text
migration_allowed=false
preparation_allowed=false
Verified Quiescent=false
Descriptor NOT GENERATED
S3-A NOT RUN
```

## Later HTTP-only authorization contract
A separate future request will be prepared for Owner review. It will bind the
new Collector commit and SHA256, unchanged SafeEvidence SHA, GET-only endpoints
(single comment plus #169 comment pages 1–5), maximum six GETs per approval
phase, existing five-second timeout, allowed bounded fields above, exact
execution environment, no CIM/Worker/SQLite/Construct, and a fresh evidence
destination plus explicit UTC window. This report does not sign or issue that
authorization.
