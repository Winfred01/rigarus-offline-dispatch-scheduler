# #167 — First portable ZIP: isolated staging-tool design

## Windows engineering continuation (December9, before repairs)

Live main09330b9f71fc41d665ef93ed8a383a4aa1532273; Draft219 exact source
3f1b01505c64d690c5a4645921d9a6346e583835. Only this PR is open; no existing
portable verification worktree was found. Read root AGENTS, project plan,
delivery playbook, decisions, checklist, Issue167 and its three comments,
actual packager/tests, Cargo/Tauri config and main.rs data/resource resolution.
User explicitly permits synthetic file tests and fixes in this same PR, plus
read-only artifact provenance checks. No UI, app build/launch or database scope.

Original actual Windows11 build26200/Python3.13.7 result: 14 methods, 11 PASS,
1 ERROR, 2 SKIP, exit1. Missing-EXE test computes a digest after deleting the
fixture, so it never reaches assemble. Case-collision setup cannot create two
case-distinct files on this NTFS directory; symlink creation is unavailable.
Keep those observations and permissions unchanged.

Plan: preserve existing input pins before fixture deletion; first add RED
regressions for sensitive env/journal/diagnostic paths, Windows component aliases,
ZIP directory injection, missed traversal errors and copied-byte drift. Repair
only file-level validation/copy/readback. Test reparse/ancestor/hardlink refusal
with metadata mocks where real link setup is unavailable; do not label mocks as
native link qualification. Improve default opt-in test by invoking main with
synthetic arguments and a mocked assemble callback. Extract only synthetic ZIPs
into fresh temporary directories and compare bytes. Do not relax PEM filters.

After green, measure exact script/test hashes and run Ruff/format/AST/UTF8,
diff and staged privacy. Then read existing artifact metadata/hashes without
executing EXEs or loading SQLite. Actual candidate assembly is conditional on
independent matched-source provenance and explicit file-assembly scope; otherwise
BLOCKED. Current S3 lab Sidecars must not substitute for a matched desktop pair.
No new PR, dependency/workflow change, general test discovery or real runtime
experiment. Existing frozen7bfed63 and evidence are never written.

