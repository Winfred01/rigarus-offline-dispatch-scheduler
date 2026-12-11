# Approval HTTP-only qualification - unsigned Owner request

**PROPOSED / NOT AUTHORIZED / NOT EXECUTED.** No Owner signature, comment ID,
valid UTC execution window or real diagnostic directory is created here.
This plan is independent of CIM-OneQuery. Never reuse7576457508,7574243635,
the parent-preparation decision or an earlier Construct/Build grant.

## Fixed reviewed source and actual bytes

| Input | Proposed exact binding |
| --- | --- |
| Product source commit | `b5d592509409bd22f35de5e581925b2612d384a8` |
| Collector actual bytes / SHA256 | 35979 / `45ef6969c9a181b1c2077a584396c96e222447700d9002577eb6f5bce619747a` |
| SafeEvidence actual bytes / SHA256, unchanged and not invoked | 15991 / `057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb` |
| Proposed reviewed source-directory digest | `067c731fb50de3c8b29f30fb8859958ced5af8ffc6c133949fc7b96b2f519b98` |
| Proposed new evidence directory | `.local/approval-http-only-v1` under that directory |
| Runtime identity | Windows11 x64/build26200, PowerShell7.6.9/Core/FullLanguage, .NET10.0.14, non-admin, permission profile `:workspace` |

The directory digest is SHA256(strict UTF8 canonical absolute path, invariant
uppercase, no trailing slash). Its absolute path remains private. This is the
new isolated qualification source directory, **not** the old CIM/frozen source.
An Owner must explicitly approve this directory and decide whether the original
failing execution context is sufficiently reproduced. A result from a different
context must be labelled separately; it cannot diagnose the old context by proxy.
No frozen source is overwritten to obtain these bytes. Future changed source,
root, runtime or tool privilege requires new review/grant; no silent clone switch.

The table's OS/runtime/profile/admin values were read in this review without CIM
or process enumeration. They must be measured again at execution. Git HEAD of a
later documentation-only commit does not substitute for the named product source;
verify the two files against that commit's exact Git blobs and real file hashes.

## Allowlisted HTTP scope and budgets

Only a new, genuine, unedited Winfred01/OWNER decision on Issue169 may authorize
**AM1-APPROVAL-HTTP-ONLY-v1**. The execution agent first independently verifies
that decision and all later comments through the approved review channel. The
new decision must remain latest; no progress comment between grant and attempt.

Only the existing `Get-CimOnceLiveApproval` / `Read-CimOnceGitHubJson` chain may
make diagnostic requests. Dot-source definitions only. Do **not** invoke
ExecuteOnce, Invoke-CimOnceCore, New-CimOnceRealAdapters, source-loader adapters,
Get-CimOnceOwnContext, CIM helpers or SafeEvidence saving. No new HTTP switch or
HTTP-only executable driver is delivered by this PR. Before execution, the Owner
must review the exact bounded operator invocation and its exclusive evidence
writer as part of this independent grant; a command outside that reviewed
procedure is not authorized.

The only permitted diagnostic URL forms are:

- GET `https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/comments/<NEW_HTTP_ONLY_OWNER_COMMENT_ID>`.
- GET `https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169/comments?per_page=100&page=<1..5>`.

At most one Initial phase and then, only if Initial completes and remains valid,
one Revalidate phase. Each phase: one owner-comment GET plus at most five list
GETs =6; one attempt total **at most12 diagnostic GETs**. Stop paging when fewer
than100 items arrive; a full fifth page is a pagination failure. No retries,
backoff, cache substitution, token injection, other endpoints, `/contents`, CLI/
alternate HTTP fallback, proxy/TLS/header/security changes or extra probes.
Independent source verification uses the already fetched approved Git objects;
it does not enlarge this diagnostic HTTP allowlist. The transport's existing
Accept/User-Agent remain; neither their contents nor any response headers are
written into evidence. The separately reviewed operator procedure must enforce
zero automatic redirects and zero transport retries (MaximumRedirection0 and
MaximumRetryCount0), so the12-request cap counts physical requests, not only
helper calls. This is a future HTTP-only procedure constraint, not a change to
the Collector's current default transport. Without proof of these bounds, STOP
before the first request. Reject any redirect/endpoint or count uncertainty.

