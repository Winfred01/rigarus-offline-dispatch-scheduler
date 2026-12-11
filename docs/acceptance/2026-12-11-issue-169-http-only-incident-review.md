# A-M1-HTTP-Only-Incident-Review — actual engineering evidence

## Verdict and baseline

**PASS — Review Qualified**, limited to the reviewed HTTP-only procedure and
the two named isolated test entrypoints. This permits an unsigned execution
request; it is neither an Owner Grant nor real HTTP acceptance. Original PR225
readiness was INCOMPLETE and its two restriction events remain historical facts.

Fresh main `92b9593b38a7744b7f897e2d3500fd4d6f1ea52c`; PR221–225 merged.
Public repository; Issue169 OPEN,69 comments retrieved, no later same-scope
grant/result or open PR at inspection. Main
[Windows CI375](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/48712538123)
is CANCELLED: .NET/Tauri success, Python cancelled, sidecar jobs not completed.
No rerun was requested. Historical CI374 PASS is not substituted for current CI.

Executable source commit: `87455eaf02abb6609bcfffb112f44ac37abaf474`.
All four proposed execution files equal this commit's Git blobs and actual bytes.
Final clean checkout/review-artifact commit is separately identified in the
Draft PR and Issue receipt. No automatic merge, Issue closure or Release.

## Incident A1 — default transport chosen instead of Fake

| Trace element | Finding / evidence classification |
| --- | --- |
| Original path | Test-ApprovalHttpOnlyReadiness.ps1, case `actual transport command binds fixed flags without sending` → Invoke-HttpOnlyTransport → unqualified Invoke-WebRequest; recorded in operator-gap-red.json |
| Binding | Historical simple function declared Address only. `-Command $fake` became two unused arguments; no strict parameter binding error. The intended Fake was not injected into the actual call site |
| Resolution | With no effective fake at that call site, the unqualified command resolved to the real PowerShell Web Cmdlet. A fake in another local scope is not a replacement for the selected transport |
| Result | Real Cmdlet Attempted once; HttpRequestException returned. Catch/report handling occurred after the command attempt |
| Current verification | Source Verified against contemporaneous correction/logs and current source; Mock Verified with an in-memory simple-function canary. It selects MEMORY_DEFAULT and leaves two arguments unused. No historical real command was rerun |

Original development source was transient/uncommitted; the retained event record
and test output establish this chain, not a byte-perfect archived transient file.
Current strict-binding and missing-Fake regressions independently verify the fix.

## Incident A2 — throw-only debugger action continued execution

| Trace element | Finding / evidence classification |
| --- | --- |
| Original path | Same test/unsupported Fake path, now with Set-PSBreakpoint action incrementing a counter and throwing; operator-guarded-red.json |
| Fake selection | The unsupported argument still did not replace the default transport |
| Debugger | Counter2 proves action hits, not two physical sends or exclusion. PowerShell7.6.9 Breakpoint.Trigger invokes Action, returns Break only for BreakException, catches other Exception and returns Continue |
| Resolution/result | The real Cmdlet was attempted a second time and returned HttpRequestException. Error handling did not prevent invocation |
| Current verification | Source Verified using the pinned upstream implementation. No breakpoint/Web command replay was performed |

