# A-M1-CIM-OneQuery — approval REQUEST, NOT AUTHORIZED TO EXECUTE

This is an unsigned engineering application. No future owner comment ID or valid
run-window record has been created. Current chat authorized code/pure tests only.
Do not treat this document, its examples or its eventual PR merge as a run grant.

## Proposed one-shot scope for the owner

Approve only **AM1-CIM-ONEQUERY-v1**, one new diagnostic attempt, in the original
non-admin Windows11 x64 build26200 / PowerShell7.6.9 Core FullLanguage workspace
tool context. The executing agent must independently verify the new actual #169
owner decision, its author, timestamps, exact scope, later comments and absence
of a prior/partial attempt. Do not reuse Construct7533974554 or Build approvals.

| Bound input | Exact identity |
| --- | --- |
| Collector source commit | 14eaf049cb93c6e0c38a82aa8d58141d043d06f3 |
| scripts/Collect-CimEvidenceOnce.ps1 | 25124c7b1fc9a88660378a798c3c7b897bc954756aab9eb02ccefc1fb4626ec9 |
| scripts/SafeEvidence.ps1 | 057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb |
| Original CimCmdlets assembly | 88358dbf6c0dffa1061041f2df43f01b203edf87326d20ee983d73527978bf1c |
| One privately reviewed source-root digest | 65b42a51acb471157060a9cd05a12d6f6ba4d586fa0e4987e2d616f7b83fb87f |
| Fixed new relative output root | .local/cim-onequery-v1 |

The root digest is SHA256(strict UTF-8 canonical absolute source directory,
invariant uppercase, no trailing separator). Its physical location is retained
privately. The collector derives this location from its own path; no output/root
override is accepted. Moving to another clone cannot reuse this grant. Local
participating bytes must equal the approved commit's GitHub blobs; no claim that
unrelated files/Git HEAD were verified by this two-file verifier. The operator must
prepare the exact source snapshot at the privately reviewed root before admission.
Documentation HEAD/merge main cannot silently replace the named source commit.

### Allowed future actions, only after a new independent owner grant

1. Recheck source/root hashes, dependency, original error and historical records,
   latest owner decision, same non-admin context and no existing diagnostic root.
   The approved source directory's .local parent must exist and be owned/normal.
   If it is missing, the proposed grant may explicitly permit preparing that empty
   parent before entry; do not create the diagnostic root manually. No such parent
   or diagnostic preparation is executed by this source-development task.
2. Collector retrieves the owner's actual #169 comment using fixed GitHub GETs,
   pins the two source files (read handles deny write/delete), verifies SHA256/Git
   blobs, and obtains its own same-run Host/Runspace/Token-safe metadata. Unavailable
   fields stay NotObserved. Cannot prove non-admin/fixed environment: stop Blocked.
3. Exclusively create the single fixed diagnostic root and fixed pre-query/error/
   outcome areas. Root creation consumes the attempt even if setup/query later
   fails. Preserve partial files and do not retry with another root/tag/approval.
4. Persist admission plus pre-query context text/JSON BEFORE any CIM attempt.
   Recheck pinned source and live owner grant immediately before query. Any later
   #169 comment conservatively blocks; do not post a progress comment after the
   owner's grant and before execution. Window must be seconds-Z UTC, <=24h, and
   valid at admission/query. Edited, expired, revoked, changed or uncertain grants
   refuse. Fixed GitHub body/page/read limits apply; API failure is not a bypass.
5. At most ONE invocation of:

   ```powershell
   CimCmdlets\Get-CimInstance -ClassName Win32_Process `
     -Filter "Name='Rigarus.Sidecar.exe'" -OperationTimeoutSec 5 -ErrorAction Stop
   ```

   Local default namespace, no ComputerName/CimSession/Namespace override. Keep
   count only (<=1024), not PID/command line/path/full process metadata. Empty
   results do NOT establish no duplicate Worker or formal participant exclusion.
   OperationTimeoutSec is the cmdlet's response-wait setting, not a proof of a
   universal wall-clock kill deadline. No child watchdog or alternate query API.
6. On failure, pass the ORIGINAL ErrorRecord and SAME pre-query snapshot to the
   unchanged Save-CimErrorEvidence. Persist independent minimum/context, actual
   available HRESULT/NativeErrorCode, bounded/redacted JSON/XML and save status.
   Never reconstruct the OLD attempt's missing values from the NEW attempt.
7. Close only owned source handles, preserve primary/secondary failures and save
   independent outcome. Captured/CimFailureCaptured requires the defined fields
   and persistence, while other failures remain Incomplete/Blocked/Unknown. No
   status creates Construct authority. Provider-internal cleanup is not inferred
   from this source-handle cleanup record. Full raw files remain private/local.
8. Report the single attempt's exact result and stop. No retry, reinitialization,
   API substitution, privilege/security/WMI changes, S3 startup, SQLite/DDL,
   Construct, migration, Restore, employee writes, merge or Release.

## Future owner-comment schema template (invalid until the owner fills its window)

The owner must post a NEW genuine decision; this application is not that decision.
For the collector's strict parser, the future comment body consists ONLY of the
two markers and JSON below after the owner reviews the exact source/root and fills
the actual UTC window. Placeholders intentionally fail runtime validation. The
future comment ID is supplied separately to ExecuteOnce; none is allocated here.

```text
<!-- RIGARUS-CIM-ONEQUERY-APPROVAL -->
{
  "format": "rigarus-cim-onequery-owner-v1",
  "decision": "APPROVED",
  "plan": "AM1-CIM-ONEQUERY-v1",
  "source_commit": "14eaf049cb93c6e0c38a82aa8d58141d043d06f3",
  "collector_sha256": "25124c7b1fc9a88660378a798c3c7b897bc954756aab9eb02ccefc1fb4626ec9",
  "safe_evidence_sha256": "057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb",
  "cim_cmdlets_sha256": "88358dbf6c0dffa1061041f2df43f01b203edf87326d20ee983d73527978bf1c",
  "source_root_sha256": "65b42a51acb471157060a9cd05a12d6f6ba4d586fa0e4987e2d616f7b83fb87f",
  "not_before": "<OWNER_NOT_BEFORE_UTC_SECONDS_Z>",
  "expires_at": "<OWNER_EXPIRES_UTC_SECONDS_Z>",
  "environment": "Windows11-x64-build26200-PowerShell7.6.9-Core-FullLanguage-NonAdmin-workspace",
  "query_class": "Win32_Process",
  "query_filter": "Name='Rigarus.Sidecar.exe'",
  "operation_timeout_sec": 5,
  "output_directory": ".local/cim-onequery-v1",
  "result_policy": "CountOnly-NoProcessMetadata-DiagnosticOnly"
}
<!-- END-RIGARUS-CIM-ONEQUERY-APPROVAL -->
```

Even after an owner decision, the agent must independently verify the real GitHub
record and all stop conditions, and preserve the original errors/Guards. No local
JSON or developer test can substitute for that decision. Any changed source/root
requires new review. Existing Construct authorization is not extended/resumed.

migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.
Descriptor NOT GENERATED; S3-A NOT RUN. Separate real CIM approval pending.
