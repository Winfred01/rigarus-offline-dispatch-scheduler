# A-M1-ApprovalHTTP-Only - precise unsigned execution request

**REQUEST ONLY / NOT APPROVED / NOT EXECUTED AS AN AUTHORIZED DIAGNOSTIC.**
Original PR225 readiness was **INCOMPLETE**, including two unintended Web Cmdlet
attempts. The new [incident review](../acceptance/2026-12-11-issue-169-http-only-incident-review.md)
is **PASS — Review Qualified** for the reviewed procedure and isolated tests only.
This does not authorize execution or erase the two historical incidents.
This request neither supplies a real Owner comment ID nor a valid UTC window.

## Fixed candidate identity

Code source: `87455eaf02abb6609bcfffb112f44ac37abaf474`, based on freshly
fetched main `92b9593b38a7744b7f897e2d3500fd4d6f1ea52c` (225 merged).
`checkout_commit` must be the exact clean final handoff HEAD named in169's
readiness receipt. It is separately pinned because documentation may follow the
code commit; no merge/main SHA can silently replace either value. All four
participating script bytes must equal the named code source's Git blobs.

| Participating file / dependency | Actual SHA256 |
| --- | --- |
| scripts/Collect-CimEvidenceOnce.ps1, unchanged | 45ef6969c9a181b1c2077a584396c96e222447700d9002577eb6f5bce619747a |
| scripts/SafeEvidence.ps1, unchanged; hash only, not invoked | 057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb |
| scripts/ApprovalHttpOnlyProcedure.ps1 | f70f750c831b095820ee97e0821990a475a400466d50f8590dc472e61a5faa2a |
| scripts/ApprovalHttpOnlyEvidence.ps1 | 485873d82ba4ef0d32f50e64a573ac277bc5483f4a3843e4eb306214f8778a66 |
| Existing PowerShell Utility web-cmdlet assembly | 6cfb73421e9760d77068dc7fd462fcd4cdf75a54adebe87191792c52c0822127 |

Proposed new source-root digest:
`9f8fcbcbe57702dd186bc3deef66ab59c7010eaaf5f949f25c7adcd1b33d9479`.
Its actual private path is retained locally. Digest calculation is SHA256 of
strict UTF8 canonical absolute directory, invariant uppercase, no trailing slash.
The old224 root067c731f... and225 rootbe9caafc... remain historical identities;
this review did not edit them or their evidence. The revised operator is in the
new incident-review root and cannot silently inherit either old authorization. This request explicitly asks
the Owner to choose this new reviewed root, not to reuse the old root/authority.
If the Owner requires the exact old failing root/context instead, STOP and review
that separate preparation/identity without editing frozen source or old evidence.

Exact environment: Windows11 x64/build26200; PowerShell7.6.9/Core/FullLanguage;
.NET10.0.14; non-admin; original `:workspace` tool context. No elevation, different
tool permission profile, network/security/TLS/proxy/certificate/policy change or
identity substitution. Same labels alone do not prove identical historical
network policy; any context difference must be disclosed before approval.

## Review-only artifacts and assembly identity

These test files participate in this review, not the future HTTP execution. Their
final bytes are pinned to the complete review checkout named in the Issue receipt;
the executable source commit above pins the four runtime scripts separately.

| Review artifact | Actual SHA256 |
| --- | --- |
| scripts/Test-ApprovalHttpOnlyReadiness.ps1 | 219b784ca63c2dc0da50510c4bcab57fbbb924fc9cc0a35b7674a374d471568f |
| scripts/HttpOnlyPureTestHarness.ps1 | df9da5caccade071fec16642e8e185b0ba290979d0d2e105868f686f2e77c0fc |
| scripts/Test-HttpOnlyPureIsolation.ps1 | ba6d7b29680439b15fd0ccbca756f039df5d99afe3a3260c1ab7f73407a614f8 |