The upstream behavior is visible in
[PowerShell v7.6.9 Breakpoint.cs, Trigger](https://github.com/PowerShell/PowerShell/blob/v7.6.9/src/System.Management.Automation/engine/debugger/Breakpoint.cs#L95-L118)
and the [Set-PSBreakpoint Action contract](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/set-psbreakpoint?view=powershell-7.6#-action).
Debugger callbacks, including the later process-exit action, are no longer used
as this suite's isolation boundary. The old guard-presence assertion and its
never-incremented HForbidden counter could not prove absence of command execution.

For **both** events: Physical Request NotObserved; response/status/body
NotObserved; Real HTTP Acceptance NOT RUN. HttpRequestException does not identify
DNS, TCP, TLS, proxy, policy, permission or server cause. Both historical literal
RealHTTP=0 claims remain invalid, explicitly corrected; logs are not rewritten.

| Preserved local historical record | SHA256 of unchanged bytes |
| --- | --- |
| operator-gap-red.json (38 cases,31 PASS/7 FAIL) | 6300fcf7f2b5b3e736a6c8b1426a96781ba165f107bbf0522c1bb33aeaa2cea3 |
| operator-guarded-red.json (39 cases,31 PASS/8 FAIL) | 12ac3ba12decc8d0f62a853121c17939e1c7d13cf7e603f0780affdbf58cff11 |
| unintended-transport-attempt.local.json correction | df45c62adb136f064f60e50193d6191b231fad4608bdcf138df441becc1ccdc6 |

Raw records and private locations remain local. The original
[225 acceptance](2026-12-10-issue-169-http-only-readiness.md) and
[Issue correction7609622161](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7609622161)
remain intact. This review does not turn the old runs into compliant tests.

## Strict test boundary and Regression-First

Missing or null Command now throws HTTP_ONLY_FAKE_REQUIRED before transport
selection. CmdletBinding rejects unknown parameters. The separately named live
adapter is selected explicitly only by the future approved operator and never
projected into tests. No Collector/SafeEvidence/Writer/product/workflow change.

HttpOnlyPureTestHarness creates EMPTY InitialSessionState, registers only seven
safe cmdlets and17 selected pure function definitions, disables module autoload
before opening, clears application/external-script access and imports no provider
or live definition. Source is parsed as data, never dot-sourced in that runspace.
Static command/type/member/assignment allowlists reject unsafe code before opening
the runspace. Every case checks forbidden command resolution, including qualified
names, before and after execution. Isolation failure aborts the suite. Closures
and cleanup errors cannot install a real Cmdlet through these audited sources.

This contains the **finite, reviewed repository tests**. FullLanguage is not an
OS sandbox for hostile arbitrary scripts; changing the controller, projection,
types, bootstrap or test sources requires a new review. No OS firewall, proxy,
certificate, permission, policy or identity was changed. No known real-network
escape remains in these two approved entrypoints.

The original Collector159/SafeEvidence52 entrypoints import broader definitions
and CimCmdlets and use different interception assumptions. They are **NOT RUN**
and are not claimed to be contained by this review. They must not be substituted
for the two reviewed entrypoints in the next HTTP-only task. Relevant unchanged
diagnostic functions are instead projected and exercised by the new pure suite.

| Actual run | Result / interpretation |
| --- | --- |
| Initial runspace prototype | 51 cases,38 PASS/13 FAIL: function definitions were local to a wrapper and unavailable to module closures. Fixed harness registration scope; not13 product defects. Original output retained |
| Final RED before transport fix | 51 cases,49 PASS/2 FAIL: missing/null Fake. Missing Fake reached only CommandNotFoundException in an empty runspace, never a real Cmdlet |
| Same51 tests after minimal fix | GREEN51/51,0 FAIL/0 SKIP; identical test/controller bytes across this RED/GREEN pair |
| Final expanded reviewed suite | PASS61/61,0 FAIL/0 SKIP; original49 scenarios preserved, with static entry/real-capability assertions replacing unsafe direct-entry/breakpoint-presence checks |
| Pre-execution isolation injections | PASS11/11,0 FAIL/0 SKIP: unqualified/qualified Web, qualified REST, import, HttpClient, file IO, dot source, child process, dynamic command/member and autoload mutation all rejected before execution |
| Later baseline replay qualification | Final hardened source gate refused the old live default before opening a runspace. This is a static refusal, not another RED runtime result; no old real scenario replay |

The paired51 test SHA256 was
7168f348c2918163555ed1e87d1a3df8dd06609917eba6671258b7bef34c6fd3;
controller88bf702c94726a0dd728f224c8aaa6335d259db41da70b25c30d24cee6abcca5.
Later additions strengthened source rejection and expanded cases; do not pretend
these final artifacts were identical to that earlier pair.

Final cases include32 synthetic HTTP status/stage/phase combinations (401/403/
404/429/500/502/503/504), DNS/TCP/TLS exception constructors, timeout versus task
cancellation, pagination failure/full fifth page, Initial/Revalidate, no retries,
unreadable inner fields, valid-candidate2048/2049 byte edges, serialization failure,
illegal enums/incomplete fields, sensitive strings, missing adapters, original
HTTP versus save failure, duplicate use, cleanup and manifest failures. All are
synthetic; no diagnosis of the historical physical network follows.

| Local reproducible result | SHA256 |
| --- | --- |
| isolation-final-red.json | 1d64f9438cffb5145ccbc8ca3bd2177270ae308a2e01903dd01f84650da0cb4b |
| isolation-final-green.json | 354a79634d6d76b57ea762fd8430176de79d68d073c19bbfa77de520756485a2 |
| final-green61.json | 3f9be9eadfa42131934667d97ec352dfce28ef1a0ad7d39d286bd33fd65ffe2e |
| final-guard11.json | dd638821bae62466c0a6f35c35ab7c92267385c30bea92443257310fee695504 |

Commands: `./scripts/Test-ApprovalHttpOnlyReadiness.ps1` and
`./scripts/Test-HttpOnlyPureIsolation.ps1`, PowerShell7.6.9/Core/FullLanguage,
.NET10.0.14, Windows11 x64/build26200, non-admin, original :workspace context.
No HTTP evidence directory created; target remained absent. Metadata observation
does not replace future source/ACL/environment preflight or formal quiescence.

## Operator, Grant and evidence findings

| Area | Source/Mock Verified conclusion and limits |
| --- | --- |
| GET allowlist/binding | Exact selected owner comment plus169 comments pages1–5/per_page100; Initial/Revalidate each<=6, total<=12; strict named binding; redirects0/retries0, connection5s/operation5s. No alternate endpoint/client/credential |
| Budget |90s soft checks before/after GET; stop on failure/overrun. Application GET admissions are not physical packets; neither5s settings nor90s soft checks are a hard process termination guarantee |
| Grant | Exact distinct25-field packet, Winfred01/OWNER/issue/latest/unedited, new<=24h seconds-Z window, all source/runtime/hash bindings; Initial and Revalidate. Edited/revoked/later/conflicting/expired/old grants deny. Connector success cannot substitute |
| Consumption | Exclusive directory reserve consumes immediately, including partial setup failure. Existing root/tag refuses; no overwrite, delete, retry or alternative directory |
| Writer | Fixed UTF8 schemas; diagnostic<=2048 bytes;16 fixed files<=86016 bytes; per-GET independent records, CreateNew/FileShare.None/Flush(true)/readback/exact SHA256, manifest. Native directory and actual disk operations Source Verified only, NOT RUN |
| Failures | HTTP primary retained separately from save/cleanup secondary types. Partial files retained. Immutable result.json is a pre-manifest checkpoint with FinalSaved=false; only the final receipt plus verified manifest can establish persistence. Save/cleanup uncertainty remains Incomplete, never false PASS |
| Privacy | No Token/Authorization/raw headers/request URL/body/Message/private path/process metadata in evidence schema. Synthetic sensitive strings remain in exceptions but are absent from returned diagnostics |

Collector and SafeEvidence remain unchanged, including224's Unreadable/fallback
fixes. No new product defect is established. Existing PowerShell/.NET AST,
runspaces, JSON and hashing suffice; no new network library, dependency, package,
license or product runtime is introduced. See the
[Design-First plan](../design/2026-12-11-issue-169-http-only-incident-review.md).

## Remaining authority and employee path

The [updated unsigned Owner request](../design/2026-12-10-issue-169-http-only-readiness-owner-request.md)
contains all exact hashes and the newly reviewed private-root digest. Owner must
review this incident disposition and new root/context, exact executable source
and clean checkout, assembly identities, procedure/writer, GET/budget meaning,
exclusive directory, save/stop/consumption rules and a fresh UTC window, then
publish a genuine independent GitHub approval. No future ID/window is invented.
7574243635,7576457508 and any old CIM/Construct/migration grant cannot be reused.

Real HTTP-only, native reservation/flush/readback and real Collector ExecuteOnce:
NOT RUN. Real CIM/WMI, Worker/Sidecar, SQLite/DDL/backup/restore/migration,
Construct/S3-A, product builds, GUI/offline, ZIP/Release: NOT RUN by task scope.
Full product CI/locked restore/build is intentionally NOT RUN; [skip ci] prevents
the prohibited workflow activities without changing workflows or required checks.
Parser/UTF8/whitespace, documentation links, staged privacy and exact source/scope
checks are recorded in the final Draft/Issue receipt with actual results.

Only a separately approved single HTTP-only result can identify a failing stage
and available status/error/types/HResult/elapsed/save outcome. Review that result
before seeking a new independent CIM-OneQuery grant. It does not recover old
exceptions, prove participant exclusion or approve Construct. Employee skill
SQLite persistence still needs formal quiescence, fresh Construct/human freeze,
S3-A, approved store/schema/migration and atomic EmployeeSave/native reopen
acceptance. Bulk import, WorkItem skill counts, scheduling skill validation,
Windows business acceptance and ZIP follow in the stated order. ZIP stays paused.

`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`.
Descriptor NOT GENERATED; S3-A NOT RUN. Completed review stops here.
