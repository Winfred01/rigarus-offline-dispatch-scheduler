# A-M1-ApprovalHTTP-Only-Readiness - Design-First

## Fresh baseline and scope

Fetched main `d355b625e9fa28192703bd5c26aa7b4b8e3c9c15`;221/222/223/224
are merged. Main [Windows CI374](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/48688872286)
is3/3 PASS. Retrieved68 Issue169 comments, reviewed latest7602266515 and the
prior actual failure7580611797; no same-scope grant/result or open PR found.
The old7576457508 attempt is ended, not reusable. Network cause remains Unknown.

Read current AGENTS/DEV-DESIGN-CHECKLIST, relevant00/09/02/03/05/10 sections,
the merged224 HTTP-only request/checklist/acceptance, actual Collector/SafeEvidence
and their pure tests. New source inventory records full Git revisions, actual
hashes, UTC checkout mtime separately from authority. No UI, database, employee
rule or runtime change; original UI figures N/A. Root AGENTS/README/design edits
and prior qualification source/evidence remain untouched in their worktrees.

Current Collector35979 bytes SHA256
`45ef6969c9a181b1c2077a584396c96e222447700d9002577eb6f5bce619747a` and
SafeEvidence15991 bytes SHA256
`057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb`
were remeasured, not inherited. Fresh159 Collector and52 SafeEvidence pure cases
PASS. No new Collector defect demonstrated; do not modify it or repeat its tests.

## Reuse evaluation before procedure work

Existing helpers already provide bounded JSON reads, exact typed diagnostics,
strict UTC parsing, pagination and resource cleanup. Reuse those unchanged;
SafeEvidence's raw CIM/error graph is unsuitable for the narrower HTTP evidence
allowlist, so reuse its BCL CreateNew/flush/readback pattern, not its Message data.
No external dependency is added and no package is installed or redistributed.

