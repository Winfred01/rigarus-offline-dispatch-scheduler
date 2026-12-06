# S3-A implementation decision sheet — not signed, not approved

**Ready with conditions for a separate owner decision.** Current authority
[7462328351](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7462328351)
permits only this documentation/source review. No DDL, including memory/synthetic
experiments, has been run. Existing168/D1–D5/S1/S2 approvals remain accepted at
their original limits; they are not questions to approve again.

Review the [architecture](2026-12-06-issue-169-s3-migration.md),
[exact object/SQL proposal](2026-12-06-issue-169-s3-schema-inventory.md) and
[future42-case catalogue](../acceptance/2026-12-06-issue-169-s3-migration-gate.md).
This sheet contains a concrete proposed grant, not an implementation commit.

## A. Proposed S3-A — fresh synthetic experiment only

One absent constructor-owned lab, new schema21 fixture initialized and seeded
before baseline, no copying/adoption, never normal HTTP/WebView/API. One fixed
worker, one launcher and named owned negative controls only. Original Profile,
file, request and plan identity are immutable. No ordinary app startup on N.

| Decision needing owner approval | Recommended exact choice / conditions |
| --- | --- |
| S3-D1 independent session and FK policy | Authorize a new private S3 connection factory/session; FK OFF verified before its first BEGIN IMMEDIATE, continuous original OS guard/pins/actor freeze; no S2 Session conversion, public C0/C1 change or general-profile guarantee |
| S3-D2 fixed plan and private descriptor | Authorize only the three reviewed nullability changes and one migration marker. N is symbolic; approve the actual M_N/ProductVersion/capability and private descriptor. Either supply approved exact constants, or authorize a descriptor-construction rehearsal whose resulting hash must be reviewed/frozen before qualification. Do not silently choose22 or register production SCHEMAS |
| S3-D3 finite exclusion and postcommit semantics | Accept external barrier plus constructor-owned participant lifecycle as **lab-only** protection before BEGIN/after COMMIT. Every raw control must have exited before COMMIT. If universal old/raw-client exclusion is required, remain Blocked rather than claiming that OS guard/SQL transaction provides it |
| S3-D4 safe point and outcome evidence | New pre-DDL independently verified21 safety, one original request/plan, exclusive synced/read-back started/safety/prepared/observations; retain all files. Commit-effect observation requires actual N+prepared digest+single-attempt identity; no retry/Restore/Unknown cleanup, no new generic receipt framework |
| S3-D5 exact implementation/test boundaries | Approve the source touch list below and only S3-01–34. Unchanged locked dependencies/workflow/production packaging; no Employee/Skill/API/GUI work. Any required extra source/packager change stops that work for separate approval |
| S3-D6 exact lab Runtime policy | Reuse only the approved separate3.54.1 tool/pins on a newly matched S3 image, measured inside worker. Propose connection-local synchronous FULL, FK/OFF-before-BEGIN then ON-after-transaction, existing WAL unchanged. No production Runtime/host update or implicit all-WAL safety grant |

### Minimal future source touch list

Names are explicit proposed boundaries, not existing implemented files:

| Future file | Allowed proposed purpose |
| --- | --- |
| `src/Rigarus.Backend/rigarus_backend/offline_lab_migration.py` (new) | Fixed constructor-only S3 runner, own typed session/connection and plan, private descriptor/outcome audit, fixed literal SQL; reuse unchanged Lease, Image/API, verified_copy/digest/frozen validators. Small local real-read/no-delete handle wrapper based on reviewed S2 pattern if needed; no spoofed S2 Session/flags or new general lock manager |
| `src/Rigarus.Backend/rigarus_backend/sidecar.py` | One explicit early fixed non-HTTP lab dispatch; no args containing arbitrary DB path/SQL, no normal-start fallback |
| `src/Rigarus.Backend/tests/test_offline_lab_migration.py` (new) | Unit/SQLite/fault contracts, strict descriptor/history/request handling; no business initializer migration activation |
| `src/Rigarus.Backend/tests/offline_lab_migration_launcher.py` (new) | Fresh constructor/process registry, matching image/Runtime, finite controls, actual interruption/two audit reopens, local evidence |
| Dedicated test-only fixture/control files and S3 Markdown | Exact bounded fixtures including nonempty valid versions/receipts and original sequence high-water; raw DB/logs remain ignored/local |

No changes proposed to compatibility.py, maintenance_attestation.py, existing
offline_lab.py S2 behavior, production schema_registry/storage/migration modules,
backup-v1, Employee/Project/Skill stores, api.py,153, Tauri/Rust/IPC/bootstrap,
Cargo.lock/Python lock, Runtime tool safety rules, CI or normal packager. Reuse
low-level helpers without weakening their assertions. S3 cannot call the sealed
FK1/query-only S2 adapter; its backup path is separately reviewed/qualified.
If sidecar's current static imports cannot collect the new fixed mode with the
existing packager, stop and request the exact additional build change.

