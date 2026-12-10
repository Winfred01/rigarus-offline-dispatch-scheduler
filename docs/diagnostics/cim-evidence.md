# Synthetic CIM error evidence helpers

These reviewed source files are test-only, outside application/sidecar code and
not wired into any real CIM or Construct entry. No query or native observation is
performed when SafeEvidence.ps1 is dot-sourced.

- `SafeEvidence.ps1`: typed bounded serialization and independent save-only APIs.
- `Collect-CimEvidenceOnce.ps1`: separate default-closed one-query entry, requiring a NEW independently verified owner grant; no run is authorized by its existence.
- `Test-Collect-CimEvidenceOnce.ps1`: pure Mock tests for admission, context/error saves and one-attempt safety; no real CIM/HTTP/Token/disk observation.
- `Test-SafeEvidence.ps1`: the full original 52-case pure Mock suite, unchanged.
- `Test-SafeEvidenceDiskDriver.ps1`: eight pure driver-helper checks, no disk writes.
- `Test-SafeEvidenceDisk.ps1`: explicit opt-in disk qualification, synthetic records
  only, rejecting existing roots/reparse ancestors; retains every case artifact.

Pure checks (no CIM Provider, child or database):

```powershell
./scripts/Test-SafeEvidence.ps1
./scripts/Test-SafeEvidenceDiskDriver.ps1
```

Disk suite example for an explicitly authorized NEW task-owned directory only:

```powershell
./scripts/Test-SafeEvidenceDisk.ps1 `
  -ExecuteDisk -EvidenceRoot <absolute-new-owned-directory>
```

The placeholder is documentation, not an authorization or valid runtime path.
The suite refuses the default invocation and an already existing root. It does
not delete, restore, retry a capture, alter ACLs, enumerate processes, collect real
Token metadata or call CIM. Intentional collisions exist only inside its new root.
Its own exclusive root is filesystem test data, not an S3 Lab/Request/Guard or an
authorization record. Do not reuse any historical experiment directory.

`Save-CimErrorEvidence` accepts an already obtained ErrorRecord and supplied
original context, plus a writer. A future separately approved real capture should
bind the writer to `Write-CimEvidenceNew` and its new owned directory. Never invoke
the historic RunOnce merely to try this helper. The separate new collector remains
closed until its exact source and single root receive a new genuine owner grant.
See [the unsigned one-query application](../design/2026-12-09-issue-169-cim-onequery-owner-request.md).

`SavedWithinPolicy` means the sanitized bounded artifact saves returned success.
Missing/unreadable observations and projection limits remain explicit; this is
not complete ErrorRecord fidelity, participant exclusion or execution authority.
Any serialization/write/status-save failure returns `Incomplete`. The scalar
minimum/context text save attempts precede JSON and the detailed graph.

The disk suite verifies real exclusive create/write/Flush(true)/close/readback
calls and independent exclusive reopen/exact bytes. It does not simulate hardware
power loss, disk-full, broken storage hardware or a real Flush failure. Synthetic
serializer faults use the real disk writer for all surviving artifacts. Expected
failure cases count as passing tests only while capture remains `Incomplete`.

Keep raw diagnostic files local even when synthetically generated. Publish only
the reviewed sources and sanitized acceptance summary. See the design and
acceptance records under docs for measured hashes and preserved first-run failure.

No full CI is triggered by this review commit: it includes [skip ci] because the
existing workflow executes out-of-scope database/Pipe suites. No workflow changes
or green CI claim. Human review and a separate real CIM authorization are pending.

migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.
