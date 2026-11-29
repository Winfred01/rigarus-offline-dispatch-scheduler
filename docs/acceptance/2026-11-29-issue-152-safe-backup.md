# #152 safe consistent backup qualification

Baseline `700b596e203a91737dfa15d64ed21114e5bf316d`; isolated branch
`codex/issue-152-safe-backup`. Design-first commit `45f89a4`.
Product commits `f57a775`, `054f318`, `05bc3d0`; the last is the actual native
build `05bc3d0a7a6cd8f66722cdfa47d2bd1afc361dd4`. Later test/docs commits do not
change that product code. Fresh remote main remained700b596 at delivery.
Engineering evidence only; no customer UAT, production, release or restore approval.
No #130 D10 files accessed. Existing #86/#154 native failures remain separate.

## Scope and evidence rules

See [fresh sources, original L25 figure review and pre-code contract](../design/2026-11-29-issue-152-safe-backup.md).
Only new synthetic roots, fixed `data/rigarus.db`, schema21. FullDayDraft and
LegacyHalfDay remain typed independent records, even with the same integer ID.
Source logical digest covers sqlite_schema, every typed table row and sequences;
integrity and FK checks are separate. No WAL hash substitutes for logical proof.
Raw archives/databases/logs/screenshots stay local under the task evidence root.

## Current matrix (updated after actual execution)

| Case | Status | Evidence and remaining boundary |
| --- | --- | --- |
| B01 WAL snapshot | PASS | Unit: committed uncheckpointed WAL included; complete logical/schema copy matches; main-file hash unchanged. |
| B02 coordination | PASS | Unit: independent SQLite writer blocked by reservation; preexisting writer causes bounded refusal. |
| B03 integrity/schema/profile | PASS | Unit: corrupt source and unknown migration/table refused; immutable profile enforcement retained; no repair/migration. |
| B04 cancel/deadline/exit | PASS | Unit cancellation/deadline/shutdown; actual native cancellation while source reserved; normal close requested after authoritative Running Verify on a32,831,353-byte synthetic archive. Archive/source retained; owned scratch removed. |
| B05 inspect/reopen/verify | PASS | Unit/API and exact NSIS-payload native reopen/Verify; MetadataOnly vs Verified vs Unverified kept distinct. |
| B06 no overwrite | PASS | Unit: final collision after manager restart and owned partial collision retain existing material. |
| B07 storage faults | PASS | Constructor-only synthetic write/flush/publish faults and mocked permission/free-space errors fail closed. Not host disk/ACL changes. |
| B08 manifest | PASS | Unit: fields/types/schema/identity/hash changed in independent archive copies rejected. |
| B09 member hash | PASS | Unit: database member mutation rejected. |
| B10 truncation | PASS | Unit: truncated independent archive rejected. |
| B11 duplicates/paths | PASS | Unit: duplicate/colliding/traversal members rejected. No supplied path is extracted. |
| B12 budgets/ZIP metadata | PASS | Unit: oversized sparse archive/manifest, compression, extra member, duplicate JSON and incomplete coverage refused; Rust duplicate-key/response bounds also tested. This is the enumerated boundary set, not every possible ZIP encoding. |
| B13 path safety | PASS | Windows synthetic junction catalogue refused; no outside file reads. |
| B14 attachments | NOT RUN | Nonempty controlled directory refused. No formal attachment references exist; missing-reference and copy-change scenarios are not implementable here. |
| B15 gate | PASS | Unit/API: default/marker/profile mismatch closed; no path or SQL interface. |
| B16 histories/journals | PASS | All supplied source tables/schema/typed equal IDs retained. Added genuine nonempty DraftVersions transaction-receipt fixture, with no Restore call. External synthetic journals excluded/unchanged. Native Restore tables were empty; do not claim nonempty Restore receipt qualification. No130D10 access. |
| B17 native create | PASS | Actual Data → Backups → Create, exact NSIS payload, matching sidecar/build; independent read-only copy validated. |
| B18 native reopen/verify | PASS | Normal close/reopen, persisted list, MetadataOnly Inspect then full native Verify. |
| B19 native corrupt copy | PASS | Separately copied/new-UUID archive with changed DB member rejected HASH_MISMATCH; original valid archive and source retained. |
| B20 native cancel/keyboard/narrow/exit | PASS | Exact-payload native double-click/Busy, Cancel, normal exit during active Verify, Enter/Tab/Shift+Tab/Escape,480/613px and source invariants. Narrator/DPI/high contrast are separately NOT RUN below. |
| B21 qualified offline delivery | BLOCKED | Expired Evaluation VM has no qualified replacement; no offline install/upgrade/OS reboot claim. |

## Exact native environment and artifacts

Windows11 Pro x64 `10.0.26200`, connected host (IPv4 Internet), actual WebView
runtime `Edg/158.0.4370.45`, DPR1. This is an authorized development host, not a
disconnected VM or installed-customer-machine exercise. Version0.1.0.

The primary native run used the **actual EXE and sidecar extracted from the NSIS**,
not an assumed identical loose build. The earlier loose developer EXE had a
different hash after the build/test cycle; it is supplementary evidence only.
The package was never installed, changed or run against a customer profile.

