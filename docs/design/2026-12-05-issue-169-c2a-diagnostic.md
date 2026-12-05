# C2-A A04 single diagnostic image and three controls

## Design Compliance Checklist

Owner explicitly authorizes one independent traceable diagnostic build and one
three-case native control set. Refetched main f37379d; existing Draft185 at
bae9a65 remains isolated from the dirty root worktree. Read current AGENTS880c79b,
checklistd3b9bea, plan/decisionsc592869, playbook/demo73f5813, architecturec98e6df,
datab20bd30, the C2-A design/audit and original/A04 acceptance records. These are
affected-section readings, not a new full UI audit. Original UI figures are not
applicable: no production UI or bootstrap change. Checkout mtimes are not authority.
Standalone15 SUCCESS; CI280 Python/Tauri are still running at this design check.

The old4343c5c image/results remain immutable. Its wrapper discards successful
HRESULT values and merges call/callback errors; Ok(None) is not positive proof.
Read exact checksum-verified webview2-com/sys0.39.1 archives: the generated
Environment vtable and completed-handler trait expose the actual HRESULT.

| Requirement | Proposed diagnostic-only change | Acceptance |
| --- | --- | --- |
| Raw call versus callback HRESULT | Invoke the same COM vtable slot with the same HWND/arguments; raw callback implementation retains HRESULT before Result conversion | D01 |
| Non-null success | Require actual Some(controller), native core/PID/environment and exact UDF identity | D02 |
| Lifecycle | Register existing Environment5 exit handler before Controller creation, retain exact browser handle, close once, release core/controller refs, match callback sender/PID/normal kind | D03 |
| Same image/three controls | Fixed diagnostic phases on two new owned Stores: occupied A, free B while A alive, released same A | D04 |
| Preserve failures/strict policy | Unique result/log names, original roots never reopened; expected0x8007139F unchanged; generic/null/missing evidence fails | D05 |
| Scope | No SQLite/sidecar/product bootstrap/IPC/schema/authority or host change | D06 |

## Implementation Plan — commit before diagnostic code

1. Add one diagnostic module inside the existing standalone crate, reachable only
   through explicit `diagnose <fresh-root>` and three fixed diagnostic child phases.
   Reuse exact fresh-root/marker/no-reparse, original Environment options, STA,
   Win32 Static HWND, bounded pump and child ownership. Original peer remains.
2. Use already locked windows-core0.62.2 as a direct root dependency solely for
   the public COM implementation macro; registry packages/versions/checksums do
   not change. Generated ABI is source-checked; no SDK/runtime upgrade.
3. Record actual CoInitializeEx HRESULT, thread/HWND ownership, native Environment
   IUnknown/UDF/runtime and exclusive-option check. A raw Controller API call and
   raw completed-handler retain separate HRESULT, callback count/thread, nullable
   Controller and browser data. Append create-new flushed trace events so a
   later failure cannot erase an earlier observed boundary.
4. Register exit before Controller request. For a non-null successful result,
   obtain core Browser PID/native Environment/profile, retain process handle,
   close once and observe normal matching exit within the existing45s budget.
   Rejected/no-controller cases have no proven owned browser lifecycle and must
   report NOT OBSERVED/N/A, never borrow the owner's exit callback.
5. Run all three controls once with the same new executable and new synthetic
   Stores. Keep reference owner alive through occupied/free-B controls; verify
   normal owner exit before released-A. No automatic native repeat, retry or
   altered time budget. If prerequisites fail, retain NOT RUN for dependent cases.
6. Unit-test raw result classification, null/missing/wrong callback and lifecycle
   rejection. Compile once in the existing authorized locked CI environment;
   no host toolchain installation. Check exact build/EXE hash before native use.
   A build failure is evidence, not permission to expand/retry native scope.
7. Reuse Draft185 and separate sanitized acceptance report. Record new-head CI
   independently; preserve historical FAIL and prior binary. If occupied error
   remains0x8000FFFF, A04 stays FAIL even when free lifecycles pass.

Both preparation/migration flags and Verified Quiescent remain false, including
a hypothetical strict diagnostic PASS. No C2-B/PR A/175, production gate, unknown
process cleanup, protected130D10, restore protocol, scheduled automation, merge,
Release, customer database or host-security change. This is not complete native
request authority, customer UAT, installation or disaster-recovery qualification.
