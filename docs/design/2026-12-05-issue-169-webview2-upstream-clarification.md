# WebView2 exclusive-UDF callback result — DRAFT / NOT SENT

**Owner review only. No Microsoft issue, email, upstream PR or diagnostic
attachment has been submitted.** This English text uses public source and
previously recorded synthetic observations. No native test was repeated to
prepare it. Paths below are anonymous illustrations, not recorded machine paths.

## Proposed title

ExclusiveUserDataFolderAccess=true: occupied UDF returns E_UNEXPECTED in
CreateCoreWebView2Controller completion; free-UDF controls succeed

## Summary

We are seeking Win32 contract clarification for WebView2 Runtime 158.0.4370.45.
On an occupied synthetic user-data folder, the Controller creation call returns
S_OK, then its completed callback is invoked once with 0x8000FFFF/E_UNEXPECTED
and a null Controller. The identical peer on a free second folder, or the first
folder after its Owner exits, returns S_OK at both boundaries, a non-null usable
Controller and matching normal browser-exit evidence.

Our strict expectation was 0x8007139F, HRESULT_FROM_WIN32(ERROR_INVALID_STATE),
based on the historical Win32 Options2 documentation. We have not reclassified
the generic error as successful exclusive ownership. Root cause is not established;
we make no SDK-defect, permission-defect or security-vulnerability claim.

## Recorded environment and public source

| Item | Recorded version / setting |
| --- | --- |
| OS |Windows 11 x64, 25H2, build 26200.9974, interactive desktop |
| Actual native WebView2 Runtime |158.0.4370.45 |
| tauri / tauri-runtime-wry |2.12.5 /2.12.3 |
| wry |0.57.2 |
| webview2-com / webview2-com-sys |0.39.1 /0.39.1 |
| windows-core |0.62.2 |
| Build toolchain |Rust 1.95.0; locked registry packages |
| Binding target-product constant |145.0.3800.47, from locked source; not a pin of the installed Runtime or a diagnosed cause |
| Environment |Explicit custom Environment; exclusive-UDF option set/checked true before creation; browserExecutableFolder null |
| Thread/window |STA initialization S_OK; owned Win32 Static HWND; HWND/creating/completed-callback thread and worker PID matched |
| Data |Only fresh synthetic browser Stores; no business database or customer content |

[Exact recorded diagnostic source 8624704](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/tree/8624704cad7c47fe96094b212605d2c99b055781/tests/Rigarus.NativeCapability)
and its Cargo.lock are public. The diagnostic separates raw synchronous HRESULT
from raw completed-callback HRESULT; it rejects a null Controller on a positive
control. This is a combined Tauri-owner/Win32-peer reproduction, **not** a newly
executed pure-C++ sample or a claim about every Runtime/OS configuration.

The Owner uses Tauri's public provided-Environment path and an inert local page.
The peer uses the base Win32 CreateCoreWebView2Controller API. Locked wry source
prefers Environment10.CreateCoreWebView2ControllerWithOptions if that interface
is available, with a base-method fallback. We did not instrument which Owner
branch executes; this is an unexcluded interoperability dimension, not a cause.
Within the three peer controls, the peer HWND/STA/options/API logic is identical.

## Source-based reproduction recipe — not executed for this draft

In an independently authorized disposable test environment:

1. Check out the exact public source commit above. Build the standalone crate
   using its locked dependencies and the stated toolchain. Rebuilt byte hashes
   need not match a different build environment; retain its own source/build ID.
2. Choose an owned new root, illustratively `C:\Synthetic\OwnedRun`, that does
   not already exist. The source's `diagnose <new-root>` coordinator creates
   Store-A/Store-B directories and ownership markers beneath it. Do not pass an
   existing application/customer Store or copy browser data into the fixture.
3. Start Owner-A with an explicit Environment on Store-A and exclusive access
   true. Confirm its native UDF/Environment/default profile and ready state.
4. While Owner-A remains alive, start one separate peer on that **same physical
   Store-A**. Record call-return HRESULT, whether the callback runs, its raw
   HRESULT, nullable Controller, HWND/thread and native Environment/UDF.
5. Keep Owner-A alive and invoke the identical peer on a different new free
   Store-B. Require a non-null Controller, obtain native Browser PID/environment,
   close it once, release references and observe the matching normal
   BrowserProcessExited callback and retained process-handle signal.
