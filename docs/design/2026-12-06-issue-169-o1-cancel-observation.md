# O1: bounded cancellation observations

## Design Compliance Checklist

[Owner7468433873](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7468433873)
explicitly approves O1 observation-only code and pure deterministic tests. Base:
main4ef376e3ad7804112836f918ec013e237e8a0c1c, human-merged199. PR200 remains
Draft; CI337 is 2 PASS/1 FAIL, not a harmless-flake conclusion. CI338 was running.

Re-read AGENTS/checklist;00 plan/09 delivery;02 architecture/03 model;05 acceptance/
10 decisions affected sections; S2 output-deadline evidence and current LabOutput/
output tests; S3 stopped-run evidence. Local source ledger records full revision,
SHA256, checkout mtime and read UTC. UI/DOCX N/A: no UI or interaction change.
Root owner edits and all original failed-run files/guards/packages are preserved.

| Requirement | Approved implementation / verification |
| --- | --- |
| Distinguish send/close cancellation | Bounded separate records, keep original last-result field unchanged |
| Observe actual IO and cleanup | Record existing WriteFile return/error, ticket outcome, normal loop exit, existing join/CloseHandle results; never infer delivery from cancellation |
| Behavior unchanged | Same calls/order, poison/retry checks, deadlines/exit budgets, exceptions and return values |
| Pure testing only | Fake kernel/thread/queue/clock; no pipe, process, DB, Lab, build or native call |
| Failed CI remains evidence | Do not modify original assertions/error expectations/time budgets; only attach bounded diagnostics to assertion messages |

## Implementation Plan — before source changes

Only modify LabOutput in offline_lab.py, add dedicated pure tests and, if useful,
add diagnostic messages to existing output assertions. Diagnostics are bounded
in-memory primitives, no payload/path/handle/PID/raw identity, IPC or file output.
Store cancellation attempts independently of IO completion and cleanup. Diagnostic
recording failures must not change admission or exception behavior. No new native
call for observation other than capturing the result of existing calls. Do not
turn1168 into success or preserve0 by changing original cancel_result semantics.

Tests cover first1168,0→1168, pre-IO active, completion racing cancel, ticket995,
unjoined close, handle-close failure, poisoned retry refusal and bounded/redacted
records. Capture original comparison/call sequence in assertions. Run only pure
new tests/format/static/privacy locally. Normal automatic CI is separate from
manual native qualification and may reproduce the unchanged CI337 assertion.

No C0/C1 public interface, cancellation architecture, Schema, runtime, dependency,
workflow, WebView, migration or business code change. No second construction.
All three global flags false; descriptor absent; A04 FAIL, B19/B22 BLOCKED,
full S3-A NOT RUN, S3-B/PR A/175/ZIP unapproved. One independent Draft PR only.
