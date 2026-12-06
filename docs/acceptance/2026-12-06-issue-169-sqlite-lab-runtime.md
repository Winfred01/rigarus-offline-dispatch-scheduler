# R0 isolated SQLite Runtime — qualification evidence

## Verdict and scope

**Ready with conditions — candidate lab Runtime review only.**
Actual pinned SQLite3.54.1 loaded and passed the bounded compatibility checks.
No host/default Runtime was upgraded; no full S2, migration, used-profile or
production qualification follows. PR194's historical0/0/17/1 M matrix is intact.

Current-conversation owner continuation/authorization covers this minimal
Runtime-source/package/compatibility slice. Main baseline
**cd0a41824592d9139852a28d90671058669546f9**, human-merged194.
[Draft PR195](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/195).
Design-first0d35f64222b5536a23ec45bdc0671dc0f2ed4eb0; first tooling31f5c90;
corrected actual tool/image build **db747ab10abd5e3c667bd552d4c125b4a2967a58**.
Final documentation HEAD and current CI are maintained in the PR ledger.
See the [pre-code plan and exact source/ABI boundary](../design/2026-12-06-issue-169-sqlite-lab-runtime.md).

## Exact executed component identities

Official fixed [x64 download metadata](https://www.sqlite.org/download.html)
and [3.54.1 source identity](https://www.sqlite.org/releaselog/3_54_1.html)
were checked before implementation; no floating latest dependency or mirror.
[Official WAL guidance](https://www.sqlite.org/wal.html) includes this version
in the repaired-version range. That is not an all-defect certification or a
reproduction of the original WAL race.

| Component | Actual identity |
| --- | --- |
| Exact archive | https://www.sqlite.org/2026/sqlite-dll-win-x64-3540100.zip |
| Archive bytes |1450919 |
| Official SHA3-256, independently matched |c2d09c8babb9399277055c057c97a53f1ffd7c5f11d0c1f2118ffdfa39f2daa4 |
| Independently computed archive SHA256 |f436f53ad8f965af43f3817b42c99c0689e6787f6b7ace208fe38dab7ffc4971 |
| Actual SQL/binding/DLL C API |3.54.1 |
| Actual sqlite_source_id() |2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76 |
| Lab sqlite3.dll |3519488 bytes; SHA2564b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea |
| Actual _sqlite3.pyd |Unchanged CPython3.13.7 extension, SHA2561f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2 |
| Matched default/lab Sidecar EXE |7644755 bytes; SHA256fcd8e084bb667d45795f865ff6976d10db38e975c6b2f66ce882476828cf7484; build db747ab10abd5e3c667bd552d4c125b4a2967a58 |
| Complete default catalog |86 files; SHA256180eed3c66ca6aad5855ddc6fee08a2b06a1097029846be8812ef01853fcd72a |
| Complete lab catalog |86 files; SHA256d0da2233401a01f2b9325faf157b3226ec0122f806442d601f1ade5ddca00465 |
| Only changed member between the copies | _internal/sqlite3.dll; default old SHA256e8f3655d8abce668ff7dc3811167f1a85e08704ba03c51515cacf02d0be21e7b |
| Thread configuration, actually queried |THREADSAFE=1; Python sqlite3.threadsafety=3; complete options retained locally |
| Authenticode |Actual SQLite DLL NotSigned; no protection or policy was disabled. SHA3/HTTPS provenance is not a digital signature |
| Windows test host |Windows11 10.0.26200 AMD64; Python3.13.7, existing locked PyInstaller6.22.3; no VM/install/disconnection qualification |

An actual fresh ordinary Python process still reports **3.50.4** after all
checks. Default-package Runtime also remains3.50.4; this PR **does not fix or
qualify the normal NSIS Runtime**. Lab-only files are ignored artifacts, never
Release assets, a transferable maintenance permit or a customer package.

## Executed matrix and layer boundaries

| Case | Actual result / evidence layer |
| --- | --- |
| R01 fixed archive origin/size/SHA3/ZIP/AMD64 | PASS — real1450919-byte archive, retained original, strict extraction/readback |
| R02 default source immutability | PASS — complete86-file catalog before build and after all tests identical |
| R03 actual lab loaded identity | PASS — real PE memory SQL, loaded DLL/C API/source/hash/build agree |
| R04 default-versus-lab controls | PASS — same EXE/PYD, only DLL differs; actual owned preflight exits below |
| R05 patched parent C0/C1/v1/preflight | PASS —84 tests,40.135s; parent actually3.54.1; source layer, not GUI |
| R06 actual patched Sidecar contracts | PASS —24 SidecarTests,43.893s, all configured to the exact lab image |
| R07 strict negative tooling contracts | Initial corrected local run18 cases:17 PASS/1 SKIP; actual skipped junction separately PASS under approved non-admin native context |
| R08 unknown/gate/overwrite/partial protection | PASS in the tool contracts; no automatic deletion or success-manifest publication on injected copy/sync/readback failure |
| R09 owned exit/resource cleanup | PASS — six preflight handles observed, fixed tests exited successfully, exact default/lab image residual count0 |
| R10 full ordinary engineering CI | Current exact-head result tracked in PR195; does not exercise/adopt this patched DLL by default |

Source84 = C0 24 + C1 20 + backup25 + backup API4 + preflight11.
These are repeated existing checks, not84 new independent tests. The18 new
tooling contracts cover pin/size/CRC/PE, duplicate/case/traversal/symlink entries,
unrecognized data/reparse, closed opt-in, source/build identity, no overwrite,
copy/sync/readback faults, space budget, origin/redirect, strict JSON/forged gates,
preloaded-process refusal and an actual exact-source child import.

Initial sandbox junction creation returned exit1 and was SKIP, not PASS.
A separately approved native invocation first measured the current token
**non-administrator**, then the same owned junction case passed in0.047s.
No elevation/UAC, ACL, policy or unknown-path operation was used. The original
skip remains recorded; supplemental execution is not an extra independent case.

The fixed packaged selection is SidecarTests only:24 cases. The8 source-only
fault contracts appended by the ordinary32-case packaged CI selection are
excluded here, not misrepresented as testing the patched PE.
The patched source driver binds its children to the exact checkout, but a child
using the unchanged host interpreter may still load3.50.4; those are old-runtime
controls, not proof that every Python subprocess was upgraded.

### Actual paired preflight exits

| Target | Opt-in metadata | Default closed | Database argument refused |
| --- | --- | --- | --- |
| Original default Sidecar |2:3.50.4/Blocked |2 |2 |
| Separate lab Sidecar |0:3.54.1/PatchRecognizedOnly |2 |2 |

All six exact owned handles signalled exit. Probe-driver success only means its
assertions matched; it does not transform exits2 into worker success or Held.
Every report keeps preparation/migration/Verified Quiescent/LabEvidenceHeld
false. No Tauri/WebView/Origin/Store, installer or actual S2 Worker ran.

## Preserved first failure and smallest correction

First tooling/image31f5c90 loaded actual3.54.1 and completed84 source tests:
**83 PASS/1 FAIL**,42.207s. C0's real child-ready assertion failed. A fixed
import-only child independently returned exit1 with ModuleNotFoundError for
rigarus_backend. Cause: the new driver changed only its own sys.path while the
child ran from the repository root without the backend import path.

Corrected only the driver's process-local PYTHONPATH binding to the exact
checkout and added a real child/source-file assertion from an unrelated owned
directory. No C0 ten-second budget/readiness/SQLite/history assertion changed.
Corrected db747ab then passed84/84; no claimed performance or SQLite defect.
Original failed log, import diagnostic and both first-build trees are retained.

Git staging also once reported Out of diskspace. Capacity samples varied, so
the exact quota/host cause is **unconfirmed**. Source files remained intact.
Only two owned CI312 archive/installer files (not DB backups/recovery points)
were relocated to a new local evidence directory with exact original/post-move
SHA verification, preserving all bytes. A transcribed expected digest typo
was caught before any move and corrected against the prior independently
computed hash. No unknown cache/file cleanup or host setting change.
Initial bootstrap Ruff E402 was corrected with one narrowly documented import
bootstrap exception; it does not suppress any test or business assertion.

## Data/compatibility claims and exclusions

Actual source/packaged cases exercise strict schema21 admission and migration
history/SQL fingerprints, both external Weekend Consent triggers, typed FullDay/
Legacy rows and histories, sequence high-water, profile/receipt identity, WAL
Online Backup, backup-v1 Inspect/Verify, C1 Unsupported/negative outcomes,
default production gates and supported save/reopen paths. The underlying test
assertions include integrity=ok/FK0/logical equality where applicable.

Each suite uses its own disposable synthetic fixture; intentional fixture
initialization and expected CRUD are separate from read-only snapshot checks.
There is no single shared S2 source DB or aggregate M16 digest to report.
Existing tests dispose their temporary data by their original cleanup contract;
source definitions, assertions, runtime records, raw logs and package originals
are retained. No customer/used Profile or protected recovery scene was opened.
Do not adopt any R0 HTTP-used fixture as a FreshOfflineLab later.

Only two new developer tools and these two docs change. Product modules,
Schema21/frozen hash/backup-v1, C0/C1, Submit/Receipt hashes/153, Tauri/IPC/UDF,
dependencies, CI/workflows and the normal packager/NSIS inputs remain unchanged.
No new Schema or employee feature, unknown-request replay/cleanup or host update.

## CI, review and next action

Main [CI316](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47598549057)
SUCCESS is baseline only. First-tool and corrected-tool automatic CI317/318 are
tracked with their exact commits in PR195; final docs HEAD has its own ledger.
Normal CI checks the new tool contracts and full ordinary regressions/builds.
It does **not** use the lab DLL for its normal source/NSIS jobs; local matched
Windows measurements above are the actual candidate-DLL evidence.
No manual rerun, timeout increase, dependency/workflow change or installed test.
CI297's old mock-harness timeout and CI309's cancellation cause remain unconfirmed.

Recommendation: review the pinned candidate and tools, then resume the
already-authorized S2 implementation using a newly built matching lab Runtime
and **new constructor-owned, never-HTTP/WebView profiles**. This does not ask
again for S1-D1–D5; it does not accept S2 without its actual held-session/worker/
M01–M18 evidence. Historical M18 remains BLOCKED for its original3.50.4 build;
the current candidate passes only the Runtime prerequisite subchecks.

S2 continuous lease/reservation, private held capture, fixed Worker, crash/
cancel/two-reopen and future FK policy still require their actual work.
S3/migration/PR A/175 need separate owner authority. No migration permit follows.

migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.
A04 FAIL; B19/B22 BLOCKED; full C2-B/used-profile maintenance unqualified.
153 R13/R14/R19 NOT RUN; offline install/upgrade/OS restart BLOCKED.
No customer/130D10, vendor contact, automation/security/host update,
automatic merge/Issue closure or GitHub Release. Human review remains required.
