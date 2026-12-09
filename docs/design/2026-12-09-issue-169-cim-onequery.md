# #169 CIM-OneQuery — Design Compliance Checklist and implementation plan

## Current inspection and authority

Main 012fda470f875fd607ab88a44176cb94bed04980 contains human-merged PR214
(cf2651ee8ba36831cec5c35597b3e97392fd0b7d). No open duplicate PR or other visible
active Codex task found. Read #169 latest records including BLOCKED7539319598 and
disk/source delivery7543509366. Current owner chat approves source development,
pure Mock tests and an independent run-approval application only; **no CIM run**.

Read current AGENTS Mandatory Design-First/preservation, DEV-DESIGN-CHECKLIST,
00-PROJECT-PLAN bounded implementation, 09-DELIVERY-PLAYBOOK qualification,
02-ARCHITECTURE/03-DATA-MODEL unchanged persistence, 05-DEMO-ACCEPTANCE evidence
layers and 10-CLIENT-DECISIONS closed gates. Inspect merged SafeEvidence API,
52 pure tests, disk/driver test definitions, usage and acceptance (December9).
These files exist and decode as strict UTF-8. Local copies match the merged tree;
full local metadata remains local. No UI/API/business/schema change, so no UI
figure or product build is applicable. Preserve root user edits and every frozen
7bfed63b source/package. Author in a new ignored source directory and independent
codex/issue-169-cim-onequery branch through GitHub Git objects; candidate-only Git
index privacy checks do not modify the existing worktrees.

## Confirmed requirements and implementation mapping

| Requirement | Planned implementation | Pure acceptance |
| --- | --- | --- |
| Default closed | Explicit ExecuteOnce + new live owner comment; no local approval JSON | Missing/old/expired/revoked/unknown owner blocks before query |
| Bind actual source | Collector + unchanged SafeEvidence hashes; compare local bytes with that exact GitHub commit | Commit/hash/blob drift blocks |
| One query, one output root | Fixed tag AM1-CIM-ONEQUERY-v1, fixed .local/cim-onequery-v1; exclusive create; no arbitrary output switch | Existing/unknown root refuses, no retry |
| Owner identity and revocation | Fixed #169 endpoint, login Winfred01 + OWNER; grant must be latest comment, checked again immediately before query | Later comment/edited grant/identity mismatch refuses |
| Context before query | Same-host observation then independent pre-query TXT/JSON and admission record | Pre-save failure means zero query attempts |
| Original ErrorRecord | Pass original object and original supplied snapshot to merged Save-CimErrorEvidence | Actual synthetic HRESULT/non-string Data preserved; no mutation |
| Strict classification | Captured/CimFailureCaptured/Incomplete/Blocked/Unknown, always diagnostic-only | Empty result never proves participant exclusion or Construct readiness |
| No alternatives | One fixed module-qualified Get-CimInstance invocation site; no process enumerator fallback | Fake query count <=1, alternate APIs forbidden |

## Fixed future runtime contract (not executed by this PR)

New scripts/Collect-CimEvidenceOnce.ps1 and scripts/Test-Collect-CimEvidenceOnce.ps1.
Reuse scripts/SafeEvidence.ps1 without modification. Collector can be dot-sourced
for pure helper tests; that import performs no query, context collection or write.
The real entry accepts only ExecuteOnce and an owner-comment ID, never injected
adapters or caller-selected paths/query parameters. Internal orchestration adapters
exist for tests; they are not an external authorization service or application API.

Only the repository's #169 owner comment may approve the fixed plan. It contains
one strict marked JSON object, no duplicate/unknown fields, no automatic date
conversion. All values are strings except operation_timeout_sec (integer5).
Required fields: format, decision, plan, source_commit, collector_sha256,
safe_evidence_sha256, not_before, expires_at, environment, query_class,
query_filter, operation_timeout_sec, output_directory, result_policy.
Also bind cim_cmdlets_sha256 to the reviewed original cmdlet assembly bytes.
The sixteenth fixed field source_root_sha256 binds the one privately reviewed
source directory (canonical absolute path, invariant uppercase, no trailing
separator, UTF-8 SHA256). No private absolute path goes into the public grant.
This prevents reusing the same relative output name in a second checkout/clone.
The real entry derives its root from its own script path, with no path switch.
Existing or partially created output remains a consumed attempt; no root change
or directory deletion is permitted to defeat this binding. Reparse paths refuse.

