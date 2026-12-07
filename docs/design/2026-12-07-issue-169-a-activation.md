# Experiment A activation preparation — stage1 only

## Design Compliance Checklist

Owner explicitly approved stage1 of **A-FULLPIPE-ONCE-31e6d76-v1** in this task:
minimal test-only preparation, pure mocks, Draft PR and a freeze candidate.
It does NOT authorize a native run, any new experiment Guard or a release record.
Reviewed [A-P3 approval package](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7472459673),
AGENTS/DEV-DESIGN-CHECKLIST,00/09/02/03/05/10 affected scope and203–205 evidence.
Current fetched main31e6d76cf6137d0d657a84921a6dd221fe53a4bf;205 human-merged,
no Open PR; CI3483/3 SUCCESS. Root user documents remain untouched. UI/DOCX N/A:
no app UI, domain, API, DB, Runtime, business rule or schema change.

| Requirement | Confirmed scope / existing invariant |
| --- | --- |
| Two exact process topologies | Keep pipe_process_identity/P1 Native files byte-identical; only D→C or exact owned D→L→C |
| Original native test | Keep LabOutput/test method/Trace and full Pipe body unchanged;0.15s/<1.5s/0/995/Poisoned/no-retry |
| Source freeze before run | Future owner freeze binds final commit and measured fixed files; no self-referential source hash embedded into code |
| Distinct execution release | Separate later owner run comment required; source freeze/stage1 approval alone never releases native work |
| Default closed | Missing/invalid fixed freeze/release data fails before Guard/native/Popen; no environment/CLI/path override |
| One-shot identity | New numeric owner run-comment ID derives the fixed Guard; reject both consumed approvals, existing Guard and identity drift |
| History | Preserve221linked original files,337 FAIL/unclassified,344 CANCELLED,347 FAIL, A/P1 INCONCLUSIVE;348 success doesn't rewrite them |

## Implementation Plan — commit before code

1. Add one small test-only authorization reader/validator and pure tests. Read
   only fixed-format, bounded regular files from a fixed approval slot beneath
   the common repository root; reject duplicates/unknown keys/reparse paths.
2. Use separate future **freeze.json** and **release.json** in that fixed slot.
   Neither file/directory is created by this stage. Freeze names source/files/
   Python/old-Guard hashes and owner freeze comment. Release names the exact
   freeze bytes hash, a distinct later run-comment ID and finite validity window.
3. The data files are an operator-controlled release mechanism, NOT proof of
   GitHub ownership. The authorized agent/operator must independently verify
   actual owner freeze and later explicit run permission before provisioning
   them; no auto polling/provisioning or approved=true shortcut. Local hostile
   same-user modification is not a new security/attestation claim.
4. Validate exact source, fixed measured source-file set, existing venv/base
   images, normal Windows11 x64/non-admin/assertions-enabled environment and
   both consumed Guard hashes. Preserve the five-key process-proof manifest;
   bind the new authorization helper separately in the freeze file set.
5. Wire native_authorization to the reader only. It cannot create a Guard, load
   backend code, query Native state or dispatch. Existing parent root.mkdir is
   still the exclusive one-use boundary after approval, never executed here.
6. Run named pure mocks only (trap Popen/Pipe/native DLL/backend/DB), plus Ruff,
   diff/UTF8/privacy, exact AST/source invariance and original evidence hashes.
   No discover/build/Runtime/native/SQLite/Guard fixture, no real approval files.
7. Commit/push Draft PR with final source/hash/Python/diff manifest for owner
   freeze. Report native NOT RUN and no execution permission. Skip full CI's
   prohibited Pipe/DB suite explicitly; do not change workflow/required checks.

## Future run gate / stopped work

Proposed approval slot: common-root `.local/a-native-approvals/` followed by the
fixed plan ID, containing freeze.json and release.json. These are NOT created.
Proposed native Guard stays `.local/experiment-a-<new-owner-run-comment-id>`.
No random alternate Guard or failed-request rotation is allowed. Freeze and run
comment IDs must be different and neither may be either old consumed grant.
The operator verifies chronology/owner separately; offline JSON cannot prove it.

All new validation initially NOT RUN until pure tests execute. No new product
P0/P1 conclusion is assumed. Any necessary change to identity/cancel/native test/
product behavior stops this slice. All three global flags remain false. B/S3/
PR A/175/scheduling/ZIP remain independently blocked/not authorized.
