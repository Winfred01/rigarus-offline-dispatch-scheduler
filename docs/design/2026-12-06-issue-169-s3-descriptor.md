# S3-A descriptor construction — bounded implementation plan

## Design Compliance Checklist

Current owner instruction: **批准 S3-D1–D6，选择“先构造描述符、经人工冻结后再执行完整
S3-A验收”的方案。** This explicitly supersedes the design-only execution hold
for this slice, not the human-freeze gate. PR198 is human-merged; fresh main
`89b96be9c33a56ee7b9f6f3172c676929e584c1b`, December6,2026. Branch
`codex/issue-169-s3-descriptor`, isolated worktree; existing root edits preserved.

Reread AGENTS/checklist,00 plan/09 delivery/02 architecture/03 model/05 acceptance/
10 decisions affected sections, merged198's architecture/inventory/approval sheet
and future gate, actual S2 Worker/C0/C1/session/backup/registry and195 Runtime
tools. Last-changing source revisions remain those in198's source checklist;
local full revision/hash/mtime/read-UTC ledger retained. No UI change, original
figures N/A. Old design-only Pending statements describe their original phase;
this current owner instruction authorizes descriptor construction, not full tests.

| Requirement | Approved boundary / planned evidence |
| --- | --- |
| Independent FK policy/session | New S3 connection, FK0 before BEGIN, FULL sync, continuous OS guard/pins, no modification of C0/C1/S2 |
| Fresh-only construction | Exact matched lab image, constructor-owned new container/Profile, retained parent/worker identities; no path/SQL/control supplied by renderer |
| Safety before DDL | New Online Backup and independent frozen21 Verify, full baseline and sequence/typed-row comparisons |
| Three-table candidate | Literal SQL from198, exact known dependencies, composite keys/hidden rowids and sequences, candidate M_N only |
| Freeze gate | Candidate records are **UNFROZEN**. Observe resulting schema inside transaction, then deliberately ROLLBACK; no committed N, normal admission or full S3-A qualification |
| Unknown/failure | Keep all original evidence and request; unexpected SQL/result stops construction, no automatic second rehearsal |

## Implementation Plan — before product code

1. Add only `offline_lab_migration.py`, one early fixed sidecar dispatch,
   dedicated migration tests/launcher and this design/acceptance Markdown.
   No storage/registry/backup/C0/C1/production bootstrap/dependency/workflow change.
2. Implement fixed **ConstructDescriptor** operation only. An exclusive constructor
   initializes a new21 DB using unchanged initializer, then reuses fixed synthetic
   seed before baseline. No normal HTTP/WebView or prior Profile adoption.
3. New owner-thread session retains actual OS Lease, real-read/no-delete identity
   pins and one FK0-before-BEGIN reservation; captures and independently verifies
   new21 safety. Source keeper/readers are counted and closed. Use exact approved
   separate3.54.1 DLL/PYD/module/source identity; default remains unchanged.
4. Execute reviewed literal three-table plan in the transaction, explicit copy
   and comparison, restore dependencies/sequence, append candidate migration row.
   Candidate label `N-unfrozen`, migration proposal
   `20261206020000_LabNullableHomeCrew`, ProductVersion `Rigarus 0.1.0`, reader
   capability `s3-lab-null-homecrew-v1`; these are **not production registrations**.
5. Persist complete candidate object/PRAGMA/hash/history/plan descriptor under
   exclusive sync/readback. It is an observation, not approval or a live permit.
   **ROLLBACK** deliberately, restore FK1/read back, independently prove original
   complete digest/integrity/FK/sequence/rowid state. Retain all files/source.
6. Unit tests before rehearsal cover static plan/shape/default-closed behavior
   without any rebuild DDL. Build a matching default package with existing locked
   tools, derive the separate lab image using unchanged195 tool/verified archive.
   Execute exactly one descriptor-construction rehearsal; no fault injection,
   commit/Unknown or full S3 matrix runs before owner freeze. Unexpected result
   stops that rehearsal and is retained; ordinary source/test errors may be fixed.
7. Record actual candidate digests/SQL/Runtime/build and outcome, sanitized freeze
   packet, applicable source/default/packaged regression versus rehearsal layers,
   CI and document/privacy checks. Draft PR/update169, wait for human descriptor
   freeze. A new source hash/plan/schema/Runtime after observation invalidates the
   proposed freeze identity and requires review, not silent regeneration.

Guarded output uses existing bounded own-thread LabOutput; raw input uses existing
bounded LabPipe. No caller-selected root beyond the fixed owned launcher/env,
arbitrary SQL/URL/file/DDL callback/Restore/delete/process command, production
Runtime or host settings. New fixed operation default-disabled; no HTTP fallback.
All three global flags remain false. A04 FAIL, B19/B22 blocked, S3-B/PR A/175/ZIP
unapproved. Full S3-01–42 remains NOT RUN; rehearsal observations are separate.
