# C2-A A04 original-peer positive controls

## Decision

Subsequent separately authorized [single diagnostic image](2026-12-05-issue-169-c2a-diagnostic.md)
confirms the error is in the raw completed callback and proves the two free
Controller lifecycles. Strict A04 remains FAIL. The original-image limitations
and observations below are preserved, not retroactively changed.

**A04: FAIL against the unchanged strict HRESULT contract. Complete C2-A: NOT
READY. Error origin: INCONCLUSIVE; occupancy correlation is now observed.**

The identical original peer reports ControllerRejected/0x8000FFFF only against
the occupied reference A in both control rounds. On the released exact A UDF,
and on a separate fresh UDF while A is still alive, it reports the original
UnexpectedControllerSuccess state. This narrows the earlier generic startup
hypothesis; it does not identify the SDK's failing substage or permit a new
error whitelist. Expected denial remains0x8007139F.

## Identity and unchanged boundaries

Refetched main is f37379d4a459d1ea19e478c18642171b32825bcf; existing Draft
[PR185](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/185)
is open, unmerged. Resumed Design-First commit12567fb precedes the driver.
Original [qualification/failures](2026-12-04-issue-169-c2a-native.md) are retained.

Same native executable throughout: source
4343c5c8bf8a19f64e1ab8909a67eca8cf8e33dc, SHA-256
`9126a57413c00e4ac97d3a0c0f248aff627744b65c2153d81fcf236e43164b0e`.
Its embedded source, actual file hash and NotSigned status were rechecked. The
newer CI14 binary was not substituted. The entire standalone crate/config/lock
and product runtime remain byte-identical to the already native-tested source.
No production bootstrap/IPC/business API, database, schema or gate is changed.

Windows11 x64 build26200.9974,25H2, interactive session1, PowerShell7.6.9;
native owner reports WebView2 158.0.4370.45. The legacy registry ProductName still
reads Windows10 Pro; build/display/runtime readings are recorded separately.
Network was not disconnected. No compiler installation, host policy/ACL change,
unknown-process cleanup, original-store reuse or reboot occurred.

## Exact controls and original-record protection

The original run4 is never reopened or moved: its fixed a-contender result path
cannot be reused without disturbing original evidence. Instead each new control
round recreates the exact original owner/peer relationship in two new task-owned
Stores. Within each round the released-A control uses the **same physical A UDF**
as its occupied control, not a copy. Original run4's four protected evidence
hashes, and all403 files /9223949 bytes, match the pre-existing complete manifest
after both rounds. Historical manifest SHA-256 remains
`3a14090b7d90220c2122879f559c813d735cbbdb7a9bcd1e246ddaf0dcbfe1b6`.
This is a browser-fixture preservation check, not business SQLite verification.

The bounded [driver](../../scripts/Test-C2APeerControls.ps1):

1. Verifies exact EXE/hash/source/closed gates and the original FAIL context;
   exclusively creates a new marked control root. No junction or Store copying.
2. Starts the existing a-first owner. Once native identity/Source is ready, runs
   the existing a-contender against occupied A once.
3. Keeps that same owner alive while a second invocation of that identical peer
   visits a different new empty UDF. Only the owned marker/UDF identity differs.
4. Requests the existing owner close, verifies normal browser exit PID/sender/
   retained-handle checks, then invokes that same peer on the released exact A.
5. Archives each newly generated fixed-name result by exclusive no-overwrite
   rename, verifying its SHA before/after. It never rewrites an old result.

Native45s phase and90s child limits unchanged. No input, extra Enter, retry,
sleep-based success, generic-error whitelist or production gate. Ten-ms polling
only samples own windows and checks bounded process/readiness deadlines.

## Actual native observations

Executed December5,2026 UTC (December4 local). Two rounds were retained: first
diagnostic driver, then the final driver with stronger result classification and
phase/profile validation. Both produce A04 FAIL. These are not two PASS attempts.

| Round/case | Start UTC | Worker PID / exit | HWND / native window thread | Result | Elapsed ms |
| --- | --- | --- | --- | --- | --- |
|01 occupied A |01:35:28.6015881 |53384 /0 |0x820454 /54280 |ControllerRejected,0x8000FFFF |105.8392 |
|01 other free, A alive |01:35:28.7560483 |39148 /2 |0x830454 /35720 |UnexpectedControllerSuccess |342.7732 |
|01 released same A |01:35:29.5244161 |48964 /2 |0x1CE062E /23524 |UnexpectedControllerSuccess |370.9254 |
|02 occupied A |01:37:57.6995264 |28112 /0 |0x188063E /26516 |ControllerRejected,0x8000FFFF |102.6568 |
|02 other free, A alive |01:37:57.8530431 |41532 /2 |0x189063E /28564 |UnexpectedControllerSuccess |417.7334 |
|02 released same A |01:37:58.6635914 |51492 /2 |0x1D1062E /4656 |UnexpectedControllerSuccess |318.0061 |

Each sampled peer window is the owned hidden Win32 Static window named C2-A Owned
Synthetic Contender. HWND/PID/thread came from read-only EnumWindows and
GetWindowThreadProcessId, not an assumed process main-window value. Full paths,
all timestamps and console-window titles remain in local evidence only.

