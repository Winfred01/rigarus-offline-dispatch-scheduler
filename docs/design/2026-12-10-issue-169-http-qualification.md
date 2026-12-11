# Issue169 Approval HTTP contract qualification - Design-First

## Current inspection and boundaries

Fresh fetched main: `90d324e86953af48a1a8efc639f7fd2daaddba9a` (PR223 merge).
PR221 merged at `5c0e8016099167064025831dc6ffd9b68e194ba7`; PR222 merged at
`d0c66fe55d1de9dd8458d0011f88474de268ad08`; PR223 merged at current main.
Main Windows CI373/run48622645582 and PR223 CI372/run48602250120 completed
successfully, three jobs each. These are historical baseline results, not this
branch's pure qualification. All67 Issue169 comments were retrieved; latest
7580611797 records an actual Approval HTTP block before any CIM query. Its
network cause remains Unknown. No old CIM grant is reusable.

Use one isolated `codex/issue-169-http-qualification` branch. Preserve root
README/untracked design work, existing evidence, frozen packages and Guards.
Repository visibility is public. No original designs, private paths or raw logs
may be uploaded. UI design figures are not applicable: this slice changes only
diagnostic scalar projection and pure tests; no desktop UI or employee workflow.

Reread current AGENTS, DEV-DESIGN-CHECKLIST, project plan00, delivery09,
architecture02, model03, acceptance05 and decisions10; the December9 onequery
design/owner request, December10 approval diagnostic design/acceptance and pipe
contract; Collector, SafeEvidence and their test sources. Full file identity,
SHA256, UTC checkout mtime and last-changing revisions are recorded in the local
`http-qualification-evidence` inventory. Checkout time is not authority. Applicable
employee scope remains the Issue169 foundation/persistence and separately gated
migration path; no old planning statement authorizes a writer.

## Design Compliance Checklist

| Requirement / authority | Existing current implementation | Required qualification / change |
| --- | --- | --- |
| Current owner: fixed GET stage and Initial/Revalidate | Existing Get-CimOnceLiveApproval supplies OwnerCommentGet / IssueCommentsPageGet and1..5 pages | Retain exact flow; test real helper composition with memory Fetch only |
| Current owner: each diagnostic field permits NotObserved/Unreadable | Several numeric/context validators reject Unreadable; failed getters set aggregate Unreadable while affected fields remain NotObserved | RED tests per scalar and unreadable Exception/InnerException; preserve affected-field truth |
| Current owner: constant safe fallback survives output | Constant fallback loses phase and core copies diagnostics only on exact phase equality | RED Initial/Revalidate fallback propagation; retain constant fallback without inventing phase |
| Existing221/222: exact HttpRequestError type/defined value, bounded types/HResults/status/elapsed | Implemented | Preserve; repeat synthetic DNS/connect/TLS/status/cancel/timeout, invalid enums and sensitivity checks |
| Existing222: fixed11-scalar object /2048 UTF8 bytes | Implemented, but old oversize/serializer tests use invalid candidates and return before serialization | Reach serializer with valid full candidate; test actual byte boundary, oversize, invalid Unicode and serializer throw |
| Approval/query/resource safety | Existing default-deny, strict owner/source, no retry, finally cleanup | Keep all113 existing pure regressions; add incomplete JSON/envelope and fallback cleanup cases |
| Owner: no live diagnostic or runtime/database activity | Pure mocks only this session | Real HTTP, real ExecuteOnce, CIM/WMI, Worker/Sidecar, SQLite/DDL/Backup/migration, Construct/S3-A, ZIP and Release remain NOT RUN |

These are diagnostic fidelity gaps, not evidence of the real DNS/TCP/TLS cause
or permission failure. SafeEvidence, Pipe cancellation code/tests, approval
admission, GET endpoints/headers/timeouts and business rules remain unchanged.

## Implementation Plan recorded before product changes

1. Run current untouched113-case Collector pure suite; retain baseline JSON locally.
2. Expand only Test-Collect-CimEvidenceOnce with field-level, fallback and missing
   contract tests plus robust requested synthetic HTTP coverage. Run against
   unchanged current main Collector: retain exact RED results and source hashes.
3. If RED demonstrates the gaps above, minimally change only Collector diagnostic
   normalization/extraction and its core result attachment. Permit the two unknown
   sentinels for every scalar; mark the affected unreadable fields without
   synthesizing a readable exception. Propagate the constant fallback only while
   failing Approval/Revalidate. Keep primary exception, failure stage and all
   admission/resource/write gates. No new API, command switch, schema or writer.
4. Run the identical expanded suite GREEN. Retain original113 regressions and
   memory-only SafeEvidence regression. Parser/UTF8/diff/docs/privacy checks and
   source-byte hashes. No broad product build/test because its sidecar/SQLite/
   Pipe executions are outside this session. Use [skip ci] on this Draft slice;
   leave workflow and required checks unchanged, report CI NOT RUN honestly.
5. After code/pure-test review, write the independent unsigned HTTP-only approval
   request with exact product source commit and actual file hashes, environment,
   GET scope/budget/pages, local evidence/privacy, stops and fresh Owner grant.
   Do not invoke it, prepare its real evidence directory or reuse any CIM grant.
6. One Draft PR if a defect is proven, update169 without closing, then stop.

## Preserved gates

`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`.
Descriptor NOT GENERATED; S3-A NOT RUN. No Guard or old approval/evidence edits.
HTTP-only review cannot qualify formal participant exclusion or unblock employee
storage. New independently approved CIM diagnosis and later Construct/S3-A/store/
EmployeeSave qualification remain separate, with preserved Unknown receipts.
