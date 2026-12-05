# #169 C2-A standalone native capability qualification

## Scope and provenance

Owner authorizes C2-A only. Baseline main
`f37379d4a459d1ea19e478c18642171b32825bcf` is human merge184; its preceding
PR CI264 is3/3 SUCCESS. [Design-first contract](../design/2026-12-04-issue-169-c2a-native.md)
was committed as `24ac3b2` before standalone code. Work is isolated in
`codex/issue-169-c2a-native-qualification`, [Draft PR185](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/185).

No existing customer/business database, WebView Store or backup is used. The
test has no sidecar/business IPC and no migration implementation. Product source,
product Cargo/config, existing CI workflow and scheduled automations are unchanged.
Exactly two native Store/profile pairs are planned per qualification; unit-test
filesystem fixtures are separate temporary markers, not WebViews or databases.

## Retained engineering failures

| Run | Observed result | Disposition |
| --- | --- | --- |
| [Standalone1](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47433660766),1fac7a2 | Build failed: standalone tauri-build required a Windows icon; rustfmt differences also reported | Corrected standalone config to reference the existing repository icon; no new binary asset or product change |
| [Standalone2](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47434783601),fe50e1e | Build failed: private callback/options/pwstr module imports; associated unresolved callback inference | Replaced imports with crate-root public reexports after reading exact0.39.1 source |
| [Standalone3](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47435617563),825e88e | Build failed: four COM string arguments passed `&PCWSTR`, producing12 compiler diagnostics | Corrected to copied `PCWSTR` values per locked ABI; preserved string allocation lifetimes and applied CI rustfmt output |
| [Standalone4](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47436556808),e37feff | Compile/8 unit contracts/strict format/source identity PASS | Its native run1 failed below; CI is not native PASS |
| [Standalone5](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47437543867),0915111 | Build SUCCESS, superseded before native use | Not a native result |
| [Standalone6](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47437829398),6bfb4ab; [8](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47438608108),4545ba2; [9](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47438853385),c410f9e | Compile FAIL: bare Tauri WindowBuilder is unstable-only | No unstable feature enabled; peer changed to an owned Win32 HWND; owner remains stable Tauri WebviewWindow |
| [Standalone7](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47438094469),e3f3912 | Strict formatting FAIL before compile | Applied exact formatter artifact; no assertion change |
| [Standalone10](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47439708637),2a331ff | Build SUCCESS | Its native run2 failed below; retained independently |
| [Standalone11](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47440731880),535834a | Build SUCCESS, native diagnostics retain identical assertions | Native run3 identifies the default-profile name assumption below |
| [Standalone12](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47441926194),bdb7b25 | Strict formatting FAIL | Formatter-only correction committed as4343c5c, no assertion removed |
| [Baseline main CI265](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47431050028) | Python/.NET succeeded; existing Rust45 PASS/6 FAIL,123.95s. Daily-evidence, Draft Restore, replanning and saved-search Python contract children failed; multiple explicit45s timeouts | Cause Unconfirmed; no retry, budget/assertion or product change. This is not a native Store result |

Failed runs are preserved, not counted as runtime PASS or discarded. Corrected
code receives a new commit/build, not a rerun-until-green of an unchanged failure.
Raw CI logs/formatter archives stay only in ignored local evidence.

## Host conditions

Windows11 x64,25H2,build26200.9974; environment API reports10.0.26200.0.
Current process session1, authorized interactive host. No VM, reboot, host
compiler/component installation, policy or license change. CIM OS query was
unavailable; registry/environment version readings are recorded distinctly.
Network isolation is not an offline qualification.

PowerShell7 static lock/config checks PASS. Actual Windows PowerShell5.1
version5.1.26100.9818 parsed the new script successfully; direct script execution
was rejected by AuthorizationManager and was not bypassed. Parsing is not a
5.1 runtime harness PASS. No runtime qualification result is inferred from either.

