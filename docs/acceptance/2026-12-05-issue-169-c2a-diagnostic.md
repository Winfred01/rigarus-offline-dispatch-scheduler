# C2-A A04 single-image raw-HRESULT diagnostic qualification

## Scope and retained history

Owner explicitly authorizes one diagnostic image and one three-case native set,
not an architecture or HRESULT-policy change. Main f37379d and Draft185 remain
separate from this qualification. [Design-first e201c93](../design/2026-12-05-issue-169-c2a-diagnostic.md)
precedes the diagnostic code. Original [native failures](2026-12-04-issue-169-c2a-native.md)
and [two original-peer control rounds](2026-12-05-issue-169-c2a-a04-controls.md)
remain valid historical records, not overwritten or upgraded to PASS.

Four historical EXEs independently match their recorded SHA-256. Before this
native set, complete original run4/controls01/controls02 file manifests were
captured locally (403/358/363 files). No existing Store is opened by the new probe.

## Build history and test boundary

- [Standalone16](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47464713437),
  source64dccc3: strict rustfmt failed on four formatting differences; compile
  and native execution skipped. Exact formatter-only correction b6547b4.
- [Standalone17](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47464831061),
  sourceb6547b4: formatting passed; compile failed with three E0599 errors because
  COM macro's internal WeakRefCount field shadowed the probe's count field.
  No runnable diagnostic image or native result. Renamed only the observation
  field to observed_calls at8624704; no changed protocol or qualification rule.
- Prior-HEAD [CI280](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47462971466)
  and [Standalone15](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47462971391)
  are SUCCESS; they do not qualify the new diagnostic source or native cases.

These engineering failures are retained. Only one successfully built diagnostic
image may be selected for the one native set. No unchanged rerun-until-green,
additional native round, timeout increase or generic-error whitelist is allowed.

## Selected image and actual execution

**A04 FAIL / complete C2-A NOT READY.** The0x8000FFFF is observed in the raw
Controller completed callback, not the synchronous API return. Both free cases
now prove non-null Controllers and matching normal browser exits. The reason the
runtime returns that callback code instead of strict0x8007139F remains Unconfirmed.

Exactly one diagnostic image and one native set were executed. No retry or
additional native round followed its FAIL. Candidate source
`8624704cad7c47fe96094b212605d2c99b055781`; Design-First e201c93.

| Identity | Actual value |
| --- | --- |
| EXE | rigarus-native-capability.exe,9133056 bytes,NotSigned |
| EXE SHA-256 | `64b59e15b26351daa6b04b5339f6056f3020457ee60a81272386a7fc07600f17` |
| CI artifact |15909940186 from [Standalone18](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47465491477), SUCCESS |
| Archive SHA-256 | `339cbde6bce8de689143148fe72ea8f8d20b5e9eb7c17b1cfbb7f9629dd85301` |
| Artifact members | Exactly EXE,identity.json,sha256.json; size/path/member/hash checks passed before execution |
| Host | Windows11 x64,25H2,26200.9974; interactive session1; native runtime158.0.4370.45 |
| Legacy registry name | Windows10 Pro; retained separately from actual build/display identity |
| Native set |2026-12-05 02:12:28.8808553–02:12:31.1504392 UTC;2269ms |
| Coordinator | PID35272,exit2; records qualification FAIL, not a timeout |
| Console / networking | Owned coordinator console hidden in session1; network not disconnected; no WEBVIEW2 overrides or host-setting changes |

Build identity was checked through CI head metadata, independent archive and EXE
hashes, embedded identity command and diagnostic report. The original4343c5c
image was not overwritten or relabelled. New Source/API behavior is distinct
from the older image's success-label-only observations.

## Three native cases — one invocation each

| Case | Worker PID / exit | Sync HRESULT | Callback / count | Callback HRESULT | Controller non-null | Browser PID / exit PID | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A occupied, Owner alive |49664 /0 |0x00000000 |Observed /1 |0x8000FFFF |false |N/A; no Controller/PID obtained |FAIL versus strict0x8007139F |
| Free B, same Owner alive |50948 /0 |0x00000000 |Observed /1 |0x00000000 |true |7576 /7576 |PASS positive control |
| Released exact A, Owner exited |23184 /0 |0x00000000 |Observed /1 |0x00000000 |true |46952 /46952 |PASS positive control |

Worker0 on the rejected attempt means a diagnostic observation was saved, not
denial qualification. The coordinator correctly returns2 even though all three
peer processes and the reference owner exited0. Its error field is null because
the planned set completed; the strict denial predicate is false.

| Case | HWND | COM / HWND / callback thread | Process-local Environment IUnknown | Native physical UDF |
| --- | --- | --- | --- | --- |
| Occupied A |0x17E068A |33832 /33832 /33832 |0x627C00004410 |Owned A |
| Free B |0x17F068A |51440 /51440 /51440 |0x5C2C00004410 |Owned B |
| Released A |0x25A0616 |44588 /44588 /44588 |0x3FEC00004410 |Same owned A |

All three CoInitializeEx results are actual0x00000000 with
COINIT_APARTMENTTHREADED. GetWindowThreadProcessId matches the measured current
thread and worker PID. Native Environment7.UserDataFolder matches the canonical
owned UDF; the original options setter/getter verifies exclusive access true
before creation. IUnknown values are **process-local** identities, not globally
comparable store IDs. Both positive core Environment identities match their own
injected Environment. Both exact native profiles are UDF/EBWebView/Default;
the native ProfileName remains the actually observed empty string.

