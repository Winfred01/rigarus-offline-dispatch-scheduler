# #169 CIM-OneQuery source delivery — pure Mock verification only

## Source and evidence identity

Base main012fda470f875fd607ab88a44176cb94bed04980, PR214 human-merged. Independent
codex/issue-169-cim-onequery branch; no duplicate open PR/visible active task found.
Design-first commit0a943234ebea0cdd225005db950f8aa393be6747. Actual participating
source commit **14eaf049cb93c6e0c38a82aa8d58141d043d06f3**; later documentation
HEAD is separate. Files are inspected/tested by exact byte hashes, then remote
Git blobs are compared; no native run is inferred from source or a PR merge.

| File | Bytes | SHA256 |
| --- | ---: | --- |
| Collect-CimEvidenceOnce.ps1 | 24674 | 25124c7b1fc9a88660378a798c3c7b897bc954756aab9eb02ccefc1fb4626ec9 |
| Test-Collect-CimEvidenceOnce.ps1 | 29668 | d3353083aa7492cfd261c889f0979e0288f3063a9245769b092846a1b3c1fc1c |
| SafeEvidence.ps1 (UNCHANGED) | 15991 | 057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb |

## Implemented behavior

Default invocation and missing/old approval refuse before any observation, HTTP,
directory reservation or query. Real entry accepts only ExecuteOnce and a new
owner-comment ID. The fixed live #169 grant must have Winfred01/OWNER identity,
exact marked 16-field JSON, no duplicate/unknown keys, genuine unedited timestamps,
valid <=24h window and no later comment. Check again immediately before query.
The strict source-root digest prevents reusing a relative output in another clone.
Participating source bytes are pinned and compared with the named GitHub commit;
the unchanged helper is loaded from those verified bytes in each callback scope.

The core has one query-call site, and the real adapter has one module-qualified
Get-CimInstance invocation with exact Class/Filter/5s timeout/ErrorAction. No
arbitrary path/query/remote session, fallback API, child, Worker or database entry.
Count-only results are diagnostic; FormalDedupPassed/ConstructAllowed stay false,
including when count=0. Own context uses no process enumeration or extra CIM.

Fixed output root is exclusive and never resumed/overwritten. Root creation is
recorded even when later setup throws; partial creation still consumes the
diagnostic attempt. Pre-query metadata/context are independently saved first.
The original ErrorRecord and original snapshot go to Save-CimErrorEvidence, not
converted/fabricated substitutes. Missing optional NativeErrorCode stays
NotObserved; unreadable critical codes/Host/Session or failed serialization/write
cannot become a complete capture. Source cleanup and outcome failure do not
overwrite the first query failure. No S3 authority is issued.

## Actual new tests

**83 PASS / 0 FAIL**, only Test-Collect-CimEvidenceOnce.ps1. Fake owner, clocks,
source handles, context, query and in-memory filesystem, synthetic CimException /
ErrorRecord, and memory-only HTTP response doubles. Tests install fail-before-call
breakpoints for real CIM/HTTP/alternate enumeration/child commands and remove
their own breakpoints at completion. No real adapter was reached.

Coverage includes all24 requested categories plus strict JSON/UTC/type/identity,
later-owner-comment and clock races, root/commit/blob drift, source recheck loss,
partial reservation and retained attempt consumption. The runtime callback bodies
are exercised with memory-only helper doubles: exact original object/snapshot,
scope binding of pinned helper text, and closing every owned fake handle even
if one cleanup fails. Memory HTTP tests preserve date strings, reject invalid
UTF-8/oversize input, and close streams; no actual HTTP request is made by tests.

Development findings retained in the local tool transcript: first70 tests had3
failures from a nested Fake writer binding; extended78 tests found2 runtime
callback helper-scope failures. Both were corrected before the final83/83 run,
without changing SafeEvidence. Its original52 tests and the10-case real disk
qualification were **not rerun or reinterpreted** by this task.

Runtime operator/network/Token/provider/physical source-handle pinning/actual
diagnostic file writes are **NOT RUN**. Unit results do not qualify any of them.
OperationTimeoutSec5 is the response-wait parameter, not a tested universal host
termination deadline. SourceHandlesClosed concerns only owned source handles;
provider-internal session cleanup is not observed or inferred.

Parser, strict UTF-8, whitespace/diff and candidate index privacy checks are
applicable. Ruff is **not applicable** (PowerShell/Markdown only; no Python change).
Full CI **NOT RUN**, using [skip ci] because the existing workflow executes
unapproved Pipe/database suites; no workflow/dependency/required-check alteration
or green CI claim. No real disk tests, native probes or product build here.

## Preserved historical evidence and gates

Old CIM diagnostic directory8/8 files rehashed unchanged, including original text
e3cb3308ef0f4583cec59f96d81a3874c513a2334e69c2a2510d919518070824.
Read-only old record checks also match:

| Historical record | SHA256 unchanged |
| --- | --- |
| Original A attempt | f23138700c6451ece165554d2e43cfd102831019d1a579c4d698fa5077de906b |
| A-P1 attempt | 742d6277dcc5a95591bf9160bcabcca90a2ed8cddadbc6efdf3e12114100c6dd |
| Old freeze | 89013a532c1afdc862588ceee795e90a57bb64b9032393f6c8072b6c969d4fff |
| Old occupied release | 26f44b1e7438b5809c98b4476194ac328b71ee1b0edf56ac08fbd31793f58f70 |

7bfed63b frozen execution worktree is still clean; its package/manifest/stamp was
not edited or rebuilt. Its S3 evidence root remains absent. No full221-file catalog
requalification claim. User worktree edits remain unchanged; all raw evidence,
traces and physical private paths remain local, not in the PR.

Real CIM calls0; real collector HTTP/context observations0; real diagnostic roots0;
experimental Child/Worker0; S3 Guard/Request/Lab/Profile0; SQLite/Backup/DDL/Construct0.
No valid approval file or owner comment number created. Construct7533974554 not
consumed/renewed/resumed. Descriptor NOT GENERATED; S3-A NOT RUN. migration_allowed
=false, preparation_allowed=false, Verified Quiescent=false; A04 FAIL/B19/B22
BLOCKED unchanged. CIM original cause remains Unknown; lost old HRESULT/context
cannot be reconstructed. A future approved query can only record NEW evidence.

## Next decision

**Ready for CIM-OneQuery owner approval**, subject to human source review and a
new independent genuine #169 run grant. See the separate unsigned owner-request
document. Do not execute CIM, resume Phase0 or launch Construct on this result.