Host preflight found no WEBVIEW2 environment overrides and no supported or legacy
WebView policy override branches before native execution. None was removed or
modified. The test never installs/uninstalls the product or runs an NSIS package.

## Retained native failures

| Run / source | Exact executable SHA-256 | Actual outcome |
| --- | --- | --- |
|1,e37feff | `f50cfb6cdbb80cb98e2b7714269aaa5a5cd0767f82e1c0d8d180ab87278d030a` | Controller2/owner2; stopped before ready with filesystem os error2. The probe asked for canonical UDF before creating its fresh directory; corrected only new-directory initialization. No contender or B lifecycle executed |
|2,2a331ff | `e8e91df94cdf4f0a79ecd20d74148acbd3e93c5983e0625716250b13d22b55ec` | Controller2/owner2,480ms; actual WebView load reached, native read refused with E_FAIL0x80004005. Two explicit identity checks map to this error; exact failed predicate was not yet observed. Diagnostic source preserves assertions and records actual values |
|3,535834a | `d409ed2fa32b3d76bfa32a691cdf063e186b8bb60b076034075f0362040c3f6b` | Controller2/owner2,586ms. Direct diagnostics: injected/native IUnknown identities equal; ProfilePath canonical and inside owned UDF; ProfileName empty. The probe's nonempty-name assumption caused rejection; no isolation success claimed |

All three results have migration/preparation false and Verified Quiescent false.
Matching probe executable processes were0 after each run. Browser exit events/
handles were not verified in these early failures; do not infer zero browser
residue. No unknown browser/process was killed or cleaned. Chromium class-unregister
error1412 occurred during run2 teardown; it is retained, not asserted as the cause.
All original roots, profiles, markers and result/log files remain local and intact.
Raw locators: ignored `c2a-native4/run1` and `c2a-native10/run2` evidence directories.
Run1 result SHA-256 `776a4aba0814c89faa85aab68aaa90c486d774ff3ff887b4b56b4cc1eb47f273`.

## Actual native results

Latest separately authorized [raw-HRESULT diagnostic evidence](2026-12-05-issue-169-c2a-diagnostic.md)
locates0x8000FFFF in the completed callback and verifies both free Controller
lifecycles. Strict A04 still FAIL; complete C2-A NOT READY. Original results and
binary identities below remain unchanged historical evidence.

**Follow-up:** the owner-authorized [A04 original-peer controls](2026-12-05-issue-169-c2a-a04-controls.md)
now record two new owned rounds, including released same-A and other free UDF.
Both show free success-status versus occupied0x8000FFFF. Strict A04 remains FAIL;
error substage/non-null peer identity remains unverified. The following original
run4 account is preserved as historical evidence, not overwritten by the controls.

**Overall C2-A qualification: FAIL / Needs Review.** Four qualifier attempts on
four recorded binaries all failed; no unchanged native retry was used to find
a green run. Three early failures are above. Run4 on corrected source4343c5c
reached a real second-process Controller rejection with **0x8000FFFF**, not
the strict expected0x8007139F. Its controller exit2, owner exit0, contender exit0,
elapsed7183ms. A worker exit0 means evidence was recorded, not qualification PASS.
The actual generic HRESULT is preserved; its cause remains **Unconfirmed**.

No generic-error whitelist, deadline increase or relaxed denial assertion was
introduced. A same-protocol free-UDF positive control is still NOT RUN; a Win32
peer startup/configuration failure has not been distinguished from exclusivity.
This is a critical evidence gap, not a confirmed dispatch-product defect.

The following **independent** lifecycle cases used the same exact4343c5c binary
and its task-created run4 fixture after the original owner had normally exited.
They do not retroactively change the failed parent outcome. The bounded driver
[Test-C2AIndependentCases.ps1](../../scripts/Test-C2AIndependentCases.ps1) requires
that exact failed synthetic context, immutable original evidence and closed gates;
it invokes existing child phases without modifying native assertions.

