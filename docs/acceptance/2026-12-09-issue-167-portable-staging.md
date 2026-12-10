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