Synthetic A4a4fa4cac00ce3fad44e0ab1bc1ca9a0 and B7be0bd83879b7e69a6c9436d6d1d7348
are fixture identifiers only, not SQLite profile lineage or maintenance authority.
Absolute paths remain local. Independent reread uses physical samefile identity
to avoid equating differing Windows extended-path string spellings incorrectly.

## Lifecycle and raw event evidence

Each trace is created exclusively and flushed. All cases record, in order:
COM initialization → before Controller → synchronous return → raw completed
callback → finished. Each positive case additionally records non-null Controller,
single Close and browser exit before finished. No HRESULT success/failure value
is inferred from a label or merged across the two boundaries.

Free-B browser7576 and released-A browser46952 each had a registered
BrowserProcessExited callback: matching PID and COM sender, kind0 Normal,
signalled retained process handle, exit-callback thread equal to its creating
thread. The core/controller references were released after one Close, before
waiting. The callback was registered before the Controller request, not after
shutdown. These are native callback observations, not process-name polling.

Reference Owner browser7572 also exited with callback PID7572, sender match,
kind0 Normal and signalled retained handle. Its native environment/default
profile/local Source checks passed. Coordinator checks keep it alive through
occupied-A/free-B, then verify normal release before invoking released-A.

The rejected attempt has **no non-null Controller or measured peer Browser PID**;
there is no matched peer browser-exit proof to claim. Do not borrow Owner7572's
lifecycle as that peer's evidence or infer that no transient browser activity
occurred. Its callback/null result and still-live reference owner are what was
observed. No unknown process was inspected, killed or cleaned.

Matching probe EXE residuals0. Only the three measured browser lifetimes above
are proven exited; no global-browser-zero claim. There was no UIA Normal/Hidden
product regression, NSIS install, OS reboot, offline VM or customer UAT in this
standalone test. Neither application installation nor customer UAT is performed.

## Independent preservation and engineering checks

- Independent UTF-8 reread cross-checks each per-case result against the parent
  report and raw JSONL call/callback events, exact phases/profiles, boolean gates,
  thread/window identities, physical UDFs/profiles and native lifecycle evidence.
  Initial post-reader attempts encountered the host default GBK decoding and
  Windows extended-path string representation; explicit UTF-8 and samefile checks
  corrected the reader, with **no native rerun or changed native assertion**.
- Original run4/controls01/controls02 retain every file hash/size/count:
  403/358/363 files respectively. All four original EXE hashes unchanged.
  Original run4 remains403 files/9223949 bytes. No prior FAIL record overwritten.
- Standalone18: **13 Rust tests PASS**, including4 new tests for exact HRESULT
  preservation, raw callback's success-code/null payload, strict denial and
  mandatory non-null/lifecycle proof.0failed/ignored. Existing9 PowerShell
  classification checks also PASS, separately counted. Frozen registry/format/
  source-diff checks passed; deprecated owner run_iteration warning retained.
- [Candidate Windows CI283](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47465491550)
  is tracked separately in PR185; prior280 is not reused as its conclusion.
  Product builds/regression do not substitute for this native result. Evidence-
  only final HEAD checks are also tracked independently in PR185.
- Raw EXE/ZIP, JSONL/stdout/stderr, all Stores, ownership/file manifests and
  execution/independent-verification records remain local. Sanitized evidence
  index c2a-diagnostic-01/run; no raw logs, private paths or Store content uploaded.

## D01–D06 and remaining qualification gap

| Case | Result | Evidence / limitation |
| --- | --- | --- |
| D01 raw call/callback separation |PASS observation |Sync0; occupied callback0x8000FFFF; callback actually invoked once |
| D02 positive non-null Controller |PASS, two free cases |Native core/PID/Environment/exact profile; no Ok(None) acceptance |
| D03 positive lifecycle |PASS, two peers and reference Owner |Normal matched exit callback and retained handle; rejected peer N/A/unverified |
| D04 one image/one three-case set |PASS scope |All three executed once from exact8624704 image; no native retry |
| D05 strict denial / preservation |FAIL qualification; preservation PASS |Actual callback code differs from0x8007139F; all old evidence unchanged |
| D06 no authority/product changes |PASS boundary |No business DB/IPC/bootstrap/schema; all authority flags false |

Error **boundary** is now confirmed: asynchronous Controller completed callback.
Underlying runtime/SDK/broker/permission **cause** remains Unconfirmed. The data
do not prove an ACL defect, an application product defect or a generally accepted
alternative HRESULT. Missing qualification evidence is the contract-required
0x8007139F denial, plus an explained/reviewed disposition for this native behavior.
Further internal-runtime attribution would be a separate decision; no expanded
diagnostic, retry, new error whitelist or architecture implementation follows.

**Do not recommend complete C2-A qualification.** Partial observations can enter
human review. C2-B, migration and employee implementation remain unapproved.

## Invariants

Diagnostic code is standalone only. Existing product source/IPC/bootstrap,
SQLite Schema, Apply/Restore/Publish, existing CI and scheduled automations are
unchanged. windows-core0.62.2 is a direct test-root dependency already in the
product Cargo.lock; all registry versions/checksums stay identical. The raw COM
call uses the same generated Environment vtable slot and HWND/arguments; a raw
completed-handler preserves HRESULT before Result conversion. Ok(None) never
satisfies the positive classifier. Native45s and child90s budgets unchanged.

preparation_allowed=false, migration_allowed=false, Verified Quiescent=false
remain unconditional. No C2-B, PR A,175, migration, old-store adoption, unknown
request/process cleanup, protected130D10, Release, merge or Issue closure.
Business SQLite integrity/FK/logical digest N/A because no business DB is opened.
153 R13/R14/R19 NOT RUN; qualified offline install/upgrade/OS restart BLOCKED.
