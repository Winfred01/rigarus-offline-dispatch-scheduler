# R0 — isolated patched SQLite lab bundle

## Authority, baseline and Design Compliance Checklist

The owner's current conversation says **同意授权** after the proposed bounded
Runtime-source/package/compatibility follow-up. Execute only that isolated
remediation slice. No host installation/replacement, default-package upgrade,
S2 acceptance, migration or employee authority is inferred.
PR194 is human-merged; fetched main **cd0a41824592d9139852a28d90671058669546f9**.
Its CI316 was running at inspection; prior CI315 is historical preflight evidence.
Branch codex/issue-169-sqlite-lab-runtime; preserve original checkout edits and
all194 artifacts/results. New separate worktree, no merged-branch rewriting.

- [x] Reread AGENTS/checklist; current plan/delivery/architecture/data/demo/owner
  decision sections;193/194 scope, C0/C1 source and M01–M18 report.
- [x] Existing Python requires3.13; official CPython3.13 Windows build properties
  still reference sqlite-3.50.4.0. Merely choosing a newer Python patch is not proof.
- [x] Official SQLite download metadata supplies an exact current x64 archive
  and SHA3; release log supplies the source ID. Use fixed values, no latest URL.
- [x] No UI change, so original DOCX figures are not applicable.
- [x] No default startup, business store, C0/C1, Schema, backup format, dependency,
  CI/workflow, packaging-script or host configuration change is required.
- [ ] Actual new bundle/API/schema/backup compatibility and retained source hashes.
- [ ] Current-head CI, documentation/privacy/diff and independent owner review.

Tracked source revisions/checkout UTC/hash/read ledger stays local. This checklist
records a current read, not a reinterpretation of historical pending approvals.

## Candidate and alternatives

Choose **SQLite3.54.1 Windows x64**, only in a separately named lab bundle:
- URL: https://www.sqlite.org/2026/sqlite-dll-win-x64-3540100.zip
- Exact official size:1450919 bytes.
- Published archive SHA3-256:
  c2d09c8babb9399277055c057c97a53f1ffd7c5f11d0c1f2118ffdfa39f2daa4
- Release SQLITE_SOURCE_ID:
  2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76

