# S2 FreshOfflineLab — pre-code compliance and implementation plan

## Authority and baseline

Owner [S2 approval](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7449354430)
accepts S1-D1–D5 and only the unchanged-schema, constructor-owned synthetic slice.
Fetched main: `d66f82a665bacd9361b4b39c9d4eece706f2112a`, human-merged193;
design authority: `c1ce610c193eb35f1d6d1018e2195178ac181ebf`.
Branch: `codex/issue-169-s2-fresh-offline-maintenance`.
Original checkout's README, Chinese README and local design directory are preserved.
Inspection: December6 UTC. Public repository; sanitized source/tests/Markdown only.

## Design Compliance Checklist

- [x] Read AGENTS and DEV-DESIGN-CHECKLIST; current plan/delivery/architecture/data/
  demo/decision sources; reviewed S1 maintenance sections1–8, separate Employee
  boundary, M01–M18 gate; C0/C1 implementation and historical acceptance.
- [x] Live owner grant checked, not inferred from historical Proposed wording.
  PR193 is merged; its CI312 succeeded. Main CI313 initially in progress.
  CI309 cancellation and CI297 uncertainty remain independent, unclassified.
- [x] Current C1 holds an actual entered context/lease/BEGIN IMMEDIATE; public
  C0 capture currently releases on return. A typed private adapter is required.
- [x] No UI changes: no relevant DOCX figure is implemented/reinterpreted.
  No Tauri/WebView, HTTP route, Employee or DDL work.
- [x] Exact frozen schema21, FK ON and complete typed logical digest, including
  sequence/history/receipts and external Weekend Consent dependencies retained.
- [x] Source revision/checkout time/hash ledger retained locally. Historical
  acceptance is a compatibility reference, never this implementation's PASS.
- [ ] Actual packaged SQLite version/source/module/build and WAL safety reviewed.
  Local Python3.13.7 currently loads SQLite3.50.4; this is not a measurement of
  today's CI artifact. Stop affected qualification if runtime safety unresolved.
- [ ] Product, packaged/native, failure/reopen, privacy/diff and current-head CI.

| Requirement | Existing / change | Cases |
| --- | --- | --- |
| Fresh constructor provenance | C0 exclusive root constructor; add sealed physical identity/fixture/build/registration chain; no adoption | M01–M03 |
| Continuous held capture | Private reuse with real C1 object, owner thread, absolute deadline, exact lease/connection/file identity; no nested capture | M04,M09,M15 |
| Writer exclusion / WAL | Count source reader and constructor keeper; fixed owned contenders, actual errors; no DML during maintenance | M05–M08 |
| Unknown inventory | Strict finite root/session records, external states retained, no guessed cleanup | M10–M11 |
| Closed worker lifecycle | Fixed inherited control channel; launcher retains exact process handle and records observed exit only after wait | M12–M14 |
| Compatibility and safety | No migration, public contract change, new dependencies or workflow; independent sealed backup verification | M16–M18 |

## Implementation Plan

1. Minimum C1 private binding: capture actual lease, process/thread and pinned
   DB identity on entry; assert live reservation/FK/deadline before each phase.
   Invalidate on resource loss/exit. Existing negative inspector remains unchanged.
2. Share C0's existing bounded snapshot primitive with a private held-session
   adapter. Same reservation from before source checks through independent
   Verify/final source digest; minimum existing/session deadlines. No exported permit.
3. One fixed offline worker module, early sidecar dispatch. Only task constructor/
   inherited channel, strict bounded messages and fixed Inspect/CaptureSafetyPoint/
   Verify/Cancel/Close; no SQL/path/process/DDL/HTTP commands. Errors never fall back
   to ordinary bootstrap. Constructor initializes21 only in an exclusively new root.
4. Dedicated launcher/fixture/tests: hold creation provenance and worker handle,
   registration/start/observed-exit exclusive sync/readback, same original request
   across read-only reopens, no automatic capture/restore/cleanup/replay. The finite
   lab is not an adversarial same-user or arbitrary-old-client security boundary.
5. New source tests plus existing C0/C1/v1/default/sidecar regressions. Matching
   current-head artifact, native fixed tests, runtime DLL/source/build hashes.
   Compound M cases remain NOT RUN/BLOCKED unless every required subcase executed.
6. Strict UTF-8/links/format/locked restores/staged privacy/diff; Draft PR and169
   update. If runtime/packaging or whitelist prevents qualification, stop that
   expansion, preserve evidence, report exact BLOCKED items rather than weaken it.

Source touch set: compatibility.py, maintenance_attestation.py, sidecar.py,
one offline_lab.py; dedicated synthetic tests/launcher and these S2 documents.
No migrations/new Schema/FK-OFF, production bootstrap/IPC/UDF, C0 public
semantics, C1 positive proof,153 changes, business APIs/stores, dependencies,
workflows, build configuration or host changes. Any need for those stops scope.

## Evidence and stop rules

### Pre-implementation stop: measured unpatched Runtime

CI312's exact artifact was downloaded with independently matching archive SHA,
not installed. Its NSIS build and embedded sidecar build both identify the CI
merge tree5ab81c2c947054e49283ba15dcf75fcebf5c60af, not main. The extracted
sqlite3.dll reports3.50.4.0, SHA256
EF18D4493FAF4C0D0674FE472DC8EEC246F4DD22043D851997A3E3E5C868E9B5.
Local Python also actually loads3.50.4. These observations are not a new S2
packaged/native qualification and do not demonstrate database corruption.

The [official WAL-reset guidance](https://www.sqlite.org/wal.html#walreset)
lists3.51.3+ and backports3.44.6/3.50.7 as repaired. A no-DML held interval is
different from the documented overlapping write/checkpoint trigger, but it is
not permission to accept an unpatched runtime for the entire constructor,
contention/crash/reopen matrix. No such exception is approved here.

**Stop the affected implementation before adding held capture or worker control
commands.** Deliver a fixed, opt-in, read-only runtime preflight using the
existing sidecar packager, dedicated policy/entrypoint tests and a matched
package measurement. It opens only an in-memory SQLite database, enumerates
the already-loaded module, hashes exact executable/extension/DLL/build identity,
and reports the unmet runtime gate. No Profile/root/SQL/path input is accepted.
This is the first preflight component, not a completed FreshOfflineLab or a
qualified held session. compatibility.py and maintenance_attestation.py remain
unchanged. Any future patched-runtime/toolchain change requires separate owner
approval; no dependency/workflow/runtime/host modification is made now.

The preflight may recognize an officially patched version but can never emit
LabEvidenceHeld, Verified Quiescent or migration/preparation permission. A
source-only measurement is distinguished from a frozen packaged sidecar.
All unexecuted M01–M17 remain NOT RUN; M18 is BLOCKED until its runtime safety
condition can be met, with the actual identity evidence recorded separately.

Thirty-second live session budget remains absolute, no per-command reset.
SafetyPoint success is not fresh authority after close; ClosedObserved is past
exit evidence only. Unknown original records and uncertain backup material stay.
No probe retries/timeout increases to manufacture PASS. Preserve all development
failures in local evidence; report automated/native/GUI/installation separately.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
Only a future live `LabEvidenceHeld` within this finite fresh fixture can exist.
A04 FAIL; B19/B22 BLOCKED; used-profile maintenance/full C2-B/S3/PR A/175 remain
unapproved.153 R13/R14/R19 NOT RUN; offline installation/upgrade/restart BLOCKED.
No customer data,130D10, automatic merge/Issue closure/Release.