6. Close Owner-A normally and verify its matched exit callback/handle. Invoke the
   same peer again on the released exact Store-A and make the same positive
   lifecycle checks. No retry or repeated Controller request within a case.

The published source implements these three controls in one `diagnose` invocation.
This recipe is explanatory, not permission to run it or an execution result for
the illustrative path. No EXE, Store, raw log, crash dump or attachment is supplied.

## Observed versus expected

| Scenario | Call return | Completed callback | Controller | Native lifecycle |
| --- | --- | --- | --- | --- |
| Owner-A alive; peer on A |0x00000000 |Invoked once, 0x8000FFFF |null |No peer Controller/PID obtained; no peer exit proof claimed |
| Owner-A alive; peer on free B |0x00000000 |Invoked once, 0x00000000 |Non-null and usable |Browser-B PID equals exit PID; Normal, matching sender/thread, retained handle signalled |
| Owner-A exited; peer on A |0x00000000 |Invoked once, 0x00000000 |Non-null and usable |New browser PID equals exit PID; same checks passed |

Expected for occupied-A was 0x8007139F rejection. All three actual peer workers
exited 0, meaning observations were saved; the diagnostic coordinator exited 2
because that strict expectation failed. Actual process IDs, pointer values,
profile IDs, usernames and private paths are intentionally not included here.

## What the controls establish, and what they do not

- Recorded controls verify STA initialization, valid owned HWND/thread/PID,
  native UDF identity and an identical peer path. Both free controls prove usable
  non-null Controllers; earlier success-label-only ambiguity is removed.
- Raw call/callback capture rules out confusing synchronous S_OK with completed
  creation success, and preserves the actual callback error without remapping it.
- Normal free/Owner exit callbacks and retained handles were observed. Closing
  a window or merely failing to enumerate a browser was not used as exit proof.
- No WebView2 environment override was found in the recorded preflight; no ACL,
  Windows security policy or Runtime version was changed for the test.
- Effective Runtime/broker/sandbox access rights, internal contention handling,
  broader policy influences, framework Controller-options interoperability and
  other Runtime versions have **not** been causally excluded. Cargo locking does
  not lock the installed Runtime. The 145/158 distinction is not proof of a cause.
- No independent Runtime comparison or pure-C++ reproduction has been executed.
  We are asking for a supported interpretation before expanding investigation.

## Questions for the WebView2 team

1. For this Runtime, does cross-process contention with exclusive UDF access
   still guarantee ERROR_INVALID_STATE for this Controller creation path? Which
   synchronous/completed-callback boundary and API contract should be relied on?
2. Is E_UNEXPECTED a documented alternative **contention** result? If so, what
   normative reference and conditions distinguish it from unrelated startup failure?
3. Are there known constraints involving default Environment options, target-
   compatible version, process ownership, or an Owner using ControllerWithOptions
   while a peer uses the base Controller method? We are not assuming any causes.
4. Is there a supported native API to establish UDF ownership/exclusive access
   independently of attempting Controller creation? What is its exact guarantee
   against another app process opening the same folder after a check?
5. How should an application distinguish real UDF permission/access denial from
   ordinary Controller/browser startup failure without disabling protections or
   treating all generic errors as proof of exclusion?
6. What minimal sanitized information would help clarify this result, and is
   further Runtime-specific guidance available beyond the abridged reference?

## Official references and evidence limitations

- [Historical Win32 Options2](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environmentoptions2?view=webview2-1.0.1264.42)
  explicitly discusses cross-process Controller rejection under exclusive access.
- [Current-selected Win32 Environment](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environment?view=webview2-1.0.4314.35)
  distinguishes creation failure conditions, including possible UDF permission
  failure. That possibility has not been diagnosed on our test host.
- [Environment5 / BrowserProcessExited](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environment5)
  documents native shutdown notification and shared-UDF coordination.
- [Runtime distribution](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution)
  distinguishes serviced installed Runtime from Fixed Version distribution.

Some Win32 reference pages carry a maintenance/deprecation notice. Please clarify
the current normative guarantee; we do not infer a relaxed guarantee from an
omitted paragraph. Attachments: **none**. Status: **DRAFT / NOT SENT**. Further
disclosure, vendor contact or execution requires separate owner authorization.