Sources: [download metadata](https://www.sqlite.org/download.html),
[release identity](https://www.sqlite.org/releaselog/3_54_1.html),
[official WAL fix scope](https://www.sqlite.org/wal.html),
[public-domain terms](https://www.sqlite.org/copyright.html),
[CPython3.13 build source](https://github.com/python/cpython/blob/3.13/PCbuild/python.props).

3.50.7 would minimize engine-version delta, but its historical Windows binary
and independently published archive checksum have not been established here;
building that backport needs a separate compiler/build review. Do not improvise
an unverifiable binary. A Python minor upgrade conflicts with the current lock.
A current official prebuilt3.54.1 keeps this qualification independent of host
installers and new build tooling. Its larger feature delta requires compatibility
tests; matching C API/version alone is insufficient. No production adoption follows.

## Implementation Plan and exact files

Only new developer tooling under backend/tests and these design/acceptance docs:
1. tests/sqlite_lab_bundle.py: fixed opt-in Build/CheckPackage/CheckSource commands.
2. tests/test_sqlite_lab_bundle.py: bounded archive, identity, copy/readback,
   no overwrite/default mutation, unknown/reparse rejection and fault tests.
3. This plan and a separate sanitized actual-results report.

**Build:** require an existing task-built default Sidecar at its fixed repository
artifact path, exact current Git build stamp and closed production flags.
Inventory the whole source bundle, reject reparse/unexpected data, bound file
count/bytes/depth and preserve its complete catalog fingerprint. Exclusively
create artifacts/sqlite-lab-runtime; no adoption/overwrite. Download only the
fixed official HTTPS URL with bounded bytes/time, enforce final host/size/SHA3,
retain archive plus independently computed SHA256. Validate ZIP entries,
duplicates/case/path/encryption/symlinks/uncompressed budget and AMD64 PE identity.

Copy the task-built image/dependencies into the new lab folder, omitting its old
SQLite DLL; exclusively write and sync/readback the verified replacement only
there. Never modify Python installation, original frozen package, PATH, registry,
ACL, dependency lock, default NSIS payload or normal loader behavior. Publish a
strict synced/readback runtime-manifest.json only after complete copy/source
recheck; record exact build, full before/after catalog, executable/old/new DLL
identity, archive hashes and false gates. Failed/partial output remains; no cleanup.

**CheckPackage:** revalidate manifest/catalog, execute the exact owned lab image
through194's existing bounded preflight, verify actual3.54.1/source ID/DLL hash,
and observe owned exits. Run only existing SidecarTests (fixed class); its helper
source-only fault suite is not rebranded as a patched packaged test. No installer,
Tauri window, GUI Store, customer Profile or new HTTP API is introduced.

**CheckSource:** only a new isolated test-driver process may preload the verified
lab DLL before any sqlite3 import; assert actual loaded path/version/source/hash,
then run fixed C0/C1/backup/preflight suites on their new disposable fixtures.
This does not replace a host DLL. Any Python child still using the default
interpreter is explicitly an old-runtime control, not covered by the patched
parent-process claim. Existing full ordinary CI remains a separate baseline;
do not add a second full suite to a job or enlarge budgets.

## Failure/compatibility contract and tests

| Case | Expected / planned layer |
| --- | --- |
| Default opt-in absent | Refuse before touching artifact roots; unit |
| Source build/catalog mismatch, unknown data/reparse | Refuse and retain; unit |
| Wrong size/SHA3, duplicate/traversal/oversize/non-AMD64 archive | Refuse before publish; unit |
| Existing destination, copy/sync/readback failure | No overwrite, no success manifest; unit |
| Exact patched DLL actually loaded | SQL/C API/module/hash/build must all match; Windows package |
| Source original remains byte-identical | Full catalog before/after; actual build/package |
| schema21, typed FullDay/Legacy/history/sequences | Current exact C0 and packaged regressions; source/native layers separate |
| backup-v1, C1 negative state, false gates | Existing source/packaged tests; no migration/positive WebView claim |
| Current ordinary engine/default package | Unchanged source catalog and full normal CI; not an upgraded production package |
| GUI/offline install/S2 held session | NOT RUN/BLOCKED, no qualification inherited |

Stop on unverifiable archive/ABI/schema/receipt compatibility, source mutation,
unsupported path, insufficient storage, need for host/default-loader change or
new dependency/workflow/build-system requirements. No DLL whitelist workaround,
security disable, timeout increase, retry/replay or copying an existing DB.

## Acceptance boundary

### First execution finding, before the bounded driver correction

Product31f5c90 built a valid pinned lab archive and loaded actual3.54.1.
Its first fixed source run completed84 cases:83 PASS,1 FAIL at C0's owned
child-ready assertion. A separate fixed import-only child from the same root
confirmed exit1/ModuleNotFoundError: the new driver inserted BACKEND only into
its own sys.path, not its children's environment. Preserve both original logs.
Correct only the test-driver PYTHONPATH to the exact checkout backend, and add
a real child-import/source-file assertion from outside the repository. Do not
change C0, its ten-second budget, readiness/data assertions or SQLite behavior.
Rebuild under the corrected commit; preserve both original artifact trees.

Only a **candidate patched lab Runtime** can be recommended for review.
This is not an official SQLite certification, all-engine security audit, original
WAL-race reproduction, S2 complete M18/held-session qualification, or production
Runtime upgrade. Source/native/full CI/GUI/installation evidence remain distinct.

migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.
A04 FAIL; B19/B22 BLOCKED; full C2-B/used-profile maintenance unqualified.
S2 M01–M17 and full M18 remain unqualified until their actual independent work.
S3/PR A/175,153 R13/R14/R19 and offline installation gates are unchanged.
No customer/130D10/unknown request access, restore/cleanup, schema/new migration,
Employee code, host/security/automation changes, automatic merge/Issue close/Release.
