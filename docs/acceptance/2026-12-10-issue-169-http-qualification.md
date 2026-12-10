# Issue169 Approval HTTP qualification - actual synthetic evidence

## Fresh source review

Fetched main `90d324e86953af48a1a8efc639f7fd2daaddba9a`; PR221/222/223 all
merged. Latest main [CI373](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/48622645582)
is3/3 PASS; its backend log reports1379 unittest PASS plus32 packaged-sidecar
tests. PR223's [exact-head CI372](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/48602250120)
also passed. These are verified existing remote records, not tests initiated by
this qualification or evidence that true Approval HTTP/CIM is now working.
All67 Issue169 comments were retrieved; the reviewed latest7580611797 is the
Approval HTTP block.

[Pre-code compliance mapping and plan](../design/2026-12-10-issue-169-http-qualification.md)
records the selected scope. Reviewed documents' last-changing revisions:

| Source | Revision |
| --- | --- |
| AGENTS | 880c79b64f058d3f68dd164c84a337e22113392f |
| DEV-DESIGN-CHECKLIST | d3b9bea778529c47bb502e59914cbdd0100697a0 |
| Project plan00 / decisions10 | f03594c6b0eed646826c5dbd410b7e38f4852ca3 |
| Delivery09 / acceptance05 | 73f5813d37335164dfba9592c3c5171c9fe7bebe |
| Architecture02 | c98e6df34025cdd85500093853a265eb265abc4d |
| Data model03 | b20bd30256334c1284dac3753fbb275b24104ebf |

Also reread December9 CIM-onequery design/request, December10 Approval HTTP
design/acceptance and Pipe contract/acceptance; Collector, SafeEvidence, all
Collector/SafeEvidence test sources (disk drivers read only), employee foundation
implementation and A-M1-Construct design. UTC file mtime, SHA256 and revision
inventory stays local. UI originals N/A: no UI/employee/schema implementation.

## Proven gaps and minimum fix

1. Some scalar validators rejected Unreadable. Failed property reads set only
   aggregate EvidenceStatus while their actual fields stayed NotObserved. An
   unreadable Exception could become the wrapper's readable CLR type. Preserve
   field-level unknowns and never substitute a wrapper as the failed exception.
2. The fixed serialization fallback correctly erased phase/stage, but the core's
   exact-phase copy then dropped it. Retain that same constant fallback only in
   an actual Approval/Revalidate failure; do not invent phase or change failure.

PR221/222 already implement stages/phases, bounded status/HResult/types/elapsed,
exact defined HttpRequestError, safe fallback/2048-byte cap and default denial.
They are substantially complete but did not fully satisfy the present per-field
and final-result contract. No HTTP endpoint, header, timeout, retry, authorization,
source gate, SafeEvidence, Pipe, query, resource or employee rule changes.

## Regression-first results and fixture correction

Windows build26200/x64, PowerShell7.6.9/Core/FullLanguage, .NET10.0.14,
non-admin workspace. Only in-memory Fetch/clock/owner/context/query/write/cleanup
adapters and synthetic exceptions. No real context adapter or CIM provider call.

| Stage | Total | PASS | FAIL | Product source |
| --- | --- | --- | --- | --- |
| Current main original suite | 113 | 113 | 0 | unchanged Collector011b219b... |
| First expanded-suite development run | 159 | 140 | 19 | unchanged Collector; includes3 fixture errors below |
| Final identical qualification suite RED | 159 | 143 | 16 | unchanged Collector011b219b... |
| Same suite GREEN, before LF normalization | 159 | 159 | 0 | minimal diagnostic changes |
| Same suite final GREEN | 159 | 159 | 0 | pinned final product source below |
| Unchanged SafeEvidence pure regression | 52 | 52 | 0 | in-memory fake filesystem only |

The first expanded run had three test-fixture errors: undefined HttpStatusCode599
PowerShell cast, and two pagination closures whose script state was isolated.
Corrected the fixture to defined504 and same-script memory transport before the
final RED run, with Collector still unchanged. All initial logs are retained;
those three failures are not counted as product defects. No product assertion or
deadline was weakened. Final RED/GREEN use identical test-file SHA256 below.

The16 proven RED failures: eight per-scalar Unreadable cases, six unreadable
exception/property cases and two constant-fallback propagation cases. All113
existing cases passed in both final RED and GREEN.46 added qualification cases.