Tested source `4343c5c8bf8a19f64e1ab8909a67eca8cf8e33dc`;
EXE SHA-256 `9126a57413c00e4ac97d3a0c0f248aff627744b65c2153d81fcf236e43164b0e`.
Official CI artifact15899235101 archive SHA-256
`677540ad04460d1a65f9c70553024ee65f4ef6958f22a32ae98c174354f15342`
matched independent download; extracted EXE matched its checksum and embedded
commit. It is NotSigned. Sidecar/NSIS N/A for this standalone native test.

| Native phase | Worker exit | Browser PID / exit PID | Observed result |
| --- | --- | --- | --- |
| a-first, original run4 |0 |54384 /54384 | PASS: injected/native COM identity, UDF/exact Default path, Source, synthetic key and normal exit |
| a-contender, original run4 |0 | No controller obtained | ControllerRejected,0x8000FFFF; A04 not qualified |
| a-reopen, independent continuation |0 |2640 /2640 | PASS: old key equals A, exact identity/source and normal exit |
| b-first, while a-reopen alive |0 |8212 /8212 | PASS: different browser PID, old key null, own B value and normal exit |
| b-reopen |0 |37604 /37604 | PASS: old key equals B, exact identity/source and normal exit |

Native runtime158.0.4370.45, Source `http://tauri.localhost/`, origin
`http://tauri.localhost` in all four successful lifecycle observations. Every
observed exit has kind0 Normal, matching COM sender/PID and signalled retained
browser handle. Denied navigation and new-window callbacks were both observed;
source remained unchanged and one owner WebView remained. A's retained browser
handle was monitored against premature death while B ran. No human input used.

Synthetic A `356c9b04f091141ce3b28422ce634f7d`, B
`6744b0d484ffd4d29b34baaa2bc666a6`. Native ProfileName was empty; exact canonical
`UDF/EBWebView/Default` was verified. Locked wry only calls SetProfileName for
Some(name); Microsoft's [Profile reference](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2profile)
separates the name from the full directory path. This fixture correction does
not establish a customer policy or accept unknown paths. The ninth unit test
covers empty/default labels against exact paths and rejects other labels/stores.

Independent-driver exit0 and summary state
`IndependentCasesPassed_OverallQualificationFailed`; original qualifier remains
FAIL. Driver SHA-256 `e7d564268f816f9fc2eb2bc5dfb64d09e26a3a562a2d7e37652b470b5b619695`;
PowerShell7.6.9 execution, PowerShell5.1 parsing only. Strict Python reread also
validated actual boolean types, child statuses, profile values and closed gates.

Additional negative native checks on the same executable:

- Existing-root qualify returned2. Complete bounded fixture file digest unchanged:
  **403 files,9223949 bytes**, SHA-256
  `3a14090b7d90220c2122879f559c813d735cbbdb7a9bcd1e246ddaf0dcbfe1b6`.
- A separate new malformed-marker fixture returned2; its original bytes and only
  file remained, with no Store created. No unknown state was removed/replayed.
- Original run4 marker, qualifier FAIL, a-first and contender result hashes stayed
  unchanged across continuation. These are owned-browser-file checks, **not**
  SQLite business logical/integrity/FK checks; no business DB was opened.
- Matching probe EXE residuals0. The four recorded4343c5c browser handles signalled
  normal exit; earlier failed binaries' browser exit remains NOT VERIFIED. No
  global browser-zero-residue or arbitrary old-client exclusion is claimed.

All raw roots, stdout/stderr, manifests and original failure evidence stay local;
sanitized locator `c2a-native13/run4`. No database or raw log is uploaded.