Both owners exited0. Round01 browser21936 exited with native callback PID21936;
round02 browser23064 exited with native callback PID23064. Both: kind0 Normal,
sender match, retained handle signalled, injected environment match, exact native
Default path, and local Source http://tauri.localhost/. Other-UDF peer finished
before owner release, and released-A peer started after verified owner release.
The driver and independent Python reread verify these ordering/identity facts.

All six peer stderr files are empty. Every saved result hashes identically to
its archived bytes. Both control summaries report owned worker residuals0;
post-run matching probe EXE processes0. No claim of all-browser residuals0: the
original peer does not expose browser lifetime evidence. No unknown process was
killed. Driver exit0 means controls were recorded, **not** A04/full C2-A PASS.

### What the original EXE can and cannot observe

| Field | Actual evidence / limitation |
| --- | --- |
| COM | Exact source calls CoInitializeEx(COINIT_APARTMENTTHREADED) and checks success before environment/controller. Reaching these results source-infers success; actual COM success HRESULT/apartment query NOT OBSERVED |
| Environment Options | Same locked original default Options object, exclusive-UDF setter/getter true required in source before environment creation. No overridden flags or options; no independent serialized native-options dump |
| UDF | Requested canonical physical path recorded locally; same-A paths exactly equal, other path different. Owner independently queried actual native UDF/Profile; peer does not query Environment7.UserDataFolder |
| Failure stage | Environment returned and owned HWND created, then ControllerRejected. Original EXE merges synchronous call and completed-callback errors: which returned0x8000FFFF is NOT OBSERVED |
| Free controls | Original success-status branch observed; exact successful HRESULT is not emitted. Do not substitute S_OK or report worker exit0: actual worker exit is2 |
| Controller object | Original peer maps both Ok(Some(controller)) and Ok(None) to UnexpectedControllerSuccess. Non-null controller identity NOT VERIFIED; no claim that its Close ran based only on this state |
| Peer Browser PID / exit | Not emitted; no peer BrowserProcessExited handler registered. NOT OBSERVED, not inherited from the owner's callback |

The final driver's classifier explicitly refuses A04 PASS on an expected occupied
denial if the positive controls lack independent non-null controller evidence.
It never synthesizes such proof for this old executable. The current observed
generic denial still yields strict FAIL, with or without that extra safeguard.

## Attribution and contract review

- **Observed:** the same peer path reaches success-status for both free controls,
  and fails with0x8000FFFF when reference A is alive, repeated on new Stores.
- **Inference:** a universal peer bootstrap/HWND/STA failure is less consistent
  with these controls. There is occupancy-related correlation. This is not proof
  of which process/SDK layer returns the error, a particular ACL cause, or a
  fully functional non-null peer controller.
- Microsoft's [Environment reference](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environment?view=webview2-1.0.4191.47)
  distinguishes ERROR_INVALID_STATE for incompatible shared environment options
  and describes E_UNEXPECTED as possible when runtime lacks UDF permissions.
  [Options2](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environmentoptions2)
  defines exclusive access. These references do not diagnose this host or justify
  treating its generic code as the strict expected denial. No policy/ACL/flag was
  changed to test that hypothesis; no retry advice was used to hide the failure.

No Foreman/Employee/product defect is established. Root cause at the SDK/callback
boundary remains **Unconfirmed**. Further exact call-return/callback HRESULT,
non-null controller/PID and peer browser-exit instrumentation would require a
separately traceable C2-A diagnostic EXE; it cannot be recovered from the frozen
binary's output. No such new runtime or architecture is implemented here.

## Regression, evidence and gates

- **9 new classification regression checks PASS**, separately from framework
  test counts. Wrong generic denial, free failure, missing result, wrong exit
  and success-status without non-null proof cannot become qualification PASS.
- Frozen registry/config/false-gate source checks PASS; Windows PowerShell5.1
  AST parsing PASS. Actual native driver ran under PowerShell7.6.9;5.1 execution
  remains unqualified, with no policy bypass.
- [CI279](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47446977836)
  **3/3 SUCCESS** and [Standalone14](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47446977504)
  **SUCCESS** verified at prior HEAD3897438. Existing1205 framework tests and23
  sidecar repeats are prior-HEAD evidence, not newly multiplied test results.
  New follow-up HEAD checks are linked in PR185 independently. No old CI is
  relabelled as new-HEAD PASS. The separate C2-A workflow adds only the nine-check
  self-test; existing product CI and scheduled automations are unchanged.
- Executed round01 driver SHA-256
  `142b6f62aef2988f539946832673fc321250f3a9fb227ebda8741f6180b139e6`;
  final round02 driver SHA-256
  `ff79990440faab957930935eae80bcda108e24cc47fa21ab134cdf85dd1c0100`.
  Raw timeline/results/Store files, driver snapshot and original-hash manifests
  stay local under sanitized locators c2a-peer-controls-01 and02. None are uploaded.
- Business SQLite logical digest/integrity/FK **N/A**, no business DB opened.
  NSIS, installed application GUI, offline installation/upgrade/restart NOT RUN /
  BLOCKED as previously recorded;153 R13/R14/R19 unchanged NOT RUN.

**Do not recommend complete C2-A qualification.** Partial observations may be
reviewed independently. preparation_allowed=false, migration_allowed=false and
Verified Quiescent=false remain unconditional. No C2-B, three-table migration,
PR A,175, production permissions, customer UAT or Release approval. Protected130D10
and existing customer Stores/data were not accessed. No merge or Issue closure.
