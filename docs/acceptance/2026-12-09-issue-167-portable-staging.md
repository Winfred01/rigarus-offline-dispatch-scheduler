# #167 portable ZIP staging — initial engineering delivery (NOT RUN)

## GitHub sources inspected
Fetched main `09330b9f71fc41d665ef93ed8a383a4aa1532273` and owner comments #167 7444737795 / 7502849774. Examined Issue #143/#168/#169, `AGENTS.md` and design checklist, actual `tauri.conf.json` resources + NSIS config, Tauri `main.rs` Sidecar resolution and LocalAppData SQLite default, `sidecar.rs`, existing PyInstaller helper, Windows CI, offline acceptance kit/checklist, Cargo/npm metadata and `.gitignore`. The full original UI DOCX was NOT available/inspected; no UI change is in this slice.

## Actual code delivered
- `scripts/new_rigarus_portable_zip.py`: explicit opt-in `--assemble`, existing compiled Windows AMD64 desktop and sidecar PE inputs, mandatory expected input SHA256, checked Tauri version/config and exact PyInstaller `rigarus-build.json` source stamp, complete onedir inventory with reject-on-reparse/link and disallowed DB/secret/installer/backup paths, creates fresh ignored `artifacts/portable/<owned-name>` only.
- Stages `Rigarus Dispatch/Rigarus Dispatch.exe` and `Rigarus Dispatch/sidecar/Rigarus.Sidecar.exe` + all onedir files, Chinese and English operator text, bounded relative-file inventory/manifest with `release_authorized=false`, `runtime_webview2_bundled=false`, `windows_native_acceptance=NOT_RUN`, and explicit `desktop_binary_source_provenance=NotCryptographicallyEstablished`.
- Builds internal ZIP `Rigarus-Dispatch-v<version>-Windows-x64-Portable.zip`, reads back all ZIP members and compares uncompressed byte SHA256 and sizes, and writes `SHA256SUMS.txt`. No execution/installation/CLI Git operation, network, upload, schema or product-code change.
- `scripts/test_portable_zip.py`: 14 synthetic unittest cases using tiny fake PE images and temporary *synthetic* project trees. Designed to check layout+hash, opt-in, missing source files, mismatched input hashes/stamp/arch, SQLite/backup artifact rejection, occupied output, output path scope, case-insensitive collisions, source config drift, link refusal, tampered ZIP and duplicates. Case-sensitive collision setup skips when the filesystem cannot represent a colliding pair. Tests import only the packager and stdlib; never execute a fake EXE.
- Design-first plan: `docs/design/2026-12-09-issue-167-portable-staging.md`.

## Actual verification status (do not invent)
- GitHub branch source and changed-file inventory can be independently reviewed. No EXE or ZIP binary uploaded to GitHub.
- **Synthetic Python test suite: NOT RUN on exact PR checkout** in this authoring session; draft tests need real existing Python3.13 and Windows/NTFS verification. No unqualified test PASS claim.
- **Real portable EXE / Sidecar / WebView2 / offline / data move + upgrade / Windows UAT: NOT RUN / BLOCKED**. No first portable ZIP asset yet, no customer distribution or Release. The Tauri v2 Windows resource-path convention supports the proposed layout, but **cannot substitute for actual normal-user unpack-and-run smoke**.
- The packaging tool's `--source-commit` is cross-checked with Sidecar's embedded build stamp, but desktop EXE has no embedded cryptographic commit attestation; its input SHA binds bytes, **not** independently proven build provenance. Human source/build CI provenance still required.
- The current `bundle.windows.webviewInstallMode=offlineInstaller` applies to NSIS; it does not install WebView2 for unbundled ZIP. Zip notes state WebView2 must already exist; no absent-runtime qualification is claimed.
- Potential sidecar dependencies with `.pem` or disallowed files intentionally **BLOCK until reviewed**, rather than leaking secrets or silently dropping needed runtime resources. Do not relax filters for a green test without scoped review.