Observed System.Management.Automation assembly SHA256:
`e767f5c26347b254dd06fa0b65e18424cc4eb93fc3102c5a8fdd9dd88355db97`.
The Utility assembly hash is in the runtime table and strict packet. Owner must
also review this engine identity as part of the exact PowerShell context; it is
not an extra JSON field (the strict25-field parser rejects unknown fields).

Current local metadata matches Win11 x64/build26200, PS7.6.9/Core/FullLanguage,
.NET10.0.14, non-admin/:workspace. The diagnostic target does not exist. No real
preflight/reserve/HTTP/CIM was invoked. Recheck source cleanliness, Git blobs,
all hashes, assembly/context/path/ACL/override/unused-directory conditions in the
future approved run; do not turn this snapshot into an admission result.

## Exact future operator sequence

The two new scripts are definitions-only; direct execution refuses. No new live
entry is run in this readiness session. The Owner must approve this sequence and
the exact pinned files, not merely the prose budget:

1. Independently reread the new genuine Winfred01/OWNER decision on169 and all
   later comments. Verify it is latest, unedited, unconsumed, in its <=24h UTC
   window and approves precisely this source/checkout/root/runtime/procedure/
   evidence scope. No old CIM/Construct/Build or ended7576457508 decision.
2. In the reviewed fresh PowerShell7.6.9 `-NoProfile` workspace context, set
   ErrorActionPreference=Stop and StrictMode3. Supply an in-memory Expected map
   of the eight approved source/checkout/file/root/utility values below; do not
   generate it from unapproved current files or write a local authorization file.
   Verify actual Git objects, clean checkout and file hashes independently before
   importing. Hold read-only file pins excluding write/delete while dot-sourcing
   the three named definition files (Collector, Evidence, Procedure); no switches
   passed to Collector, no SafeEvidence invocation, no real adapters from CIM.
3. Only after that external review, invoke `Invoke-ApprovalHttpOnly` with Admit,
   ExternalOwnerReview, the **new** ApprovalId and approved Expected values.
   These switches are not authority themselves: the live returned owner comment
   is independently authenticated and its distinct25-field HTTP-only body must
   match those approved bindings, budgets and dates before list reads proceed.
   A successful Connector read never substitutes for these live reads.
4. Its local preflight verifies runtime/non-admin/profile, absent unapproved proxy/
   TLS/startup/default-parameter overrides, normal non-reparse source/ancestor/
   scripts/.local paths, source/.local/scripts/four-file ownership and untrusted-
   write ACL checks, unused output, exact clean checkout and all four Git blobs/
   real hashes. Source streams remain pinned until cleanup. Failure consumes no
   directory and makes no HTTP call. Recheck actual conditions at run time;
   this round's metadata snapshot is not an execution-time ACL/eligibility PASS,
   future reservation or formal quiescence.
5. Exclusively reserve only `.local/approval-http-only-v1` under the approved
   root, using native CreateDirectoryW. Existing/partial root refuses, no retry,
   repair, overwrite, deletion or alternate root. Successful creation consumes
   this attempt immediately, even if subsequent setup/save/GET never succeeds.
   Persist eligibility.json and context.json before the first diagnostic GET.
6. Run the fixed phases/transport below; each completed/failed GET is independently
   saved before another can start. Stop at first HTTP/JSON/owner/latest/body/
   source/context/budget/evidence error; never switch endpoint/client/credentials.
7. Close owned streams/pins, retain the first failure and bounded secondary types,
   write the immutable terminal checkpoint, then a readback/hash manifest. Return
   Completed only for both validated phases plus proven cleanup and complete
   persistence. A blocked HTTP outcome is still Blocked even if its evidence is
   fully saved. Never translate Unknown/Unreadable into a positive result.
8. Preserve all partial files and a sanitized169 receipt, then stop. No second
   attempt under the same ID/root. No progress comment after the new grant and
   before the attempt, because any later comment conservatively refuses admission.