Observed additional integration failure: the unchanged staged privacy scanner
rejects scripts/new_rigarus_portable_zip.py as an unexpected path. Add only the
two reviewed Python filenames to its path allowlist, not a generic scripts/*.py
exception. Preserve every existing secret/path rule and run negative regex probes
plus the actual staged scanner. No workflow or other execution gate changes.

## Current inspected baseline and decision authority
- Owner request (December9): continue toward **first unpack-and-run Windows x64 ZIP** for Rigarus. This is **engineering preparation**, not permission to ship unfinished product or publish any asset.
- Starting fetched main: `09330b9f71fc41d665ef93ed8a383a4aa1532273` (PR #215/#217/#218 have merged). Use isolated `codex/issue-167-portable-staging` branch; don't change main, user worktrees or frozen 7bfed63b S3 artifacts.
- Read AGENTS.md, DEV-DESIGN-CHECKLIST, #167 owner comments [7444737795](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/167#issuecomment-7444737795) and [7502849774](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/167#issuecomment-7502849774), #143/#168/#169, `tauri.conf.json`, `main.rs`, `sidecar.rs`, `Build-RigarusSidecar.ps1`, `.github/workflows/ci.yml`, `New-TauriAcceptanceKit.ps1`, release checklist, package/Cargo config and `.gitignore`.
- **Prior owner release order retained:** #168 real UI acceptance → #169 Employee+Skill genuine persistence → #175 atomic bulk employees → WorkItem required skills/actual schedule recommendations, history & agreed export → **#167 actual portable release candidate**. This task may prepare a packager, but cannot call packaging success release-qualified or advance dependent product gates.
- Current public `v0.1.0-preview.1` has a ~316MB NSIS setup EXE and SHA256SUMS; not a portable ZIP. Existing NSIS workflow and already published assets remain untouched.
- `src/Rigarus.Tauri/src-tauri/tauri.conf.json`: bundle target NSIS, sidecar resource path `sidecar/`, `webviewInstallMode=offlineInstaller`. `main.rs` resolves `sidecar/Rigarus.Sidecar.exe` via `BaseDirectory::Resource`, and SQLite default path via `local_data_dir()/RigarusDispatch/data/rigarus.db`. No portable-mode override in the product.
- Tauri v2 docs: Windows resource directory normally resolves to directory of main EXE, but **runtime smoke remains necessary**. The NSIS WebView2 offline installer setting **does not automatically make an unbundled ZIP self-contained**. Missing runtime on target Win11 must be tested/communicated rather than bypassed.

## Design Compliance Checklist
| Requirement | Grounded current behavior | This bounded change / invariant | Acceptance |
|---|---|---|---|
| ZIP, not installer | CI currently builds NSIS | New opt-in **file-only packager** accepts matching already-built desktop EXE and onedir Sidecar, stages `Rigarus Dispatch.exe` at root beside `sidecar/Rigarus.Sidecar.exe` | Static archive path inventory and hashes |
| Source/version provenance | Sidecar embeds `rigarus-build.json`; desktop binary has no cryptographic source identity attestation | Pin git HEAD, checked sidecar stamp and app binary hash; **do not claim desktop EXE source proof from git HEAD alone** | Reject mismatched sidecar/stamp |
| Privacy | Public repo, raw SQLite/customer files must not ship | Reject DB/backup/secret/user artifacts, reparse, untrusted output, unexpected directory; no raw absolute paths in manifest | Synthetic bad-file rejection |
| User data | `main.rs` uses LocalAppData, not exe folder | Never package data; explain ZIP-folder move/update and user-data separation | Read-only source inspection, later native synthetic reopen |
| WebView2 | NSIS offlineInstaller is installer-only | No WebView2 bootstrap/permissive security switches added; bilingual warning and explicitly BLOCKED absent-WebView2 acceptance | Docs present, no unsupported portable claim |
| Safety and release | #167 prerequisite sequence open | Never auto-upload GitHub Release, tag, public ZIP, change main, relax migration/Publish safety or alter old assets | No release credentials or upload actions |
| Tests | No portable ZIP checker exists | Add synthetic-only PowerShell test harness with plain fake PE fixtures, inspect ZIP entries, checksum and rejection on collision/unsafe input; **never run real EXE** | Real Win11/Pwsh + actual source checks separate |
| CI | Broad Windows workflow includes native/DB/Pipe | Do **not** auto-trigger broad CI in this slice; preserve workflow unchanged; document later scoped job integration after safe review | CI NOT RUN until authorized |

## Implementation Plan (packager code only)
1. New `scripts/New-RigarusPortableZip.ps1` with explicit `-Assemble`; default closes without side effects. Inputs fixed to exact source checkout paths (release desktop `src/Rigarus.Tauri/src-tauri/target/release/rigarus-dispatch.exe`, `artifacts/sidecar/Rigarus.Sidecar`), source HEAD and app version from checked `tauri.conf.json`. New ignored `artifacts/portable/<fresh-task-folder>` only.
2. Validate fresh output, regular files/no reparse, x64 PE file headers, full sidecar inventory and packaged `rigarus-build.json` source commit/version. No PyInstaller/cargo/npm execution, package-copy only; fail closed on unknown/missing resources or forbidden file extensions. Input/resource paths must not be aliases of output.
3. Stage a **normal directory** with `Rigarus Dispatch.exe`, `sidecar/Rigarus.Sidecar.exe` and entire sidecar onedir `_internal`, bilingual `START-HERE` and manifest listing paths, byte sizes, SHA256 and provenance limits; then ZIP with single expected folder prefix. Reopen archive, ensure members are unique/case-insensitively, no traversal, file hashes match staged bytes, generate SHA256SUMS.
4. Synthetic test harness may create its own isolated fake PE and stamp fixtures under a new ignored directory and call the packager as a separate *test-only file operation*. No executable loading, SQLite/Worker/sidecar, WMI/CIM, GitHub publication, network or migrations. Test success/corruption/collision/missing WebView2 limitations.
5. Single Draft PR for human review. Actual Windows build, portable runtime, WebView2 absent/offline VM, data compatibility and customer acceptance remain **NOT RUN/BLOCKED**. No automatic merge/Release.

## Acceptance and remaining blockers
- Static package contents, hashes, source and excluded data: **NOT RUN on real Windows**; synthetic test suite **NOT RUN until executed in approved environment**.
- Windows normal-user extracted EXE: **NOT RUN**. Sidecar startup and stop, no-dev-tools, true offline, WebView2 absent, version upgrade, folder move, DB/backup/versions retention, user testing: **NOT RUN / BLOCKED**.
- Required product #168/#169/#175 and true automatic scheduling remain open. No real EmployeeSave upgrade or automatic schedule claims.
- No SQLite schema/DDL/Native/CIM/Pipe runs. Keep `migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`, Descriptor NOT GENERATED, S3-A NOT RUN.