Each existing request retains TimeoutSec5 and the2MiB input/strict UTF8/JSON
limits. Proposed overall soft budget90s, assessed before any next request/phase;
once exceeded, no further GET is allowed. That and TimeoutSec5 are **not** a
universal wall-clock cancellation guarantee for native transport/DNS behavior.
A stalled/overrun request remains Unknown/Incomplete; no watchdog child,
process-kill or alternate API is authorized. An operator must report any inability
to prove termination and stop without retry. Review this limitation before grant.

## Evidence, stop conditions and attempt consumption

Before the first diagnostic GET, verify source hashes, fresh Owner identity/
scope/window, same non-admin execution context, normal owned non-reparse path
components and that the approved evidence directory is absent. Exclusive creation
of that one new directory consumes the attempt, even if no GET completes. Existing
or partial output means STOP; never overwrite/delete/rename, create a second root
or repeat the grant. Do not create or inspect the old CIM diagnostic directory.

The Owner must separately authorize this one evidence-directory creation and
exclusive CreateNew/readback of `context.json`, `result.json` and `hashes.json`.
Context is allowlisted runtime/profile/admin/source hashes only, with unobserved
values marked NotObserved/Unreadable. No Token objects/SIDs/handles, user identity,
private paths or automatic diagnostic graph are recorded. Each failure diagnostic
is exactly the fixed11-scalar projection and <=2048 UTF8 bytes. At most one final
failure; stop on its first occurrence. A bounded result envelope may add actual
request count, completion/cleanup state and fixed phase labels; <=32768 UTF8 bytes.
No transcript, raw PowerShell ErrorRecord, Message/InnerException.Message, URL,
headers, credentials or response body is stored. Store/read/hash only these new
files locally; public169 receipt contains sanitized status and file hashes only.

On successful parsed reads, unavailable diagnostic fields remain NotObserved;
do not invent HTTP200, classify a network cause or label the transport failure
fields Observed just because the helper returned. Separately verify grant author,
association, exact issue, unedited/latest status, approved HTTP-only body and valid
window at both phases. Do not pass this different approval format to the CIM
parser or reinterpret it as CIM authority. A mismatch, malformed/incomplete JSON,
401/403/404/429/5xx, timeout/cancellation, source/context drift, pagination cap,
unreadable evidence, save/readback/hash failure, lost observation or cleanup
uncertainty stops this attempt. Close only owned streams/source pins; preserve
the primary failure and separately record cleanup uncertainty. No body caching
or subsequent request is used to make an earlier failure appear successful.

## What the Owner must decide independently

Approve or reject: named product SHA and real file hashes; exact private source
directory digest and environment/tool context; the two GET forms and both phase/
request/page/timeout budgets; the bounded operator procedure/evidence writer;
the three new local evidence files and retention/privacy; consumption/stop rules;
and a fresh seconds-Z UTC validity window <=24h. The Owner supplies the real
new comment and window; this document supplies neither. Human code review/merge
of this PR and a successful HTTP-only attempt are separate approvals.

No token installation, elevation, permission/network changes, CIM/WMI, collector
ExecuteOnce, Worker/Sidecar, SQLite/DDL/Backup/migration, Construct, Guard/descriptor,
S3-A, employee writes, ZIP, Release or automatic merge follows from this grant.

## Safely returning to CIM later

After the single HTTP-only result is reviewed, retain the original cause as
Unknown unless its new evidence proves a narrower fact. A transport result alone
does not repair the original CIM failure, prove no participants or authorize
Construct. If a demonstrated HTTP/environment defect needs correction, approve
that exact correction separately and reassess identity; do not change TLS/proxy
or privileges speculatively.

Only then request a **new independent CIM-OneQuery grant** for newly reviewed
Collector/SafeEvidence/cmdlet hashes, the chosen private source root, exact
environment, fresh window and the original fixed one-query/count-only contract.
The old16-field document/hashes are historical and cannot authorize changed
Collector bytes. Do not auto-reuse or prepare an old diagnostic root. A future
CIM result still leaves formal participant exclusion/Verified Quiescent, fresh
Construct candidate/human freeze, S3-A, approved store/migration, atomic aggregate
EmployeeSave and native close/reopen acceptance as separate gates.

`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`.
Descriptor NOT GENERATED; S3-A NOT RUN. ZIP paused; employee persistence priority.
