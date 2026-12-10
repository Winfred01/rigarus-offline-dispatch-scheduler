# Windows pipe cancellation contract repair — Acceptance

## Scope and source identity

- Issue #169; independent PR related to #169 and #222.
- Base `main`: `d0c66fe55d1de9dd8458d0011f88474de268ad08`; branch `codex/issue-169-pipe-cancellation-contract`.
- #222 was merged at `d0c66fe55d1de9dd8458d0011f88474de268ad08`. Its latest recorded comment preserves the two earlier Windows CI failures. No changes were added to #222.
- Production `offline_lab.py` is unchanged from main blob `a14e3f176f4a405c1b5931af030e887ace0dd868`.
- Changed code files: `test_lab_output_observation.py` and `test_offline_lab_output.py`. The only other change is this acceptance record; the Design-First record is in the linked design file.
- Local isolated harness used CPython 3.13.7 on Windows (`os.name=nt`). The repository checkout was not present in the permitted local writable area; exact source/test files were fetched from the pinned GitHub main and exercised in an isolated temp harness. Import-only unrelated package modules were stubbed; no Worker, Sidecar or database was started.

## Contract correction

This is a **test-contract correction**, not a production-code repair. The scalar `cancel_result` retains the last attempted `CancelSynchronousIo` result. Error 1168 remains a failed API result. The native test now checks the send/close attempt history and the independent I/O, ticket, thread exit, handle release, poisoned state, retry refusal, and observation completeness. It asserts that the scalar matches the latest attempted API record rather than accepting a status list or requiring 0.

No production cancellation calls, error handling, timeout, object identity, exception, retry, or resource behavior changed.

## Regression-first evidence

| Step | Result |
|---|---|
| Existing pure FakeKernel/FakeThread suite before additions | 14 PASS / 0 FAIL |
| Four added deterministic cases against unchanged production source | 18 PASS / 0 FAIL |
| Authoring-only first run of one new test | 17 PASS / 1 FAIL because the test compared the whole cleanup mapping and rejected the existing `handle_close_error: null` field; assertion was narrowed to its contracted facts; no production edit followed |
| Corrected complete pure observation suite | 18 PASS / 0 FAIL |
| Old native assertion before contract change | One local run PASS; the historical CI failures were not reproduced in that run |
| Complete `test_offline_lab_output.py` after contract change | 6 PASS / 0 FAIL |
| Bounded full-pipe repetitions | 18/18 PASS; each iteration emitted both cancellation-attempt records, I/O/ticket outcomes, thread/handle cleanup and observation-loss state |

The 18 emitted repetition records include three instances of send cancellation success/error 0 followed by close cancellation failure/error 1168. In each, actual I/O returned 995, the ticket failed with 995, the thread exited, handle close succeeded, observation was complete, output remained poisoned, and retry was refused. The remaining 15 records show successful send cancellation/error 0 and a close record with `attempted=false`; the scalar remained 0. This confirms why a fixed scalar-zero assertion was not stable, while full safety-state assertions passed. No result was filtered or discarded.

There were two additional preliminary one-off native test invocations (the pre-change method and the corrected full test module); both passed, but only their test assertions were retained, not a per-call observation dump. They are not counted in the 18-record fixed repetition set. The requested fixed repetition budget is therefore satisfied: exactly 18 instrumented repetitions, below the 20 maximum.

The first added test run's single failure was in test expectation shape, not source behavior. No production RED/GREEN claim is made. The original 2 CI failures remain visible in the [#222 conversation](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/222#issuecomment-7584339110) and are not reclassified as solved root cause.

## Remaining verification

- Full backend regression (1,375 tests): **pending the single standard Windows CI run for this Draft PR**. Local full-suite execution was not available because this workspace is the project-planning checkout, not the repository checkout; no dependencies or tests were installed into it.
- Privacy scan: **PASS** for the changed paths. They contain only synthetic test payloads, API numeric status, and sanitized design/test facts; no credential, personal data, machine-specific path, network response or real customer data.
- Actual Windows Worker/Sidecar/database behavior: **NOT RUN** and outside scope.
- Latest CI for this PR: pending. The result, test count and workflow URL will be recorded on this PR once its single Windows CI run completes. Do not retry the run if it fails; preserve the failure and stop.

## Security and unresolved risk

No real Approval HTTP, Collector ExecuteOnce, CIM, Worker/Sidecar, SQLite, DDL, Construct, migration, ZIP, Release or merge was performed. No approval grant was reused.

Two local preliminary runs did not retain per-call cancellation records; the 18 fixed repetitions did retain every attempt. The precise timing behind Windows error 1168 remains unknown. The records show cleanup succeeded in the tested synthetic scenarios, not that every Windows schedule is race-free.

`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`; Descriptor NOT GENERATED; S3-A NOT RUN.