| Case | Unit/source evidence | Native Windows | Limitation |
| --- | --- | --- | --- |
| A01 frozen registry parity/compile | PASS, exact registry parity/strict CI | PASS, identity/hash matched | Exact product registry versions/checksums retained |
| A02 fresh owned root/two pairs | PASS, ownership tests | PASS, run4 two pairs | Earlier failed roots retained, no customer-store adoption |
| A03 native Environment/UDF/Profile/Source | PASS, default-path regression | PASS, scoped to recorded lifecycles | Not SQLite lineage or every existing store |
| A04 same-UDF contender | PASS, generic-denial rejection unit | FAIL / Needs Review,0x8000FFFF | Follow-up free controls show success-status; exact error origin and non-null peer evidence unverified; original run4 preserved |
| A05 different-UDF concurrent process | Existing native protocol reused | PASS, independent continuation | A-reopen alive while B-first runs; not whole-parent PASS |
| A06 BrowserProcessExited/resource release | Native observer and retained handle | PASS, four recorded normal exits | Window close alone not counted; early failures unverified |
| A07 reopen identity/persistence | Exact original IDs/paths | PASS, A and B | No persisted Ready or maintenance authority |
| A08 navigation/new-window rejection | Deny handlers | PASS, both actual callbacks | No production/all-origin completeness claim |
| A09 invalid ownership/no overwrite | PASS, negative unit contracts | PASS, two native negative cases | Whole fixture unchanged on existing-root refusal |
| A10 no business writes/closed gates | Product source/IPC unchanged | PASS for gates; DB checks N/A | Not a business DB digest/integrity/FK pass |
| A11 exact build/host evidence | PASS, artifact/source checks | PASS, native4343c5c | Installed Rigarus GUI/manual qualification NOT RUN |
| A12 owned exits/residues | Exact child/handle ownership | PASS for recorded4343c5c lifecycles | Old failed browser lifetimes NOT VERIFIED, no unknown cleanup |

## Engineering regression and delivery checks

[Source CI278](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47442363383)
is **3/3 SUCCESS**:932 backend,178 frontend,51 product Rust,35 legacy.NET =1196
independent tests.23 packaged-sidecar repeats are separate. Locked dependency
restores, Ruff/Prettier/rustfmt, Release/NSIS build and repository/harness checks
passed in that workflow; no installer was executed by this task.
[Standalone13](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47442364643)
compiled exact locked source4343c5c with **9 new Rust tests PASS**. Total1205
independent tests, not multiplied by repeated CI runs/native phases. Its bounded
test event pump uses deprecated App::run_iteration (warning retained); it is not
a proposed production coordinator loop.

No product/runtime source change follows the tested executable: final additions
are the exercised independent-case driver and sanitized design/acceptance records.
Final HEAD checks are tracked separately in PR185, not inherited from278. Native
negative/continuation cases are reported independently of framework counts.

## Remaining C2-B and approval gates

Store qualification cannot establish a complete native request authority. Still
unapproved: durable intent before every writer dispatch, complete writer/job and
window/origin inventory, generation-fenced ingress freeze/drain, C0 lease handoff,
unclean-session durability, ambiguous master Create reconciliation and preservation
of original request IDs across crashes. Existing old clients/stores are not adopted.
Unknown/Pending/Mismatch remains blocking; no automatic replay/archive/cleanup.

Both `migration_allowed=false` and `preparation_allowed=false` are unconditional.
No Verified Quiescent producer, schema registration, rebuild, PR A or175 is enabled.
Complete C1/C2 acceptance, customer UAT and production approval are separate.
153 R13/R14/R19 remain NOT RUN; qualified offline install/upgrade/OS restart remain
BLOCKED. No access to protected130D10, recovery-protocol change, merge or Release.

Recommendation: **partial components ready for human review; complete C2-A
qualification NOT READY; Blocked for migration and C2-B.** Retain A04's failure.
The next minimal C2-A investigation is the identical raw peer on a known-free
same UDF and a different UDF, with exact HWND/thread/environment evidence, before
changing any HRESULT policy. Do not start a larger authority implementation or
request C2-B approval before independent C2-A review. No confirmed dispatch-product
P0/P1 was established; the unclassified native denial and historical CI265 cause
remain real engineering gaps, not permission to relax safety.
