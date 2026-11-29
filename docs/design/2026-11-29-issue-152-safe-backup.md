# Issue152 — safe consistent backup: pre-code Design Compliance Checklist

## Baseline and authority

Fresh main700b596e203a91737dfa15d64ed21114e5bf316d, public repository;
main CI46302240126 all3 successful. PR151 owner-merged; no open PR or existing152
branch at inspection. Independent codex/issue-152-safe-backup worktree preserves
root README/untracked local documents. Issues10/34/152/153/143 read live, all Open.
User explicitly authorizes this synthetic backup vertical slice, not recovery,
source replacement, new migrations, production dispatch gates or distribution.
86/154 native FAIL and130 refused D10 remain independent and untouched.

## Fresh document and original-image map

| Source actually re-read | Last-changing Git revision | Checkout modified UTC (not business authority) |
| --- | --- | --- |
| `AGENTS.md` | `880c79b` | 2026-11-29T21:47:54.735278+00:00 |
| `docs/DEV-DESIGN-CHECKLIST.md` | `d3b9bea` | 2026-11-29T21:47:54.742799+00:00 |
| `docs/00-PROJECT-PLAN.md` | `a34e315` | 2026-11-29T21:47:54.736782+00:00 |
| `docs/09-DELIVERY-PLAYBOOK.md` | `5fc4122` | 2026-11-29T21:47:54.741295+00:00 |
| `docs/02-ARCHITECTURE.md` | `35623b4` | 2026-11-29T21:47:54.738290+00:00 |
| `docs/03-DATA-MODEL.md` | `b20bd30` | 2026-11-29T21:47:54.739295+00:00 |
| `docs/05-DEMO-ACCEPTANCE.md` | `bcb4f85` | 2026-11-29T21:47:54.740294+00:00 |
| `docs/07-SECURITY-BACKUP.md` | `b4c33a1` | 2026-11-29T21:47:54.740294+00:00 |
| `docs/10-CLIENT-DECISIONS.md` | `e2ce6c5` | 2026-11-29T21:47:54.742295+00:00 |
| `docs/adr/ADR-002-sqlite-backup-restore.md` | `b4c33a1` | 2026-11-29T21:47:54.779621+00:00 |

Relevant sections: plan00 Scope/Milestones/current pre-export priority; playbook09
pilot/engineering-Demo-production/RC gates; architecture02 Tauri/sidecar,
read-only schema21/source/version/recovery; data-model03 schema21/history/typed
IDs;05 current tour/native/offline and backup acceptance;07 Local data and backup;
ADR002 Backup/paths/compatibility/test matrix; decisions10 confirmed pilot scope,
A/B/C and Open encryption/retention. Some older sections describe historical M0.
The code/schema inventory below supersedes no business policy.

Original local Rigarus_UI_Design_Updated_2026-11-24.docx freshly extracted and
**image77 actually viewed**, L25/XML129–133: Data / Backup & Restore, compact
panel/buttons/list style. SHA256 d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c;
local file mtime2026-11-24T23:15:38Z. This is an HTML concept, not installed feature
or proof. It shows Download JSON/Reset; the owner's current request instead
requires SQLite ZIP snapshots/Inspect/Verify and forbids Reset/Restore. Retain
Data navigation and compact style, deliberately omit destructive controls. Raw
DOCX/images/source inventory remain local; no original figure uploaded.

| Requirement | Existing source / delta | Acceptance |
| --- | --- | --- |
| WAL-safe snapshot | day_backup.py verified_upgrade_backup; extract a common verified snapshot primitive without changing migration semantics | B01–B04 |
| All source records/schema/IDs/history | current schema21 and logical_digest, exact43-table synthetic inventory incl sqlite_sequence | B01/B03/B16 |
| Strict format/provenance | new safe_backup.py/backup_format.py, immutable content and bounded manifest, packaged build stamp | B05/B08–B12 |
| Paths/files/no overwrite | new backup_paths.py; fixed managed backups root, pinned/no-reparse Windows handles and unique partial/final IDs | B06/B07/B13 |
| Desktop operator workflow | Data → Backups; new safe-backup.tsx/state + fixed Tauri→authenticated FastAPI actions, no arbitrary paths/SQL | B17–B20 |
| Pending/recovery/attachments | explicit unsupported/excluded coverage, no130D10 access, no DR-complete claim | B14–B16 |
| Open encryption/retention | creation only in explicitly opted-in exact new synthetic root; plaintext test archive declared, no deletion/production policy | B15/B21 |

## Source and Attachment Coverage Inventory