| Candidate | Match/license/maintenance | Security/size/offline/Windows decision |
| --- | --- | --- |
| Existing PowerShell7.6.9 and .NET10 BCL; [PowerShell](https://github.com/PowerShell/PowerShell), observed56.5k stars | Existing maintained MIT runtime, pinned API source inspected | Existing trust surface, no added package bytes; local tests offline; developer-only Windows scripts, not product packaging |
| [Pester](https://github.com/pester/Pester), observed3.4k stars and active releases | Specialized Apache-2.0 testing framework; below10k acceptable in principle | Useful mocks but unnecessary install/version/trust surface for this bounded suite; existing pure harness suffices; not adopted |

Stars are dated discovery metadata, not adoption authority or security clearance.
No third-party code copied; pure integration checks exercise existing helpers and
the exact transport parameter binding through a fake command, without real HTTP.

Reviewed [PowerShell7.6.9 web cmdlet source](https://github.com/PowerShell/PowerShell/blob/v7.6.9/src/Microsoft.PowerShell.Commands.Utility/commands/utility/WebCmdlet/Common/WebRequestPSCmdlet.Common.cs)
and [Invoke-WebRequest7.6 documentation](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/invoke-webrequest?view=powershell-7.6).
The Collector default transport has no explicit redirection switch. This is not
a new defect in its existing admission contract, but that default cannot be
used unmodified for this stricter HTTP-only procedure. The separate operator
must bind MaximumRedirection0/MaximumRetryCount0 and both connection/operation
timeouts5. Do not infer these controls from a request counter. Cmdlet/application
GET counts are observable; TCP retransmissions and runtime-internal connection
recovery are not certified as physical wire counts by pure tests.

## Design Compliance Checklist

| Requirement | Current coverage/gap | Planned case |
| --- | --- | --- |
| Diagnostic scalar fidelity/2048 cap/fallback/default denial |159 current tests PASS, no new defect | Retain exact Collector/SafeEvidence blobs |
| Exact HTTP-only procedure and hashes |224 has prose only, no pinned procedure/evidence code | Add definitions-only operator and evidence helpers, no automatic live entry |
| Redirect/retry and5s request configuration | New independent wrapper required | Mock actual command argument binding plus AST; no request |
| Initial/Revalidate6 each/12 total/pages1..5/100 | Existing pagination, new counters and budget guard needed | Memory full/short pages, page failures, phase change,90s stop |
| Independent Owner decision, no connector bypass | No new HTTP-only grant exists | New distinct strict marked packet; actual returned owner/latest/body revalidated |
| Source/environment/path/ACL/no overrides/unused root | Original proposal root067c731f... verified; new files not in that old root | Read-only qualification; new exact source/root request; execution-time recheck; never silently reuse old root/grant |
| Complete sanitized evidence/partial write/consumption | Narrow writer and immutable event files missing | Fixed schemas, UTF8 caps, CreateNew/flush/readback/hash; fake IO failures and duplicate refusal |

## Session restriction incident - overall readiness INCOMPLETE

During new test development, a test supplied an unsupported optional Command
parameter to a simple function. PowerShell accepted it as an unused argument,
so the default Web cmdlet was attempted instead of the intended fake. A later
throw-only debugger guard did not prove exclusion and a second attempt occurred.
Both test cases returned HttpRequestException; physical request transmission and
response status/body were NOT OBSERVED. No actual Owner grant was used. These
attempts were not authorized HTTP-only qualification and must not be counted as
zero or as real network acceptance. Earlier test JSON's literal RealHTTP=0 is
invalid for those two development runs; retain it with this correction, not edit
or delete the failed evidence. No inference of DNS/TCP/TLS/proxy cause is made.

Containment: stopped default transport testing, added strict CmdletBinding and
an explicit scriptblock fake seam; statically verified these before resuming.
The test process now aborts itself before a real HTTP/provider command instead
of relying on throw-only debugger actions. Final controlled runs use only the
explicit fake seam and memory IO, with49/49 PASS and no abort/real command.
That scoped result does not repair this session's no-real-call violation.
Future execution requires independent human review of this incident and the
exact new operator, writer, source/root identity and live prerequisites.

## Implementation Plan before procedure changes

1. Add only missing operator/writer contract tests against absent definitions to
   establish readiness RED (not a Collector production-defect claim). Reuse all
   already-covered HTTP failure shapes through the existing159 suite.
2. Add `ApprovalHttpOnlyProcedure.ps1` and `ApprovalHttpOnlyEvidence.ps1` as
   definitions-only artifacts. Direct invocation refuses; no ExecuteOnce switch.
   Future manual Owner-approved invocation uses these exact pinned definitions.
   Pure core accepts in-memory adapters; actual operator constructs only fixed
   GET parameters and invokes unchanged Collector JSON/pagination/diagnostic
   helpers. No Collector, SafeEvidence, Pipe, product source or workflow change.
3. Define preflight, new strict HTTP-only approval schema, consumed-at-reservation
   semantics, per-GET evidence and bounded terminal/save/cleanup results. Real
   source/path/ACL/disk/transport branches remain NOT RUN this round; pure tests
   must not pretend those OS behaviors have been qualified.
4. GREEN the same readiness suite; static/parser/UTF8/privacy/docs/scope checks.
   No full CI/build because those invoke prohibited database/sidecar/packaging.
   Any Draft commits use [skip ci]; no check/workflow weakening or old CI reuse.
5. Freeze exact source commit/file hashes and independently reviewed source root,
   publish unsigned precise grant request and execution checklist. Owner alone
   chooses the new UTC window and signs a new real decision. No real evidence
   directory/grant file, live request or real entry invocation in this task.
6. Update169, report remaining real prerequisites distinctly, stop.

No procedure result grants CIM, formal quiescence, Construct/S3-A or employee
storage authority. `migration_allowed=false`; `preparation_allowed=false`;
`Verified Quiescent=false`; Descriptor NOT GENERATED; S3-A NOT RUN. ZIP paused.