| Required category | Actual synthetic coverage |
| --- | --- |
| DNS / TCP / TLS-certificate shape | HttpRequestException with HostNotFound SocketException / ConnectionRefused SocketException / AuthenticationException; no real-cause inference |
| 401/403/404/429/5xx | exact401/403/404/429/500/502/503/504 codes; default failure/no retry |
| Timeout vs cancellation | TimeoutException; TaskCanceledException with TimeoutException inner vs task cancellation without inner; absence of cause remains unknown |
| Pagination and both phases | Actual helper composition through two successful memory streams then page2 failure, Initial/Revalidate;3 Fetch attempts, streams closed,0 query |
| Unreadable inner/exception/status/enum/HResult | field-specific Unreadable, no wrapper substitution or sensitive getter invocation |
| Serialization and size | valid full candidates reach throw, nonstring, invalid Unicode,2048 accepted/2049 fallback and multibyte >2048; exact constant fallback |
| Illegal enums / missing fields / malformed JSON | fixed schema/missing/extra/nested/undefined enum refusal; malformed stream and incomplete GitHub envelope block, close and do not query |
| Sensitive strings | raw Message/headers/body/URL/private-path values excluded; sensitive getters never projected |
| Default refusal and resources | inherited113 checks plus Initial/Revalidate fallback cleanup, original failure retained, no stale diagnostic reuse |

## Exact product identity and static verification

Source commit `b5d592509409bd22f35de5e581925b2612d384a8`; later docs-only commits
do not change these files. Collector LF normalization ensures actual bytes equal
the committed Git blob; no old source or frozen package was normalized/modified.

| File | Bytes | Actual SHA256 |
| --- | --- | --- |
| Collect-CimEvidenceOnce.ps1 | 35979 | 45ef6969c9a181b1c2077a584396c96e222447700d9002577eb6f5bce619747a |
| Test-Collect-CimEvidenceOnce.ps1, same final RED/GREEN | 54887 | 08d6394057e9afb3300da3e0392280d38296f1623d36885e2da2ba5703b75a29 |
| SafeEvidence.ps1, unchanged | 15991 | 057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb |

AST comparison PASS:14 other Collector functions unchanged; core changes only
diagnostic attachment, all other orchestration text unchanged. SafeEvidence and
Pipe implementation/test Git blobs unchanged. Four PowerShell AST/strict-UTF8
checks PASS; the Collector suite also retains its one exact module-qualified CIM
call-site AST assertion. This is static inspection, not query execution.
Product commit staged privacy805 paths PASS and diff whitespace PASS. Final
five-file scope/807 indexed paths privacy PASS;3 Markdown/2 relative links,
UTF8/fences/conflict-marker checks PASS. Final commit identity is in the Draft PR.
Raw inventories, RED/GREEN JSON, original errors and paths remain local.

## Independent real-test request and limits

[HTTP-only unsigned Owner request](../design/2026-12-10-issue-169-http-only-owner-request.md)
pins the product SHA, real file hashes, environment and private-directory digest;
GET-only exact scope,6/phase and12 total,1..5 pages,5s requests/90s soft boundary
budget, exclusive new local evidence,2048-byte diagnostic cap, stop/cleanup rules
and fresh independent Owner decision. No grant is supplied or exercised here.

This branch's complete product CI/builds are **NOT RUN**, intentionally [skip ci]:
standard CI starts prohibited Sidecar/SQLite/Pipe/installer/packaging activity.
No workflow/check/gate is changed, and old green CI is not inherited. No SafeEvidence
real-disk driver, true Approval HTTP, real ExecuteOnce, CIM/WMI, Worker/Sidecar,
SQLite/DDL/Backup/migration, Construct/S3-A, ZIP, GUI/install or Release execution.
GitHub connector reads for repository/PR/CI review and the separately requested
Issue169 update are not collector HTTP qualification requests.

Engineering pure-contract checks pass within that scope. Human review/merge,
independent real HTTP-only approval, then new precise CIM approval and later
participant/Construct/freeze/S3-A/store/atomic EmployeeSave/native acceptance
remain outstanding. Current HTTP and original CIM causes remain Unknown.

`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`.
Descriptor NOT GENERATED; S3-A NOT RUN. ZIP paused; no Issue closure or auto merge.