Format rigarus-cim-onequery-owner-v1; decision APPROVED; plan AM1-CIM-ONEQUERY-v1.
Exact environment: Windows11-x64-build26200-PowerShell7.6.9-Core-FullLanguage-NonAdmin-workspace.
Local scope only: Get-CimInstance -ClassName Win32_Process
-Filter "Name='Rigarus.Sidecar.exe'" -OperationTimeoutSec 5 -ErrorAction Stop.
Use CimCmdlets' original cmdlet, no supplied ComputerName/Namespace/CimSession or
other API. Default local namespace remains unchanged. Retain result count only,
no PID/CommandLine/ExecutablePath or full process objects. Limit counted results
to1024; excess is incomplete/unknown, never success. No retry loop around CIM.

The documented OperationTimeoutSec bounds response waiting; it is not a claim
that all provider/host failures can be forcibly terminated in5s. No watchdog child
or service is introduced. Reference: Microsoft Learn Get-CimInstance,
https://learn.microsoft.com/en-us/powershell/module/cimcmdlets/get-ciminstance?view=powershell-7.5.
GitHub admission reads have5s request limits, bounded pages/body sizes; API errors
fail closed, no credential installation or alternative CLI/API fallback.

The owner grant must be a separate, unedited latest #169 comment with a seconds-Z
UTC window <=24h. Any later comment conservatively blocks (including unrelated
text); this covers later revocations without guessing prose intent. Re-read grant
before query; reject clock rollback or identity/body drift. This is a timestamped
admission observation, not an everlasting guarantee about future GitHub changes.
Historical Construct/Build approvals cannot authorize this plan. No owner ID is
allocated here. Source review/freeze and the future grant must bind the final
collector bytes; a subsequent merge SHA cannot substitute for the approved commit.

Pin both participating source files using real read handles excluding writes and
delete while admitted, verify SHA256 and Git blob identity against the approved
GitHub commit, and dot-source SafeEvidence only after verification. Close owned
source handles on all paths; cleanup failures cannot replace the primary failure
or be reported as a complete capture. Runtime source pinning remains NOT RUN here.

One fixed new root .local/cim-onequery-v1 under that source checkout. Exclusive
creation consumes this diagnostic attempt even if the query is never reached;
an existing/partial root is never deleted, resumed or replaced by a random label.
Fixed subdirectories: pre-query, error, outcome. Use existing SafeEvidence fixed
filenames in each area, avoiding overwrite between the pre-query and error copies.
Write admission/pre-context before query. Independently save error minimum/context,
bounded graph JSON/XML, then status. Final outcome is independent; any save failure
is Incomplete. Preserve first failure plus secondary failures separately.

Host/Token snapshot uses only own-process/identity metadata, with no enumeration,
new process or extra CIM. Unknown fields stay NotObserved. Non-admin and fixed
host admission must be proven before query. Integrity/elevation details that cannot
be safely obtained remain NotObserved. Do not infer them from an error message.

## Tests, delivery and stop boundary

Run only the new reviewed pure test module: Fake owner/source/clock/context/query,
Fake filesystem/writer/cleanup and synthetic CimException/ErrorRecord. Never call
the real HTTP, context, source-handle, directory or CIM adapters in tests. Cover all
24 requested categories plus strict JSON, identity/revocation race, missing outputs
and cleanup failures. Do not repeat the 52 tests or real disk qualification.
Parser/UTF-8/diff/privacy checks; Ruff not applicable to PowerShell-only changes.
Full CI remains NOT RUN using [skip ci], because it triggers unauthorized database
and Pipe tests. No workflow or required check alteration and no inherited CI PASS.

Publish code + short acceptance and an unsigned owner-run application in one Draft
PR; update #169 explicitly as an approval REQUEST, not an owner signature. Stop.
No real evidence directory/authorization file, S3 Guard/Request/Lab, child/Worker,
SQLite/Backup/DDL/Construct, host policy, package/runtime or release operation.

migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.
Descriptor NOT GENERATED; S3-A NOT RUN; A04 FAIL, B19/B22 BLOCKED unchanged.
Construct7533974554 is neither consumed, renewed nor resumed.
