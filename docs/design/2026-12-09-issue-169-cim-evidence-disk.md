# #169 SafeEvidence source review and synthetic disk qualification

## Design Compliance Checklist — before implementation

Owner's current chat requests isolated real filesystem qualification using only
synthetic ErrorRecord, followed by a separately approved real CIM diagnosis. It
also identifies that the earlier report omitted the reviewable implementation.
This slice publishes the implementation/tests and exercises disk persistence only.

Live main is 7bfed63b636e6de615f2d1d1177e8bf45432f29f, public repository, no open PR
at inspection. The only visible active Codex chat is this task. Existing user edits
remain untouched. Use an independent codex/issue-169-cim-evidence-disk-review branch;
author/test files in a separate ignored local directory and publish through the
GitHub Git-object API, preserving all existing Git worktrees and frozen bytes.

Read sources at this baseline: AGENTS.md Mandatory Design-First and preservation;
DEV-DESIGN-CHECKLIST; 00-PROJECT-PLAN bounded C2-B/migration boundaries;
09-DELIVERY-PLAYBOOK; 02-ARCHITECTURE, 03-DATA-MODEL read-only/schema unchanged;
05-DEMO-ACCEPTANCE engineering versus native qualification; 10-CLIENT-DECISIONS
bounded approvals; #169 latest blocked receipt7539319598; current local SafeEvidence,
all 52 test case definitions and their AST, immutable error text/hash and receipts.
Source files exist and decode as strict UTF-8. Source baseline is December8 main;
filesystem checkout times do not establish authority. Exact local source metadata
and raw evidence remain on the authorized machine. UI figures are not applicable:
no UI, domain, API, database, schema, runtime or application change.

| Requirement | Existing behavior / action | Acceptance |
| --- | --- | --- |
| Independently review implementation | Publish original SafeEvidence and 52-test source verbatim | SHA equality before/after and remote blobs |
| Typed non-string keys, bounded graph | Existing local implementation; no semantic edit | Explicit pure tests only |
| Real exclusive create/sync/close/readback | Call existing Write-CimEvidenceNew on owned fresh directories | Exact bytes, successful return, subsequent exclusive open |
| Actual write rejection | Preexisting owned file/directory collision; no ACL change | Incomplete, original artifact unchanged, remaining saves attempted |
| Partial evidence | Inject serializer failure but use actual disk writer for other artifacts | Minimum/context persist; no false complete status |
| Missing/error status | Force owned status target collision | Returned Incomplete even when status cannot be written |
| Preserve original evidence | Rehash old 8-file directory/blocked receipt | No changed bytes or added old-directory files |
| No real diagnosis or Construct | No query/observer/worker entry; inspect AST and counters | All CIM/S3/SQLite/DDL counts zero |

## Implementation Plan

Publish scripts/SafeEvidence.ps1 and Test-SafeEvidence.ps1
with their existing bytes. Add Test-SafeEvidenceDisk.ps1 and a short usage README.
Document measured results in a separate acceptance record. Do not publish raw
diagnostic data, real paths, raw ErrorRecords, historical error text or old evidence.

The disk driver creates one new exclusive task-owned root. Reject existing roots
and reparse ancestors. Use deterministic case subdirectories, synthetic exception
and context only, fixed artifact names, strict UTF-8, bounded inputs, no deletion,
no cleanup retry, no child, no OS Token collection, no WMI/CIM query. Preserve all
files, including deliberate failed or incomplete artifacts, at completion.

Test normal save and independent byte readback; existing file rejection without
overwrite; a directory occupying an expected output filename; detailed JSON/XML
serialization failures; missing output directory/all writes rejected; status-save
failure. An expected rejection is a passing test only if the capture itself stays
Incomplete. The actual exception remains synthetic. No disk-full, physical power
loss, host ACL mutation or forced real Flush failure will be attempted. Flush/Close
completion is supported by the unchanged writer's control flow and successful
return; independent exclusive reopen/readback adds resource/byte evidence, not a
claim of hardware power-loss durability.

Run only the published 52 pure tests, this bounded filesystem suite, PowerShell
parser, UTF-8/whitespace/path privacy checks. Full CI runs database/Pipe tests and
is outside this slice: commit messages use [skip ci], with no workflow modification.
See GitHub's documented push/pull_request skip behavior:
https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs.
CI remains NOT RUN, never green by inference. Human review remains mandatory.

## Stop and preserved states

Identity/hash drift, existing output root, unknown/reparse path, unexpected I/O or
test failure stops qualification; preserve files and report the exact failed case.
No retry of real CIM or Construct. A new real CIM query requires separate owner
approval after review of this evidence/source. Old missing HRESULT/NativeErrorCode
and Host/Token cannot be reconstructed from synthetic results.

migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.
Construct grant is not consumed, renewed or resumed. Descriptor NOT GENERATED;
S3-A NOT RUN; historical A04 FAIL/B19/B22 BLOCKED and all failed evidence retained.

## Plan amendment before correcting disk-driver source

First disk-suite execution stopped at D01 because the new test assertion helper
named its parameter True, a PowerShell constant. The failed driver and receipt
are retained without alteration. No existing SafeEvidence source or real CIM is
changed. Add pure driver-helper tests (including assertion binding and the closure's
exact writer binding) before a separate fresh-root filesystem execution. This is
ordinary correction/verification of the disk-test driver under the current owner's
synthetic-disk request; no one-shot CIM/Construct grant is used. Report both disk
suite executions, never overwrite the failed root or count it as a passing capture.
The first root has only the failure receipt, not verified error-evidence artifacts.
