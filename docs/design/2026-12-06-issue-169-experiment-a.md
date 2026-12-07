# Experiment A: one native Windows pipe diagnosis

## Design Compliance Checklist

[Owner7470043735](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7470043735)
explicitly grants **one** real owned full-pipe test, existing O1 code and minimal
test evidence capture. Base main2070ef6ba1dc6face4fdeb8c9d39d73b0b07dd38;
PR200/201/202 human-merged.339/341 SUCCESS,337 FAIL/unclassified;344 CANCELLED,
not SUCCESS. Neither old CI nor this grant authorizes B/migration/behavior repair.

Re-read AGENTS/Design-First;00 plan/09 delivery/02 architecture/03 model/05 acceptance/
10 decisions affected sections; O1 source/report and exact native test. Source
hash/revision/mtime/read-UTC ledger stays local. No UI change, DOCX/figures N/A.
Root owner edits and original15 records/192 bundle files stay unchanged.

| Precondition | Verified before code/run |
| --- | --- |
| OS /privilege | Windows11 Pro x64 build26200; effective Administrator=false; no elevation/config change |
| Product behavior | Main LabOutput/native-test bytes match human-reviewed201; no product edit planned |
| Ownership | Only one new disposable diagnostic process and its original test pipe/thread; no DB/Lab/worker/HTTP/WebView |
| Duplicate prevention | Fixed approval-specific workspace guard and child-start record, exclusive create/sync/readback; never reset/delete on error |
| Old failures |337 FAIL and344 CANCELLED remain; original S3 guard/package/request untouched |

## Implementation Plan — before driver changes

1. Add a test-only non-discovered native_pipe_a.py and pure fake tests. Commit
   driver and verify assertions/source before the only native invocation.
2. Run the **unchanged original** OutputTests.test_real_full_pipe_deadline_cancels_only_own_io_and_cannot_retry.
   Test-only subclass/proxies observe existing native calls and queue ticket;
   call each original API exactly once with identical args/results. Preserve
   ctypes' cached last-error across observation. No new cancel or native wait.
3. Record per-call entry/return boundaries, send/close origin, ticket snapshots,
   real WriteFile result, join/thread and CloseHandle. These are user-space API
   boundaries, not kernel tracing; overlapping intervals cannot prove OS order.
4. Keep original60000-byte unread payload,0.15s deadline,<1.5s assertion,0/995
   expectations, Poisoned/no-retry and1s join. Native test assertions unchanged.
   Preserve TestResult failures and collect final evidence even after failure.
   If retry assertion was skipped, only test its refusal once after confirming
   Poisoned+Closed; never permit a second native payload/write.
5. Single owned child under the existing8s exit ceiling; retain its Popen process
   handle. If it cannot exit, stop INCONCLUSIVE; any termination targets only
   that exact owned child, never a thread/unknown process. No repeat or fallback.
6. Pure tests/locked offline restore/format/static/privacy before invocation.
   Then invoke the fixed parent once, preserve guard/result/raw evidence locally,
   rehash original evidence, publish only sanitized result/Draft PR and169 update.

Only dedicated driver/tests/Markdown may change. No product module, existing
native test, SQLite/Schema/runtime/lock/workflow/production/host change; no build,
S3 constructor, database connection, migration, cleanup/replay, merge or Release.
Native PASS requires original assertions **and** actual IO/ticket/thread/handle
proof. An observed original failure stays FAIL; missing completion/cleanup proof
is INCONCLUSIVE. A successful new sample cannot retroactively classify337.

All three global gates false; A04 FAIL/B19-B22 BLOCKED, descriptor NOT GENERATED.
Experiment B/PR A/175/auto scheduling/ZIP remain unauthorized.
