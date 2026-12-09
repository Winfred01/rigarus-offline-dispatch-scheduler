# #169 SafeEvidence — source delivery and synthetic disk results

## Scope and source identity

Base main: 7bfed63b636e6de615f2d1d1177e8bf45432f29f; PR213 merged. Public repository,
no duplicate open PR/visible active task found at start. Owner current chat requests
real disk qualification using synthetic ErrorRecord and independent source review.
This is not a real CIM diagnosis or Construct approval.

The implementation and original pure suite are published verbatim for independent
review, correcting the earlier delivery gap (report alone did not expose source).

| Source | Bytes | SHA256 |
| --- | ---: | --- |
| SafeEvidence.ps1 | 15991 | 057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb |
| Test-SafeEvidence.ps1 | 19883 | 8d551114ca6760583c059582aaba17a6f54f8ed2be089e06a36edd389cf2636d |
| Test-SafeEvidenceDisk.ps1 | 14588 | c1e2d97f6df00cd0a46ca3c1a31eff123b7ae4321cbd7e36857864522c55ef7b |
| Test-SafeEvidenceDiskDriver.ps1 | 2607 | 2edec0d864855892f7b682adc369b8424c2996cc431ce50df2d48a94d8c78106 |

Files live under scripts. No application, frozen source,
runtime, dependency, workflow, schema, safety predicate or old artifact changed.

## Actual tests and conditions

- PowerShell7.6.9, Windows build26200, existing normal tool context without any
  elevation/security/ACL change. Token metadata was not newly collected. All
  ErrorRecord/Host/Token inputs are explicitly synthetic, not current observations.
- Published original pure suite rerun: **52 PASS / 0 FAIL**.
- New pure disk-driver helper suite: **8 PASS / 0 FAIL**, no filesystem writes.
- Real filesystem suite: **10 PASS / 0 FAIL** in the corrected final execution,
  elapsed0.845341s. **43** successfully written case artifacts independently checked
  for exact expected byte length/content/hash and strict UTF-8, with exclusive
  ReadWrite/FileShare.None reopen. No writer sharing handle remained on those files.
- Actual unchanged writer opens CreateNew/FileShare.None, writes, Flush(true),
  disposes and exact-byte rereads before returning. Completion plus independent
  reopen/readback supports this process-level contract, not power-loss durability.

| Case | Observed result | Capture classification |
| --- | --- | --- |
| D01 normal synthetic CimException/ErrorRecord/context | 7/7 artifacts saved/reopened/read back; critical JSON fields independently matched | SavedWithinPolicy |
| D02 preexisting synthetic minimum file | IOException0x80070050; original hash unchanged; other6 saved | Incomplete |
| D03 owned directory occupies details.json filename | UnauthorizedAccessException0x80070005; other6 saved; no ACL change | Incomplete |
| D04 all JSON serializers deliberately throw | minimum/context TXT and CLI XML/status saved;3JSON absent | Incomplete |
| D05 CLI XML serializer deliberately throws | other6 artifacts saved, XML absent | Incomplete |
| D06 destination missing | 7 real DirectoryNotFoundException0x80070003; no directory auto-created | Incomplete |
| D07 status filename occupied by owned directory | real save denied, other6 saved; returned status retains failure | Incomplete |
| D08 exact UTF-8 byte cap | 65536B saved;65537B rejected before file create | LimitRejectionObserved |
| D09 Unicode byte integrity | synthetic Chinese text exact; invalid surrogate rejected without file | UTF8RejectionObserved |
| D10 minimum TXT filename occupied by owned directory | real save denied; independent minimum JSON/context/other evidence saved | Incomplete |

The 0x80070005 above is a synthetic filesystem case's actual error. It MUST NOT be
backfilled as the original CIM HRESULT. Serializer failures are deliberately
injected; the surviving artifacts use actual disk I/O. Disk-full, power loss,
hardware failure and real Flush/Close/readback failure are NOT RUN.

## Preserved first disk-driver failure

Two filesystem-suite invocations occurred, each with a distinct exclusively created
synthetic directory. The first was **FAIL at D01**: the new assertion helper named
its parameter True, a PowerShell read-only constant. The external final assertion
likewise failed. Its root, failed driver and failure receipt are retained unchanged.
No error-evidence artifacts were verified or created there; the failure receipt
is the sole file. It is not silently converted to PASS.

- Failed driver SHA256: 2c3f1a21bc79c10a61d3da5148ce622a8684f56e4e8dcbd5aa3001244c678e08.
- Failed receipt SHA256: 27f3d34436cf8d8191c11cd8c757919e81905862ce4f1c14f245fce7baa3aa67.
- Corrected driver renames the assertion parameter, captures the exact disk-writer
  ScriptBlock instead of depending on closure command-name visibility, initializes
  cleanup variables, and retains writer errors if a case aborts. No SafeEvidence
  behavior changed. Pure helper tests cover the assertion and exact binding.
- Final successful disk receipt SHA256:
  30290a17775d3c1dbbe5aed1fcadfdd5137f2ec8f7cc383bfff4ea42bcc40fdf.

These are ordinary synthetic filesystem test-driver corrections, not a retry of
the one-shot CIM/Construct experiments. Full raw receipts/paths stay local.

## Preservation, limitations and next boundary

Original diagnostic directory **8/8** files rehashed unchanged, including error text
e3cb3308ef0f4583cec59f96d81a3874c513a2334e69c2a2510d919518070824.
Frozen S3 worktree remains clean. The S3 evidence root remains absent. No old
package, Guard, freeze/release, database or original diagnostic was modified.
No claim of requalifying the full historical221-file catalog in this slice.

Original Exception.Type/message/FQID/category/stack remain readable. Original
numeric HRESULT/NativeErrorCode and full Host/Token snapshot were not persisted
and cannot be recovered from these synthetic tests. **CIM cause remains Unknown**.
A separately approved real read-only CIM diagnosis may capture the NEW attempt's
actual error and context; it cannot recreate missing values from the old attempt.
Do not execute it until the owner reviews these sources/results and authorizes it.

Local real CIM queries=0; experimental children=0; S3 Worker=0; Guard/Request/Lab=0;
SQLite/Backup/DDL/Construct=0. Construct grant7533974554 not consumed, renewed or
resumed. Descriptor NOT GENERATED; S3-A NOT RUN. migration_allowed=false,
preparation_allowed=false, Verified Quiescent=false. A04 FAIL and B19/B22 BLOCKED
remain unchanged.

CI is **NOT RUN**: review commits contain [skip ci] to avoid the existing workflow's
unapproved database/Pipe tests. No workflow or required check was relaxed; no CI
success is inferred. Product/Sidecar/GUI/offline/migration qualification NOT RUN.
Human review pending. Stop after source delivery and this disk qualification.