The private descriptor does not become a production format. A final approved
ordered SQL/plan hash, target stored schema hash, FK/index/trigger metadata and
minimum reader capability must be frozen before reporting qualification PASS.
The first rehearsal, if explicitly granted, is only descriptor construction;
unexpected SQL/result is a stop, not automatic approval of whatever is observed.

### Acceptance and release boundaries

Require S3-01–34 at their actual evidence layers: matched source tests, actual
SQLite Integration, packaged3.54.1 Worker/Core, precise faults/phase/exit evidence,
all original typed business rows/history/JSON/IDs/rowids/sequences, integrity=ok,
FK0 and old/new full digests. Retain first failures; no timeout increase.
Old CLI refusal can be BLOCKED if safe explicit profile routing is unavailable.
No source PASS is promoted to native/GUI/installation. A successful lab migration
is a bounded result, not permission to open its N database with business software.

## B. S3-B — real application profiles, separately blocked

S3-B is not an extension that can be selected with a boolean. It needs a new
explicit owner approval and at least all of the following independently tested:

1. Physical WebView Store/Origin/Profile/window lifetime qualification, all
   actual native/renderer pending stores and original request namespaces known.
   A04 remains FAIL; closed windows/empty LocalStorage are insufficient.
2. All real writers, old APIs and old binaries safely refused or coordinated;
   no old process can bypass the aggregate/version barrier before or after
   COMMIT. Already-open noncooperative/raw clients remain Unsupported. If a safe
   pre/postcommit ownership barrier cannot be proved, do not migrate.
3. Exact app/schema/backup/reader capabilities and installer/version compatibility;
   production Runtime adoption separately reviewed; old .NET cannot be assumed
   harmless because current Python rejects an unknown history.
4. Pending/Receipt/Journal/native intents retained with original ID and payload;
   authoritative resolution, Unknown/conflict handling and no automatic replay
   or backup replacement. FullDayCreate coverage does not freeze other writers.
5. Licensed isolated Windows actual installation/upgrade/restart/retention and
   first/second application reopen tests, matching package/Runtime identities.
   Real customer data needs separate explicit consent/backup/recovery authority.
6. Defined independently qualified backup/restore rollback and incomplete-result
   procedure; no153 contract change by inference or operational down-migration.

S3-A does not create any of these S3-B qualifications. Used synthetic GUI profiles
are also ineligible for S3-A; “synthetic” alone is insufficient provenance.

## C. Employee Save and downstream independent decisions

PR A needs an independently approved N-plus-employee descriptor, nullable DTOs/
readers, backup writer/compatibility and Employee-specific durable original
request/Create/Edit/freeze/receipt authority under conditional D6. One transaction
must commit Employee/Profile/Number, explicitly confirmed Tags, memberships,
Revision, Audit and EmployeeSaveReceipts; do not call the old scalar Save.
Presets copy observed tag selection; later edits never rewrite employee history.
Tag/Level/HomeCrew confer no driver/Foreman/certificate safety proof.

Distinct gates remain: S3-A bounded qualification -> reviewed nullable/Employee
authority/version plan -> separately authorized PR A implementation/acceptance
and human merge ->175 ->WorkItem skill counts/scheduling ->167 portable packaging
and installation/UAT/release approval. Existing business directions need not be
re-approved, but these implementations are not already authorized. No unrelated
full disaster-recovery platform or multi-user coordination is required for the
fresh-only lab; no safety check may be removed to avoid that boundary.

## D. Owner decision draft (not signed, not effective)

> I approve S3-D1–D6 as explicitly selected above and authorize an independent
> **S3-A fresh synthetic implementation experiment only**, with the named fixed
> worker/session/test files. I [approve the attached exact private descriptor /
> authorize one descriptor-construction rehearsal followed by review before
> qualification]; the actual M_N/ProductVersion/capability choices are recorded
> explicitly. I accept the finite-actor pre/postcommit boundary only for this
> constructor-owned lab. All original failures/evidence are retained. I do not
> approve S3-B, ordinary application admission, Employee/skills/#175, production
> Runtime, migration of any existing user/customer Profile, automatic PR merge
> or Release. Any required extra source/packaging/permissions change stops for
> a new decision. Global migration/preparation/Verified Quiescent flags stay false.

The bracketed choice and descriptor literals must be resolved explicitly. Do
not treat publication/merge of this design or a general continuation as that
implementation grant. No automatic signing or owner acceptance is recorded here.