Import-time pinning is independent of the operator's execution-time pins; release
both sets on all paths. No raw error/verbose/transcript output is saved or posted.
Do not change the approved operator arguments to make a precondition pass.

## HTTP scope and actual configuration

GET only:

- `https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/comments/<NEW_HTTP_ONLY_OWNER_ID>`.
- `https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169/comments?per_page=100&page=<1..5>`.

Each Initial/Revalidate phase: one owner GET plus up to five pages; <=6 admissions
per phase and <=12 total. A short page stops; a full page5 blocks without a second
phase. No `/contents` or other API; source proof uses fetched local Git objects.

The real operator explicitly selects Invoke-HttpOnlyLiveTransport, which is
excluded from the pure runspace. Invoke-HttpOnlyTransport has no live default and
requires an explicit Command. Actual live adapter parameters bind module-qualified Invoke-WebRequest,
Method Get, original fixed Accept/User-Agent, MaximumRedirection0,
MaximumRetryCount0, ConnectionTimeoutSeconds5, OperationTimeoutSeconds5 and
ErrorAction Stop. No reused WebSession, token, credential, proxy, TLS/certificate
override or application retry loop. Pure tests execute this parameter-binding
path only with an explicit fake command, in the reviewed empty-state runspace.
They never load the live adapter.11 adversarial source injections are rejected
before execution; a breakpoint callback is not the test boundary. Real wire/default transport after
containment remains NOT RUN; cmdlet settings are not a physical packet capture.

The12 bound is on operator/cmdlet GET admissions. Pure tests do not certify lower
level runtime connection recovery, DNS/TCP attempts or physical wire counts.
If the Owner requires a separately proven absolute physical HTTP transmission
bound, that item remains unqualified; do not relabel counters as such proof.
Connection/operation5s limits and90s soft checks are not a universal hard kill
deadline. Budget is checked before/after each helper read, including JSON/cleanup;
an overrun stays Incomplete and admits no next GET. A stalled native request/IO
cannot be forcibly killed by this procedure; preserve uncertainty and stop.

## Bounded evidence contract

UTF8 without BOM, strict encoding, compressed JSON. No Token, headers, URL,
private path, response body, process metadata, original exception Message or raw
ErrorRecord in these files. EvidenceStatus/unknown fields use the existing
bounded11-scalar diagnostic; each diagnostic <=2048 UTF8 bytes. Each filename is
fixed, and unknown/extra schema fields refuse rather than truncate.

| File | Fields | Maximum bytes |
| --- | --- | ---: |
| eligibility.json | format, code/checkout/root/four-file/utility hashes, approved comment ID, local qualification | 8192 |
| context.json | exact runtime label, overrides-absent/path-check booleans | 4096 |
| get-01.json..get-12.json | actual admission sequence/stage/phase/page, Parsed/Failed/OverBudget, available status, bounded diagnostic, measured helper milliseconds | 4096 each |
| result.json | terminal status/stage/type/diagnostic/counts/consumption/cleanup/secondary types and false global gates | 16384 |
| hashes.json | immutable preceding filename -> SHA256 map, no self-hash | 8192 |

Every write: FileMode.CreateNew, FileShare.None, Flush(true), Dispose, exact byte
readback and SHA256 over the read-back bytes. Duplicate filenames and roots
refuse. Manifest hash is separately computed for the sanitized receipt if needed.
No reserialization to manufacture expected hashes. Maximum16 files; <=86016
bytes by these per-file caps. No log/transcript/response body/ZIP.

result.json is an immutable **pre-manifest checkpoint**, with FinalSaved=false.
It is not a standalone PASS receipt. Complete persistence requires hashes.json
covering all required files plus exact readback, and the final returned receipt
with FinalSaved=true; an absent/failed manifest or terminal save means Incomplete.
This avoids falsely claiming the result file's own future save/flush has already
occurred. Partial outputs are retained; no automatic recovery or repeat write.
Actual native reservation/disk/flush/readback remains NOT RUN in this session.

