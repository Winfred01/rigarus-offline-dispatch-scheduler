# S2 FreshOfflineLab — runtime stop and bounded preflight evidence

## Verdict

**Not ready for S2 acceptance.** The authorized Runtime stop condition was met
before held-capture/worker-control implementation. This PR delivers only a tested,
fixed, read-only packaged Runtime preflight and the measured reason for stopping.
It does **not** implement FreshOfflineLab, continuous-held capture, maintenance
commands or migration authority. No exception for the unpatched Runtime is assumed.

Authority: [owner S2 decision](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7449354430).
Design: [pre-code checklist and revised stop plan](../design/2026-12-06-issue-169-s2-offline-lab.md);
S1 authority c1ce610c193eb35f1d6d1018e2195178ac181ebf.
Fetched main d66f82a665bacd9361b4b39c9d4eece706f2112a contains human-merged193.
[Draft PR194](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/194),
branch codex/issue-169-s2-fresh-offline-maintenance.
Design-first0dc2210 / stop-plan4f4c677; product
**365a3a6956153662a7c4815d293b508f207959d5**.
Final documentation/CI identities are tracked explicitly in PR194's current ledger;
a later documentation commit is not the source of the local product binary below.

## What actually changed

| File | Bounded contract |
| --- | --- |
| offline_lab.py | Opt-in RuntimePreflightOnly: memory SQL version/source ID versus actual already-loaded Windows DLL/C API; exact executable/PYD/DLL hashes; recognized patch is only one fact, never Held/admission |
| sidecar.py | Seven-line early fixed --offline-lab-runtime dispatch; no Profile/path/SQL/control action, HTTP, normal initialization or fallback |
| test_offline_lab.py |11 new actual product tests: closed default, version ranges/unknown input, runtime/image binding, read error sanitization, no root creation, strict command rejection and no permit even for simulated patched metadata |
| tests/offline_lab_runtime_probe.py | Owned exact-image hash/build/PID probe, three fixed argument combinations, retained process handles/waits, bounded exit/output checks |
| S2 design/report | Authorization, source/Runtime identity, actual checks, stop condition and unchanged future dependencies |

compatibility.py, maintenance_attestation.py, schema_registry.py, C0 public
capture/verify, C1 negative semantics, schema21, backup-v1, business stores,
Tauri/WebView/bootstrap/IPC, locks, dependencies, workflows and packaging scripts
are **unchanged**. This static module was collected by the existing packager;
no extra hidden-import/build change was needed.

## Measured Runtime and official safety boundary