Fresh source inspection + an independently initialized synthetic schema21 show
21 ordered migrations and43 tables incl sqlite_sequence. CURRENT_TABLES/HISTORY
in recommendation_adapter are the existing supported-schema authority; no formal
attachment table or path/reference model exists. Rigs/employees/Full Day/legacy,
all indexes/triggers/constraints/sequences, histories and DB receipts are copied
by SQLite, not selectively reconstructed. No DB credentials/auth token table;
sidecar token is process-only. Faithful local DB snapshots remain sensitive.

| Source | v1 treatment |
| --- | --- |
| controlled data/rigarus.db committed snapshot | Included, fixed member data/rigarus.db |
| live -wal/-shm | Never copied; SQLite API reads committed WAL |
| attachments directory | No implemented reference model; absent/empty only. Reject nonempty/reparse/unrecognized references or schema; do not invent data or scan user folders |
| data/draft-recovery/<profile>/guard.lock, pending.json, restore-pending.json | ExcludedUnapproved, no read/copy/cleanup. Source code locators only; no existing scene inspected |
| receipt-*.json / restore-receipt-*.json filesystem archives | ExcludedUnapproved, no inspection; DB receipt tables remain included |
| pre-upgrade .bak, logs, imported originals, exports, other preferences | Not members, never recursively packaged or deleted |

Always coverage.database=Included, attachments=NotImplemented,
recovery_files=ExcludedUnapproved, disaster_recovery_complete=false.
Attachment/pending/export/encryption policy is not inferred from zero test files.
No source path or business names appear in manifest/UI error metadata.

## Backup Format / Manifest Contract v1

Unencrypted **synthetic engineering** ZIP, ZIP_STORED only, no ZIP64/comments,
exactly manifest.json + data/rigarus.db. No extraction to supplied names. The
manifest does not self-hash; full archive SHA256 is independently returned by
Verify and is not an authentication/signature claim.

Required exact keys: backup_format=rigarus-sqlite-backup-v1; backup_id canonical
UUID; created_utc YYYY-MM-DDTHH:MM:SSZ; application_version=0.1.0; build_commit40
lowercase hex stamped at build; database={schema_version21,migration_ids ordered
exact supported sequence,profile_id UUID,schema_sha256,logical_sha256};
coverage as above; encryption=NoneSyntheticOnly; members=[{path:data/rigarus.db,
size positive integer,sha25664hex}]; restore_compatibility fixed verification-only
warning. Reject duplicate JSON keys, wrong types/flags/identity, extra or missing
fields, noncanonical UUID/time/hashes and mismatched physical/schema/logical proof.

Budgets: one active job/profile; bounded retained job history64; catalogue200
entries (overage explicit error); body2KiB, response256KiB; manifest64KiB;
DB256MiB, archive256MiB+128KiB,2 exact members, central directory<=4KiB. Existing
logical verification keeps1M rows/128MiB encoded cap. Total job60s, lock wait<=5s,
progress<=256 pages, file chunks64KiB. Every phase checks deadline/cancel; no
unbounded retries. Reject unknown schema rather than migrate or repair it.

## Maintenance / consistency proof

Native service Mutex serializes individual authenticated requests. One backend
job reservation rejects a second backup job; middleware rejects new business
write HTTP requests while capturing. BEGIN IMMEDIATE on a separate existing
rw connection drains/reserves **all supported SQLite writers**, including legacy
connections; set query_only after acquiring, issue no DML/DDL. Required Python
NO_CKPT_ON_CLOSE disables a close-time source checkpoint. Another read-only
connection pins its view before schema/profile/full logical digest and Online
Backup API. Hold the reservation through source snapshot capture, release using
ROLLBACK of the empty transaction. No data rollback/restore occurs. Existing
writers unable to drain within the bound cause Source Busy, no published package.
The prototype proved readonly BEGIN alone does not exclude a writer and
query_only BEGIN IMMEDIATE is refused; do not mistake either for coordination.
The rw no-DML/no-close-checkpoint prototype blocked a second writer and retained
the physical DB hash while its committed WAL remained uncheckpointed.

Attachment mutations cannot yet be coordinated because no model exists; reject
unexpected attachment content. External recovery states are excluded, not frozen
or declared consistent. This is a database snapshot, not a disaster-recovery set.

## Implementation Plan

1. Extract shared verified_copy from day_backup while retaining existing upgrade
   signature/exclusive-creation/cleanup behavior and migration regressions.
2. Add safe paths, strict archive format/verification and manager: read source
   without initialization; create exclusive UUID staging files in controlled
   root/backups; validate/flush, publish no-overwrite on same volume; retain old
   files. Verification uses an exclusive owned scratch DB, never a restore target.
