# Windows pipe cancellation contract repair — Design-First

## Baseline and scope

- Issue: #169; independent follow-up to #222.
- Base: current `main` at merge commit `d0c66fe55d1de9dd8458d0011f88474de268ad08`.
- Branch: `codex/issue-169-pipe-cancellation-contract`.
- Related PR #222 was freshly re-fetched and is **merged** at the time of this inspection; its earlier CI failure record remains preserved.
- Latest issue #169 comment and all issue comments were fetched. PR #222's latest comment records two identical Windows CI failures (runs 48521555432 and 48532607407), each with send cancel success/0, close cancel failure/1168, I/O error 995, thread exit, successful handle close, and complete observation.
- Read `AGENTS.md`, `docs/DEV-DESIGN-CHECKLIST.md`, `docs/00-PROJECT-PLAN.md`, `docs/09-DELIVERY-PLAYBOOK.md`, `docs/10-CLIENT-DECISIONS.md`, the LabOutput implementation, both affected tests, and the O1 design/acceptance records.
- UI is not applicable: this change affects only internal cancellation evidence and tests; no UI, persistence, schema, or business rule changes.

## Evidence and contract

The two CI observations establish that the existing native test's scalar assertion (`cancel_result == 0`) is inconsistent with the implementation and the existing fake-kernel test. They do **not** establish the exact timing of the Windows cancellation race or prove a production defect.

The existing contract is retained:

- `cancel_result` is the original scalar compatibility field holding the result of the latest attempted `CancelSynchronousIo` call. A failed later call remains a failure; error 1168 is never reclassified as success.
- Each attempted send/close cancellation retains its separate bounded record, including origin, whether the API call was attempted, API success, and raw error.
- I/O outcome, ticket completion/error, worker-thread exit, successful handle close, and observation completeness remain independent facts. None is inferred from `cancel_result`.
- Poisoned output remains non-retryable. Cancellation remains scoped to this LabOutput's already identity-checked output-thread handle. No API, timeout, call order, permission, retry, or exception behavior changes.

## Design compliance mapping

| Requirement | Existing source / evidence | Test or handling |
|---|---|---|
| Preserve first and later cancel API outcomes | `LabOutput._cancel` writes latest API result; bounded observation retains attempts | Pure cases cover 0→1168, failure→success, and two failures |
| Distinguish actual I/O and ticket state | Existing `io` and `ticket` records | Assert actual I/O error 995 and failed ticket independently |
| Distinguish thread/handle cleanup | Existing `thread_exited` and `cleanup` records | Assert thread exit and CloseHandle result independently |
| Preserve incomplete/lost observation signal | Existing `observation_lost` state | Pure lost/overflow cases; native test requires complete observation |
| Prevent retries and cross-thread effects | Existing poisoned-send admission and owner/handle checks | Pure tests assert no extra cancel/queue/IO and only owned handle is targeted |
| Keep work bounded and synthetic | Anonymous OS pipe in the existing native test; no Worker or database | At most 20 fixed full-pipe runs, retain every result |

## Implementation plan

1. Add deterministic pure FakeThread/FakeKernel tests before changing the native assertion. Cover reverse result order, both API failures, exact own-handle targeting, and independence of cancellation results from I/O/ticket/cleanup evidence. Run those tests against unchanged production behavior.
2. Correct only the native test contract. Replace the fixed scalar-zero assertion with assertions over the full attempt history and independent real I/O, ticket, thread, handle, poison/retry, and observation facts. Require `cancel_result` to match the latest attempted API record; do not allowlist 1168.
3. Leave `offline_lab.py` unchanged unless tests establish a production defect. Existing evidence currently supports a test-contract mismatch only.
4. Run the pure Mock suite; the full `test_offline_lab_output.py`; then up to 20 fixed synthetic full-pipe runs, recording every attempt. Run the complete Python backend regression, privacy scan, and exactly one standard Windows CI. Any repeat CI failure is retained and ends this task without rerunning.
5. Update the acceptance evidence and open one independent Draft PR relating to #169 and #222.

## Exclusions and risks

No real Approval HTTP, Collector ExecuteOnce, CIM, Worker/Sidecar, SQLite, DDL, Construct, migration, portable ZIP, release, or merge. No use of the prior one-query grant.

The 1168 error's precise race timing remains unknown. A passing bounded synthetic suite would establish only the tested contract and cleanup outcomes; it would not prove the cause of the earlier CI race.

`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`; Descriptor NOT GENERATED; S3-A NOT RUN.