[SQLite's official WAL-reset section](https://www.sqlite.org/wal.html#walreset)
describes a rare corruption race involving overlapping writes/checkpoints from
multiple connections; fixes are3.51.3+, with3.50.7/3.44.6 backports. Version3.50.4
does not meet that patch condition. No corruption was reproduced or inferred.

A held no-DML interval differs from that specific trigger. Nevertheless the
whole constructor/contention/crash/reopen matrix cannot be declared qualified
by assuming an unapproved Runtime exception. No concurrent-write/checkpoint
stress, Runtime installation/update/download, Journal-mode change, source
migration or weakened safety assertion was performed. Stop the affected work
until the owner approves an exact patched build/source and its compatibility
verification, or separately adjudicates the complete bounded safety argument.

| Measurement | Exact identity / observed result |
| --- | --- |
| Historical baseline artifact, newly inspected | CI312 artifact15963369136,317016720 bytes, archive SHA5407392fb1ad7028811e3dadd903fc3d6d26e4d163ec38bd5b5a4c4ea6bafa12 |
| Baseline embedded build |5ab81c2c947054e49283ba15dcf75fcebf5c60af (PR CI merge tree, **not main**, not this product) |
| Baseline NSIS | SHA c0a961c978e25bc2dd9ce538aadabe2584ffa180d0b4559bf06a17ccb37b3bdf; extracted without installation |
| Baseline DLL | File version3.50.4.0; SHA ef18d4493faf4c0d0674fe472dc8eec246f4dd22043d851997a3e3e5c868e9b5 |
| Current local packaged Sidecar | Product365a3a6956153662a7c4815d293b508f207959d5; Python3.13.7/PyInstaller6.22.3;7644755 bytes |
| Current Sidecar SHA256 |0c2404d8f57711dc18db0f00bb6628603ee520ed01a969fbd0766f232ded978f |
| Actual loaded current SQLite | SQL sqlite_version(), Python binding and DLL C API all **3.50.4** |
| Actual sqlite_source_id() |2025-07-30 19:33:53 4d8adfb30e03f9cf27f800a2c1ba3c48fb4ca1b08b0f5ed59a4d5ecbf45e20a3 |
| Current loaded sqlite3.dll |1584120 bytes; SHA e8f3655d8abce668ff7dc3811167f1a85e08704ba03c51515cacf02d0be21e7b |
| Current loaded _sqlite3.pyd |129880 bytes; SHA1f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2 |
| Native environment | Windows11 10.0.26200 AMD64; normal authorized interactive host, no VM or host/network change; not disconnected/offline-install qualification |
| Runtime outcome | BlockedUnpatched; migration/preparation/Verified Quiescent/LabEvidenceHeld all false |

Different baseline/local DLL hashes are kept separate; matching version/source
does not mean identical binaries. No frozen old EXE was renamed as new.

## Actual native package probe

Executed exact product365a3a6 packaged image above, no installer/Tauri/WebView.
The launcher verifies image SHA/build, output-layer, reported PID and retained
handle exit. No other process is controlled. All three owned handles signalled
exit; owned worker residual count0. No browser, Store or business Profile exists.

| Fixed invocation | Actual worker exit | Expected and actual |
| --- | --- | --- |
| Opt-in enabled, no input path |2 | Exact loaded Runtime measured; BlockedUnpatched, memory DB only |
| Opt-in absent/disabled |2 | Blocked before Runtime/database probe; no ordinary startup |
| Opt-in plus database argument |2 | argparse rejects input; no database/API/control command accepted |

**3/3 preflight assertions PASS**, not three M cases. This is Native Core
Runtime identity/negative-admission evidence only, not GUI, held session, Windows
installation, writer exclusion or full compatibility qualification.

## Regression and checks

| Layer / execution | Actual result / limit |
| --- | --- |
| New preflight source suite |11 PASS,0.206s; one patched-metadata case is explicitly a unit fixture, not a real patched Runtime |
| Existing C0 source |24 PASS,5.887s |
| Existing C1 source |20 PASS,3.512s |
| Local affected unique cases |55 PASS; only11 newly added |
| Current packaged Sidecar repeat suite |32 PASS,77.930s against product365a3a6; repeated existing cases, not32 new S2 cases |
| Locked restore | uv sync --locked --group bundle PASS; no lock/dependency update |
| Ruff | Check/format197 files PASS |
| Unchanged packager | Actual current Sidecar build PASS; no configuration edits |
| Docs/privacy/diff | Exact final checks and CI recorded in PR194; only sanitized source/Markdown staged |

C0/C1 fixture tests independently assert their own integrity=ok/FK0 and complete
logical preservation. They are not FreshOfflineLab M16 evidence. The preflight
itself opens only a temporary **in-memory** SQLite connection for two metadata
SELECTs: no disk DB/Profile/baseline, source DML/DDL, safety backup, receipt,
pending, journal, session registration or constructor write is created. Thus no
new lab logical digest, DB physical identity, sequence/history or safety SHA is
claimed; these remain NOT RUN rather than fabricated invariance.

Initial local build attempt failed before compilation on sandbox uv-cache
access; the same unchanged authorized build then succeeded through reviewed
execution. Its original error log is retained. One test invocation had an output
directory typo before Python started; it counts as0 tests, not a test FAIL.
No product/native failure sample was removed or rewritten.

## M01–M18 — no qualification inherited

Compound cases only pass when all actual subcases satisfy their contract.

| ID | Required scope | Status / reason |
| --- | --- | --- |
| M01 | Fresh constructor and identity chain | NOT RUN — implementation stopped |
| M02 | Existing/copied/GUI-used root refusal | NOT RUN — no new lab constructor |
| M03 | Profile/file/schema/path/reparse identity | NOT RUN — no lab admission |
| M04 | Continuous exact live lease/reservation | NOT RUN — no held adapter |
| M05 | Supported writer refusal while held | NOT RUN — no S2 live session |
| M06 | Fixed noncooperative owned writer | NOT RUN — no S2 contention qualification |
| M07 | Counted WAL reader/write exclusion | NOT RUN — no S2 concurrency experiment |
| M08 | Uncheckpointed WAL Online Backup | NOT RUN — no S2 capture |
| M09 | No release/reacquire/nested capture | NOT RUN — no adapter |
| M10 | Unknown external files/participants retained | NOT RUN — no S2 inventory admission |
| M11 | Capture/sync/readback/cancel failure | NOT RUN — no maintenance commands |
| M12 | Close and first read-only reopen | NOT RUN — preflight exit is not maintenance close |
| M13 | Worker/launcher interruption protection | NOT RUN — no maintenance session |
| M14 | Second reopen/original identity/idempotence | NOT RUN — no lab request |
| M15 | Lost resource/deadline/new write revocation | NOT RUN — no held evidence |
| M16 | Full source/history/sequence invariance | NOT RUN — no S2 disk DB |
| M17 | C0/C1/v1/default regression as S2 whole | NOT RUN — local55/packaged32 subchecks pass but no held path to exercise |
| M18 | Exact packaged Runtime/build plus safety eligibility | BLOCKED — actual3.50.4 unpatched; identity subcheck completed |

Totals: **0 PASS /0 FAIL /17 NOT RUN /1 BLOCKED**. This is not a failing SQLite
corruption experiment; no such experiment ran. Native3 preflight passes and old
C0/C1/Sidecar results cannot fill unexecuted M cases.

## CI and source audit

New product [CI314](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47595441896)
was running at report preparation; final exact-head statuses belong to the
current PR ledger, not an inherited pass. It exercises existing full Python,
frontend/Rust/.NET, locked restore/format, Release/NSIS and tool harness checks.
No manual CI retry, budget/workflow/assertion change or host component install.

Freshly checked main [CI313](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47594226911)
SUCCESS and design [CI312](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47593033719)
SUCCESS are **baseline only**. [CI309](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47590822337)
CANCELLED:955 tests and sidecar build completed, packaged step cancelled; cause
unconfirmed. CI297's Project mock-harness timeout remains separately unconfirmed.
No subsequent green run proves either historical cause fixed.

Nineteen source revision/mtime/hash/read-time entries are retained locally.
Required plan/delivery/architecture/data/demo/decision/checklist sources and
S1/C0/C1 reports were reviewed; current owner grant supersedes historical
Proposed wording. Original UI figures are not applicable to a non-UI preflight.
Raw archive/images/logs/process observations remain ignored locally, not uploaded.

## Next gate, not permission to expand

1. Owner separately approves exact patched SQLite/build provenance and bounded
   packaging/compatibility qualification; no automatic update or Runtime switch.
2. After that gate, resume the already-approved S2 private C0 held-session/C1
   binding and fixed non-HTTP worker/launcher, then execute M01–M18 on matching
   code/package. No present preflight file is a maintenance permit.
3. Only after independent S2 acceptance consider separate S3 connection/FK policy,
   three-table migration/rollback/version qualification and PR A authority.

No new reproduced P0/P1 data failure was found. The **known unpatched Runtime
qualification risk remains unresolved**; this does not certify absence of other
defects. S2, S3 and PR A are not accepted or unlocked by this work.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
A04 FAIL; B19/B22 BLOCKED; full C2-B/used-profile maintenance unqualified.
153 R13/R14/R19 NOT RUN; offline install/upgrade/OS restart BLOCKED.
No customer/130D10/unknown data, cleanup/replay/restore, Employee/skills/175,
schema/migration/FK change, production gate,153 protocol, automation, host/security
change, auto-merge/Issue closure or Release.