## Required new Owner fields - template is intentionally invalid

Only a new genuine decision may contain the exact marked object after the Owner
fills the checkout SHA from the final handoff and an actual seconds-Z window.
The parser rejects duplicates, unknown/missing fields, wrong scalar types, edited/
non-latest/expired decisions and any changed binding. It does not accept old CIM
markers. The real new comment ID is supplied separately; none is allocated here.

```json
{
  "format": "rigarus-approval-http-only-owner-v1",
  "decision": "OWNER_MUST_DECIDE_IN_NEW_GENUINE_COMMENT",
  "plan": "AM1-APPROVAL-HTTP-ONLY-v1",
  "source_commit": "87455eaf02abb6609bcfffb112f44ac37abaf474",
  "checkout_commit": "OWNER_MUST_PIN_EXACT_FINAL_CLEAN_HANDOFF_HEAD",
  "collector_sha256": "45ef6969c9a181b1c2077a584396c96e222447700d9002577eb6f5bce619747a",
  "safe_evidence_sha256": "057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb",
  "operator_sha256": "f70f750c831b095820ee97e0821990a475a400466d50f8590dc472e61a5faa2a",
  "evidence_sha256": "485873d82ba4ef0d32f50e64a573ac277bc5483f4a3843e4eb306214f8778a66",
  "source_root_sha256": "9f8fcbcbe57702dd186bc3deef66ab59c7010eaaf5f949f25c7adcd1b33d9479",
  "utility_sha256": "6cfb73421e9760d77068dc7fd462fcd4cdf75a54adebe87191792c52c0822127",
  "environment": "Windows11-x64-build26200-PowerShell7.6.9-Core-FullLanguage-.NET10.0.14-NonAdmin-workspace",
  "not_before": "OWNER_MUST_SET_NEW_UTC_SECONDS_Z",
  "expires_at": "OWNER_MUST_SET_NEW_UTC_SECONDS_Z",
  "output_directory": ".local/approval-http-only-v1",
  "initial_max_gets": 6,
  "revalidate_max_gets": 6,
  "total_max_gets": 12,
  "max_pages": 5,
  "per_page": 100,
  "request_timeout_sec": 5,
  "soft_budget_sec": 90,
  "automatic_redirects": false,
  "automatic_retries": false,
  "result_policy": "BoundedDiagnosticsOnly-NoCIM"
}
```

Markers required by code are RIGARUS-APPROVAL-HTTP-ONLY and
END-RIGARUS-APPROVAL-HTTP-ONLY, enclosed as HTML comments around only that JSON.
This intentionally invalid template is not a signed approval or local grant file.

## Remaining decisions and next safe step

The independent engineering incident review is complete and qualifies an
application for one future attempt. Owner human review must still approve the
incident disposition and the
exact procedure/writer, new source-root/context identity, interpretation and
limitations of transport/time budgets, exclusive evidence creation/storage,
retention/stop/consumption rules, exact code/checkout hashes and a fresh window.
Review Qualified is not execution authority. No execution-readiness PASS is asserted. No default transport,
native disk or approved HTTP-only acceptance has been completed.

Only a separately approved single HTTP-only result can show the failing GET,
available status/HttpRequestError/types/HResult/elapsed/save state. It cannot
retroactively reconstruct old CIM errors or identify DNS/TCP/TLS without evidence.
After reviewing that result, request a new precise CIM-OneQuery grant, never
7576457508 or an old Construct grant. Formal participant exclusion, new Construct
candidate/human freeze, S3-A, store/migration/atomic EmployeeSave/native reopen
qualification remain separate. No migration authority follows from any HTTP PASS.

`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`.
Descriptor NOT GENERATED; S3-A NOT RUN. Employee persistence first; ZIP paused.