3. Stamp backend package/Rust source build SHA. No schema/new business table.
4. Add authenticated fixed /backups routes for context/list, inspect, create/
   verify jobs, original job status and cancel. Bounded daemon worker; idempotent
   same job identity; cancellation before publication cleans only owned partials;
   after publication reports completion and retains it. Shutdown cancels bounded
   work; interrupted partials are ignored, not later auto-deleted. No recovery
   request journal introduced; existing Draft journals unchanged.
5. Creation gate: independent RIGARUS_SAFE_BACKUP_TEST=1 plus exact smoke root and
   fresh synthetic/profile marker. Default customer creation closed pending
   encryption/coverage approval. Read-only inspect/verify of managed files remains
   separate. No production Daily/Apply/Restore/Publish change.
6. Tauri strict action/input/response types, fixed paths, profile/build/request
   binding, byte budgets and no redirects. React receives no DB/file path/SQL.
7. Data → Backups: context loading/error/empty, Create/List/Inspect/Verify, bounded
   polling, current job id retained for Unknown/recheck, Cancel, no duplicate
   clicks. Show UTC/bytes/version/proof/coverage; metadata-only inspect is not
   verified. Never automatic new id after timeout. No dangerous buttons. Existing
   Dialog with opt-in focus containment; labels/keyboard/narrow scroll.
8. Test matrix, current guides/07/ADR implementation note and decisions: no claim
   Proposed production policies accepted. Full locked Python/frontend/Rust/.NET,
   packaged sidecar, format/build/NSIS/privacy/docs/Windows CI and owned native UI.

## Failure and Rollback Boundary Matrix (all initially NOT RUN)

| Cases | Failure/action | Boundary / expected outcome |
| --- | --- | --- |
| B01 | committed uncheckpointed WAL | independent copy includes exact committed observation; schema/keys/rows/DDL/sequence logical equality |
| B02 | concurrent/held writer, unsupported maintenance | bounded refusal or excluded writer while pinned; never mixed snapshot |
| B03 | source integrity/FK/schema/profile invalid | reject before final; no migration or source repair |
| B04 | cancellation/deadline/normal exit during verify | owned scratch cleanup, source/old backups intact; no false success |
| B05 | valid archive reopened/inspect/verify | metadata-only distinct; full SHA/integrity/logical proof for Verified |
| B06 | existing final/partial, publication race | exclusive creation/no-overwrite, old recovery points unchanged |
| B07 | synthetic permission/low-space/write/flush fault | fail closed, only this operation's partials removed |
| B08–B12 | malformed manifest/hash/truncation/duplicate or colliding paths/oversize/ZIP metadata | bounded reject, never extract supplied paths or touch active DB |
| B13 | symlink/reparse/UNC/path escape | reject/pin handles; no external file traversal |
| B14 | missing/uncontrolled attachment content/reference | explicit unsupported failure; no Complete claim |
| B15 | default/marker/profile gate mismatch | creation refused; real customer DB never used in tests |
| B16 | existing DB histories/typed equal IDs/receipts and synthetic recovery fixtures | all DB content preserved; outside journals byte-identical and excluded;130D10 untouched |
| B17–B20 | native create/list/inspect/verify/reopen/corrupt-copy/cancel/repeat/keyboard/narrow | actual Tauri Release+matched sidecar evidence, coherent source equality |
| B21 | policy and release gates | open policy/DR incomplete/customer UAT retained; licensed offline install/upgrade/OS reboot BLOCKED |

No original backup cleanup, rollback/activation/replacement API or #153 work.

### Qualification correction before the next product build

The first complete backend run exposed a real source-sidecar provenance lookup
timeout: runtime Git inherited the parent's stdin pipe while the sidecar's
parent-exit monitor owned that stream. A local bounded thread dump located the
blocked subprocess readers. The minimal correction gives Git DEVNULL stdin and
no Windows console; the same authenticated sidecar regression then passed.
Frozen builds still read only the embedded exact build stamp. No test timeout,
backup validation or maintenance assertion was weakened. The initial Rust test
fixture also needed an explicit string-to-JSON conversion; production compilation
had succeeded. Added independent malformed ZIP/manifest size/compression and
duplicate-field budget tests; these do not alter the format contract.

Native visual inspection at054f318 showed the existing global definition-list
grid interleaving backup labels/values. The next minimal UI correction uses an
explicit two-column backup-detail grid, stacking at narrow widths; Help must also
receive the actual Backups panel name instead of Import preview. Re-run the native
lifecycle and keyboard/viewport checks on the corrected product build. No data
contract, write scope, business policy or other UI module changes are required.
Raw synthetic databases, packages, logs, screenshots and original design remain
local. Only code/fixture definitions/sanitized results go to public GitHub. Each
newly found issue updates this plan before an affected product change.