| Actual artifact | SHA-256 |
| --- | --- |
| NSIS-payload `rigarus-dispatch.exe` | `8fdb9a09668a9e91e03700c5f467f7924293f965333b67c206a9e5e0d9128327` |
| NSIS-payload `sidecar/Rigarus.Sidecar.exe` | `215f92b4658762b62e61cd066be2e0098b934c460fe0059e1da7e89595cd04d7` |
| `Rigarus Dispatch_0.1.0_x64-setup.exe` | `433dadeffcee49a4675204b726646e79841932d21b3bde0f37246f69d6d04c70` |

The sidecar is an onedir package, so its EXE hash alone is insufficient. Its86
file relative-name/content-hash tree digest is
`bd558a9eb870f1eb8866b9ab554fa3127c4f774091eadcc8b54ebe57ba7c4b80`;
embedded `rigarus-build.json` and authenticated UI both identified05bc3d0.
The complete fixture/archive/log/image/tree manifest remains local.

Primary local evidence locators: `native-backup-04` (nine native lifecycle/UI
checks), `native-backup-busy-03` (Busy/double-click/cancel), and
`native-backup-large-03` (active Verify exit). Only task-created roots were used.
The default-mode check reused a task-created synthetic profile without any test
writing switches and showed Create disabled; no real Windows profile was read.

Before/after primary source:43 tables,21 migrations; Projects4,WorkItems4,Crews2,
Employees1,Rigs1,DayDraftAssignments9,DayDraftMembers9,DayDraftChanges9 and
Legacy DraftAssignments1. Integer1 exists in both independent assignment types.
DraftVersions/RestoreVersions/RestoreReceipts were0 in this native fixture and
remained0; nonempty DraftVersions JSON receipt preservation was separately tested.
Full source logical digest stayed
`e0e4eac5790c5a93ee92b5ad9ab894791598dbe560c95e0caaac8da5bf39d353`.
Integrity was `ok`, FK empty, pending empty, no added versions/receipts or business
changes. The intentionally corrupted **copy** was the only managed-content fault;
SQLite Busy used a no-DML reservation. Large-fixture seed rows predated its baseline.

Native actions used real visible Windows Tauri/WebView input (owned-process local
CDP mouse/keyboard) and PID/path-checked UIA normal close/resize. They are not
browser-only mocks, nor manual customer sign-off. Basic keyboard and480/613px
passed. Narrator, DPI125/150/200%, high contrast and power-loss durability are
**NOT RUN**; no global Windows settings were changed. No extra operation approval
was refused; routine synthetic authorization sufficed. No130D10 action occurred.

## Automated regression and corrections

Python:845-case complete post-fix run PASS, plus the new nonempty-version case in
the29-case targeted run PASS; current846-case complete run/Windows CI reported in
the PR checks. Frontend153 PASS, Rust49 PASS, historical .NET35 PASS. This is
1,083 distinct automated cases once the new case is included,45 new against the
fresh main baseline. Targeted/repeated runs are not added to that count.
Packaged sidecar21 PASS is **repeat validation** of those backend tests, not21
new independent cases. Existing acceptance/UIA harness self-tests also passed;
they do not replace the known #86/#154 real native failures.

Locked uv/npm/cargo/.NET restores, Ruff/Prettier/rustfmt/type/Windows build, NSIS,
staged privacy, diff and changed-document UTF-8/local-link checks executed. See
the Draft PR's exact-head Windows CI for the final remote result. CI is not an
offline installation or customer UAT result.

Real correction: source-sidecar Git build lookup inherited the parent's stdin
pipe and stalled; DEVNULL/no-console fixes the same authenticated reproduction.
Original full run failed and was not counted PASS. A Rust test-fixture type error
was fixed without weakening assertions. Native visual review fixed the global
definition-list layout and Backups Help context. Initial local harness attempts
encountered stale WebView startup synchronization, expected the wrong Busy code,
or observed Verify already completed; those attempts are retained locally and
are not success evidence. Final payload runs used fresh ownership/readiness and
an authoritative Running check before initiating normal close.

## Operator workflow and implementation map

Data → Backups → Create (synthetic-gated) → Verified details → Close → Acknowledge;
List/Inspect/Verify/Reload/Cancel/Check original ID. No Restore/Delete/Replace.
See [reproducible synthetic fixture and steps](../../samples/synthetic-only/safe-backup.md).

- Python: `day_backup.py` shared verification, `backup_paths.py`, `backup_format.py`,
  `backup_build.py`, `safe_backup.py`, `safe_backup_api.py`; authenticated app and
  sidecar registration; existing upgrade behavior retained.
- Rust: `safe_backup.rs` strict bounded contract, fixed sidecar requests, command
  registration and exact build stamp. No arbitrary path or SQL from React.
- React: `safe-backup.tsx`/`safe-backup-state.ts`, Data navigation and scoped CSS;
  original-ID timeout handling, metadata/verification distinction, contained Dialog.
- Tests: backup/unit/API/real contract fixture, frontend and sidecar regression;
  current security/ADR/decisions/acceptance and bilingual guide updates.

## Outstanding policies and #153 prerequisites

Production encryption, destination/export and retention policies remain Open.
No automatic deletion. There is no attachment/reference model. External recovery
journal/receipt coverage needs explicit reconciliation before a full recovery set
can be defined. #153 must separately design compatibility checks, maintenance,
pre-restore verified safety backup, staged atomic activation and failure rollback;
none is implemented or exercised here. SHA proves content, not authenticity.
