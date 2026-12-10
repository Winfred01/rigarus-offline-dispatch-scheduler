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
| `scripts/Test-Collect-CimEvidenceOnce.ps1` | 42692 | `7cb08cb75c2eb89cf9c76521cd1bdd8e7702ae7dc2a6248986ec0d89d73bd24e` |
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

## PR #221 review correction and bounded CI diagnosis

A fresh GitHub fetch after the prior report showed PR #221 was already merged
at `5c0e8016099167064025831dc6ffd9b68e194ba7` (merge time 2026-12-10T10:47:14Z).
The earlier Draft-state description records the state when that report was
written; it was not a claim that the PR remained open. The current changes are
therefore prepared as the minimum follow-up Draft PR against the current main.
No merge was performed in this follow-up.

Regression-first evidence on PowerShell 7.6.9 Core, using the same pure Mock
suite against unchanged main Collector bytes, then the corrected Collector:

| Stage | Total | PASS | FAIL | Live HTTP / CIM |
|---|---:|---:|---:|---:|
| Unchanged main Collector + expanded regression suite (RED) | 113 | 107 | 6 | 0 / 0 |
| Corrected Collector + same suite (GREEN) | 113 | 113 | 0 | 0 / 0 |

The six RED cases were the three EvidenceStatus classifications, the two safe-fallback cases (oversize serialization and serializer failure), and arbitrary-enum rejection. Valid and undefined exact HttpRequestError enum checks are also covered. Existing authorization, resource-cleanup, query/reservation count, LatestId/source identity and AST regressions remain in the 113-case suite. `SafeEvidence.ps1` remains byte-for-byte
unchanged. No `.local/cim-onequery-v1` directory was created.

### Pipe failure evidence (separate; no pipe code changed)

The original failed CI run is preserved:
[run 48521555432](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/48521555432),
job 149065305086, `test_real_full_pipe_deadline_cancels_only_own_io_and_cannot_retry`.
It reported send cancellation success/error 0; close cancellation failure/error
1168; I/O error 995; thread exited; handle close succeeded; observation_lost was
false. The current `_cancel` implementation assigns every attempted cancellation
to the scalar `cancel_result`, so a later close attempt can replace an earlier
send result; the per-attempt observation list retains both values. The existing
pure fake test explicitly asserts this overwrite behavior. Source inspection
shows cancellation targets the retained handle for this object's output thread,
whose process/thread identity was checked at construction. The failure log shows
thread exit and handle release, so it contains no evidence of a leaked thread or
unclosed handle. The 1168 result is consistent with a later cancel request
finding no outstanding synchronous I/O; this is an inference from the API result
and ordering, not a proven root cause. The failing real-pipe assertion and the
separate fake test encode different expectations for the scalar field. No pipe
assertion, timeout, cancellation, error handling, or production code was changed.

### Follow-up CI

A normal Windows CI run will be started on the follow-up Draft PR after the
Collector changes. Its run URL, commit, full job results, test count and artifact
status will be recorded here after completion. The earlier failure above will
remain visible in this report. If the pipe test fails again, the follow-up stops
with that separate evidence and no further pipe changes.

```text
migration_allowed=false
preparation_allowed=false
Verified Quiescent=false
Descriptor NOT GENERATED
S3-A NOT RUN
```
### Follow-up source identities

| File | Bytes | SHA256 |
|---|---:|---|
| `scripts/Collect-CimEvidenceOnce.ps1` | 35346 | 011b219b382943e49494be96e194da1e1b2132c2bb9e15bc348a606117a840e3 |
| `scripts/Test-Collect-CimEvidenceOnce.ps1` | 42692 | 7cb08cb75c2eb89cf9c76521cd1bdd8e7702ae7dc2a6248986ec0d89d73bd24e |
| `scripts/SafeEvidence.ps1` (unchanged) | 15991 | `057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb` |

The expanded suite retains all 103 previously passing authorization/resource
regressions and adds the diagnostic status/bounds/type checks. Exact suite count
is recorded above. This follow-up source identity is separate from the already
consumed one-shot grant and cannot reuse it.