## Safe follow-on gating
1. Use Windows Python3.13 to run only synthetic unit tests and source/style/privacy checks. Confirm file paths, hashes, all ZIP members, no secret/DB imports and zip consumer extraction into isolated directory. Fix test/packager bugs in same Draft PR, preserving failed evidence.
2. After separately approved clean Windows11 build using locked dependencies, supply actual desktop and sidecar SHA pins and run file-only assembler in fresh ignored output directory; **do not launch or publish** until explicit scope and safety checks.
3. On *legally qualified* isolated Win11 no-developer-tools environment, test unpacked EXE, Sidecar startup/exit, WebView2 installed/absent behavior, fully offline, normal-user, data/persistent SQLite/revisions/backup, move directory, genuine version upgrade and error messages. Record BLOCKED where environments missing.
4. First-downloadable-ZIP product scope remains upstream: #168 UI parity and owner acceptance; #169 real nullable Employee+Skill Save; #175 bulk employee import; real WorkItem skill/minimum-staffing scheduling, calendar/history and agreed export. This script is not substitute for functionality.
5. No auto merge / tag / GitHub Release; preserve `v0.1.0-preview.1` NSIS asset and existing frozen S3 evidence / customer data.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`; Descriptor NOT GENERATED; S3-A NOT RUN.

## Windows engineering verification — December9 continuation

**Current outcome: synthetic file engineering PASS with 2 explicit SKIP;
real product ZIP assembly BLOCKED; Windows portable execution NOT RUN.**
This section supersedes the earlier authoring-time NOT RUN statements only for
the checks actually executed below. It does not qualify a customer preview.

### Source, authority and environment

- Latest fetched main: `09330b9f71fc41d665ef93ed8a383a4aa1532273`.
  Original Draft219 head: `3f1b01505c64d690c5a4645921d9a6346e583835`.
- Design continuation `ff6210d`; RED regression commit `9d87564`;
  repaired/formatted script and tests `6a0f79444db26c845e6f0f8a0e1be6e03fe7907e`;
  narrow privacy-path integration `87238d9a2c6960a786d32e691f68f11c13b7f7b9`.
  Follow-up RED `1e60e47`; final executable script/test source
  `81227f97022519d8cb4c43d8874809a353fe4397` also binds the reviewed stamp bytes
  and rejects raw archive path aliases. Later report-only commits keep these bytes.
- User expressly authorized this same-PR Windows synthetic verification and minimal
  fixes; conditional file-only staging requires independently reviewed matching
  artifacts. This is not release, database or native-execution permission.
- Existing independent worktree; main/user changes, frozen7bfed63, old artifacts
  and evidence untouched. No duplicate PR. Windows11 x64 build26200, NTFS,
  administrator=False, existing Python3.13.7, assertions enabled/optimization0.
  PYTHONHOME/PYTHONPATH/PYTHONOPTIMIZE unset. Ruff0.15.6.
  No tool/dependency install, restore/update, application build or runtime change.

### Actual failures preserved, then fixes

1. Original command `python -m unittest discover -s scripts -p test_portable_zip.py -v`
   on the exact original head: **14 run / 11 PASS / 1 ERROR / 2 SKIP**, exit1.
   Missing-EXE fixture failed in its own digest helper before reaching the
   packager. Pins are now captured before fixture mutation; the strict expected
   refusal remains unchanged.
2. Regression-first expanded suite against unchanged packager: **20 methods /
   15 failing assertion records (including subtests) / 0 errors / 2 SKIP**, exit1.
   It demonstrated env/journal/diagnostic leakage by filename, Windows directory
   aliases/file-directory conflict, reserved/trailing/control path components,
   ignored traversal errors, extra ZIP directories and copied-byte drift.
3. Minimal file-only repairs preserve failure outputs, reject those cases,
   snapshot every Sidecar input plus pinned desktop bytes, and check each copied
   file against the snapshot before archive creation. Missing/dangling reparse
   metadata is checked with lstat; hardlinks refuse. No payload input is executed.
   Inputs must remain quiescent and trusted; these checks are not an OS exclusion
   protocol against arbitrary hostile concurrent writers.
4. Original staged privacy scan actually **FAIL**ed: the two new scripts/*.py
   paths were outside its .ps1-only automation rule. Added only the two exact
   reviewed filenames; no general Python-script exemption, no secret-scan change.
   Exact allowed/denied probes: **8/8 PASS**. The actual staged scan then passed
   **798 paths**.
5. Follow-up raw double-separator/dot/backslash aliases and stamp drift between
   semantic read and snapshot:33 methods /4 failing assertion records /2 SKIP,
   exit1 before repair. Final guards reject those aliases and require the snapshot
   hash to match the exact strict-UTF8 stamp bytes that supplied source/version.

### Current synthetic results and limitations

Final reviewed command: **33 methods / 31 PASS / 0 FAIL / 0 ERROR / 2 SKIP**,
exit0, 1.209s on repaired source. Includes real disk ZIP creation and fresh
synthetic extraction; every member byte hash, size and manifest entry is checked.
Fake PE headers and a fake DLL are fixtures, never runnable acceptance evidence.

- SKIP: this NTFS directory cannot represent two case-distinct filenames.
  Pure string tests independently reject full-path and directory-prefix aliases.
- SKIP: real Symlink creation unavailable in this execution context; permissions
  unchanged. Reparse, ancestor, dangling-reparse and hardlink tests use mocked
  metadata and **do not qualify real junction/link behavior**.
- Audit hooks reject subprocess/socket/OS-exec/SQLite actions during the suite;
  no forbidden action was attempted. Product EXE/Sidecar/Worker starts=0;
  CIM/S3/SQLite connection/Backup/DDL/Construct=0.
- Ruff check/format, Python AST, strict UTF-8, PowerShell parser, Git diff check
  and staged privacy PASS. No relative Markdown link added by this continuation.
  No broad unittest, full Windows CI, GUI, offline VM or installer execution.
  Existing main CI361 was in progress at observation; no CI was started/retried
  by this task. [skip ci] preserves the bounded test scope.

### Measured script/runtime identities

| Input | SHA256 |
|---|---|
| Original packager | `58d2255fe2647d406423829ff936fb374c96c89f4b07357a7ed78fe579bbcbc3` |
| Original tests | `e8e29cf218c777a07256237d4344b8398f2ff037e63bc528100eafc3fc0a8a01` |
| Repaired packager | `734c3a9102df954e71ae47553c559e6562cc7d9ee2ab6613a221c68175e6f00b` |
| Final tests | `1fd40ac4181434ce864706f22e06a09cda40265d2fb80bb7e42fdc2fa55d518c` |
| Narrowly amended privacy scanner | `331e15f2850d352d77dbcfba7dcac5bd249729fea196855821505596e1a37d4b` |
| Existing Python venv Launcher | `200d001707ed494066ef00e31e38330e32490c2a74a450ca5d66d2179396fd0e` |
| Existing Base Interpreter | `d932e5e2f324d57f392e8fd063dcf6d0185be8a664c57c6d24e7762ed02c28ca` |

### Read-only product artifact inspection — not a new candidate

Bounded scan of standard existing checkout build paths found38 desktop EXEs.
Only6 had a single readable adjacent Sidecar stamp;32 remain unobserved/missing
under that check. No observed stamp matched current main09330b9 or baseline012fda4.
Four most recent standard-path desktop/Sidecar pairs were hashed read-only.
Timestamps are observations, not source/build proof. This does not claim an
exhaustive search of every private directory or independently attest desktop code.

Most recent observed standard-path sample (historical version0.1.0):
Sidecar stamp claims `9232da99d5867aca593fd8364f74ae0edc3fb64f`;
desktop size12,104,704 bytes. No independent desktop-to-source chain was found.

| Historical sample | Actual SHA256 |
|---|---|
| Desktop EXE | `50f9f9b3f7f3c88aae42cf3107c0ba9e1398b4f78a0e6292b87328b29ed4d23a` |
| Sidecar EXE | `2345df1e87c4775177d0cf174e906f82a0bad8972f11e343eadfce779705333a` |
| Build stamp | `11c90c36a0bd50a6866174015253325b1ebd115f97c78c086ad73212705523d6` |
| SQLite DLL (not loaded) | `e8f3655d8abce668ff7dc3811167f1a85e08704ba03c51515cacf02d0be21e7b` |
| SQLite PYD (not loaded) | `1f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2` |
| Required base_library.zip | `9a486def4189a21721dcdb3a0866c3c08fc26182c18e371bb04339cee7a84bf6` |

**Real candidate assembly=0, BLOCKED. No new product ZIP SHA exists.** Known second
blocker: existing Sidecar needs _internal/base_library.zip, which the original
blanket .zip rule rejects. It was not silently omitted or allowed. A follow-up
review must define a narrowly scoped, provenance/hash-bound runtime-resource
exception and malformed-archive/privacy tests. PEM resources likewise remain
blocked pending specific review. No existing DLL/archive was replaced or inspected
by execution. The packager is not yet capable of staging a normal complete
PyInstaller package under the current blanket archive policy.

### Preserved product boundaries and next approvals

main.rs resolves sidecar/Rigarus.Sidecar.exe through BaseDirectory::Resource;
the staged relative layout matches that source contract, **native proof NOT RUN**.
Default data is LocalAppData/RigarusDispatch/data/rigarus.db; the existing explicit
smoke-data override is unchanged. Moving ZIP does not migrate that database.
NSIS offlineInstaller does not bundle/install WebView2 in the standalone ZIP.
No OS setting, environment override, data path or product source changed.

Next: review this same Draft and the exact runtime-resource allowlist follow-up;
then approve a matching locked Windows build/source/complete-file provenance and
one fresh file-only candidate assembly. A separate standard-user isolated native/
offline/no-tools/WebView2-present-and-absent/data-reopen/move/upgrade acceptance
scope is required afterward. Preserve functional-first #168→#169→#175→real
scheduling/history/export order and a distinct final Release decision.
No automatic merge, public ZIP, Release or follow-on native task.

Raw logs, temporary/private paths and artifact inventories remain local.
Historical failures and all old guards/packages unchanged; no new221-file
verification is claimed. All three global flags remain false; Descriptor NOT
GENERATED; S3-A NOT RUN. Stop for human review.
