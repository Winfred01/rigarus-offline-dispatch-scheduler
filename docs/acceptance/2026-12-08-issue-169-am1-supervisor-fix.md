# A-M1-Supervisor-Fix — actual pure-test acceptance

**Ready for revised source/build review. Native execution NOT RUN.**
This fixes a test-launcher supervision gap, not S3 Worker/SQLite behavior.
[Pre-code compliance and implementation](../design/2026-12-08-issue-169-am1-supervisor-fix.md).

## Authority, baseline and identities

Current owner chat explicitly approves minimal launcher/observation changes and
pure tests only. It does not authorize a native Child, Lab, Guard, Construct,
backup, DDL, rebuild or migration. No owner signature is fabricated on GitHub.
Fresh main `1e0f6ee062657678865edc4757d5b1a7415a0b8f`; PR209–212 human-merged;
no open PR or visible duplicate active task at start. Independent branch
`codex/issue-169-am1-supervisor-fix`, root user edits preserved.

Pre-code plan commit `22350bc`. **Actually tested code commit:**
`79065b3b51896d0fc7c33defb80fdc4ec47239df`. Later changes are acceptance Markdown
only; actual file bytes were checked against committed blobs.

| File | SHA256 |
| --- | --- |
| Revised tests/offline_lab_migration_launcher.py | `a42f301192a1ee76616d88db9f84606d23f9b84fd3c0bb9e6c7910532ed1f1a6` |
| New tests/test_offline_lab_migration_supervisor.py | `b0ecad86c1b672b4f57a08b7edf5f57130e0d3208baa38b5f2a61d428e6b5754` |
| Unchanged product offline_lab_migration.py | `68f03ca21c829e330e3661b446fce855573a1f262cea04a570d46d8b930d8fdb` |

## What changed

`rehearse()` retains the original exclusive single-rehearsal Guard **before**
internal R0 verification, original UUID generation/binding, fixed image/argument,
controlled environment and package/HEAD checks. One `_supervise()` encompasses
Popen itself, immediate returned-object/handle capture, held-handle native image/
PID/creation observation, original creation-time cross-query, request construction,
one input-bearing communicate and all cleanup. `_strict_result()` retains the
existing outcome/request/digest/commit_count/false-flags and64KiB assertions.
`sha`, `commit`, `prepare` ASTs are unchanged from main.

Only the exact Popen object and its original retained handle may be controlled.
The reviewed test-only `Native` observer is reused; no new arbitrary PID/native
control API or process scan is introduced. Closed/replaced handle, contradictory
PID/creation or unknown native state refuses control. Unresolved objects remain
retained, not converted into a successful exit/cleanup assertion.

The primary transport call still has40s. Cleanup has **one shared8s deadline**
for bounded wait, output-only collection and launcher-reader joins, not8s per
step. A cleanup communicate has **no input** and happens only after verified
exit: it cannot resend a partial request. Inspected Python3.13.7 Windows
`_communicate` uses the passed input, not a replay of saved request bytes. This
is source evidence, not a claim that real Pipe/child behavior passed.

Streams are not closed beneath live/unknown readers, and stdin is not flushed
into a possibly live Worker. Process handle is closed only after same-generation
native exit and bounded wait agree. `Close()` returning and `.closed is True`
are both required; an exception remains Unknown. All observations are distinct
from merely attempting cleanup. Unproven exit/close yields INCONCLUSIVE, not PASS.

`_Run.fail()` retains the original exception object and first stage; subsequent
stop/wait/join/close/evidence errors are separate stage/type entries. `_save_run()`
attempts exclusive raw output writes with flush/sync and sealed observation even
after Popen or early identity failure. Observation-save failure cannot turn the
run into success; available report remains attached to the original exception.
Post-run package verification now precedes the sealed observation, so its
failure is recorded instead of leaving a success-only terminal record.

PopenCreated means **a Popen object was returned**, not an assumption about the
OS outcome of a constructor that raised. In that failure case the report uses
NoReturnedProcess/NotObserved and explicitly leaves internal creation Unknown;
it never searches for an unowned process to terminate.

## Observation fields and limits

Private record retains the original format and adds
`supervisor_format=rigarus-s3-supervisor-observation-v1`.

| Evidence | Fields / meaning |
| --- | --- |
| Creation | popen_attempted, popen_created, worker_pid, worker_created |
| Original request | original_request, request_id, request_constructed |
| Dispatch | request_sent false before any attempt, null/Unknown after an unacknowledged attempt, true only after the matching strict Worker result; request_delivery explains it |
| Communication | communicate_started/completed, drain_started/completed, timeout_observed |
| Stop and exit | controlled_stop_attempted, forced, wait_completed, exit_code, observed_process_exit |
| Collection | stdout_collection, stderr_collection, hashes when bytes actually exist; Partial is not Collected |
| Retirement | owned_stream_close_status, owned_handle_close_status, launcher_reader_threads, residual_owned_process_state, cleanup_state |
| Failure | first_failure_stage/type, secondary_failures; no raw exception text or handle values copied to structured fields |
| Missing evidence | unknown_observations always lists WorkerInternalThreadJoin, WorkerInternalCloseHandle, SQLiteWALSHM, LauncherOwnProcessExit |

Launcher reader join is **not** Worker internal-thread join. Successful Worker
exit is not a WAL/SHM observation, rollback proof or every internal CloseHandle
result. No Worker modification is included to fill these fields. A future
separately approved native acceptance must observe what is available and keep
the remainder Unknown; any additional Worker telemetry needs its own review.

Output collection retains the existing post-collection64KiB check, not a new
streaming allocation cap. Native/kernel operations, process termination, stream
retirement and actual elapsed time remain unqualified. These pure tests do not
establish production/native safety or qualify real application Profiles.

## Executed tests and checks

Existing reviewed Python3.13.7 environment reused; no restore/install/Runtime or
lock changes. Only explicitly selected modules/methods executed, with real
`sqlite3.connect` and `subprocess.Popen` denied before importing them. Test-local
factories replace the latter only with Fake Popen; Native/Clock/lab filesystem
and Guard/Request data are all Fake/in-memory. No complete discover command.

| Selection | Actual result |
| --- | --- |
| New test_offline_lab_migration_supervisor | **49 PASS /0 FAIL** |
| Existing DescriptorTests: original request, no arbitrary path/SQL/operation, malformed input, fixed23 plan, external dependencies, frozen registry21, source-runtime rejection | **7 PASS /0 FAIL** |
| Selected total on code79065b3 | **56 PASS /0 FAIL** |
| Ruff check / Ruff format --check (two changed Python files) | PASS |
| Python AST; UTF-8/LF; preserved sha/commit/prepare AST; product Worker hash | PASS |
| Historical evidence hashes | **221/221 match** |
| Old isolated directory88 files / EXE / DLL / PYD | **88/88 unchanged**, canonical directory hash remains5d79f57a |
| Staged diff / repository privacy scan | PASS;775 indexed paths, no raw evidence/binaries staged |
| Final UTF-8/whitespace/private-path checks and Markdown links | PASS for all4 changed files;2 link targets verified |
| This PR's full CI, .NET/React/product/native/integration/build tests | **NOT RUN**, prohibited or unaffected; commits use[skip ci], no workflow edits |
| Native Child/Worker, SQLite connection, backup, DDL/Construct, new Lab/Profile/Request/Guard | **0 real executions/creations** |

The49 new cases cover all requested25 categories: normal/early Popen/create-time/
request/image faults; stdin/general/timeout communication; partial output and
input-free drain; nonzero/invalid/oversized/conflicting results; wait/stream/
handle/reader failures; original/secondary exceptions; missing/closed/replaced
handles, PID reuse/generation/query disagreement and unknown target refusal;
shared time budget and expiry; exclusive Guard/order; original request/one Popen/
one input; omitted observations stay Unknown; failed evidence sync/seal cannot
erase the original cause. Extra cases cover KeyboardInterrupt, early exit,
post-package failure, boolean exit code, Popen-capture failure and incomplete
observation without an exception.

Initial test-command interpreter path was incorrect, so that command did not
execute tests. Corrected only the tool invocation path. Subsequent selected
tests passed; no original product expectation/time budget changed and no native
experiment was used to debug the driver. Intermediate pure checks also passed;
the56 count is the final selection, not the sum of repeated runs.

[Main CI356](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/48084202870)
on1e0f6ee was independently read: completed SUCCESS, Python/.NET/Tauri all SUCCESS.
It predates this fix and is not evidence for its revised native path. No reruns
requested. CI337 FAIL/unclassified,344 CANCELLED,347 FAIL and353/354 historical
Pipe failures remain unchanged; unrelated Pipe work is not a Construct prerequisite.

## Old package compatibility and next approval

Old source `b1d2d94feaaa8a79058dbea3e9ee39f6fa56b05a`, old EXE
`c3aa5e5109c2a38591f28f5269d8a523ea5799c2096f921e9f3c2794b160daef`, old full88
directory `5d79f57a9569e53b8559dbdccf1dad58a8383ef1484478cfc034cc2143e7f1f5`
remain intact. No frozen source, old artifact/Guard or original record changed.

**Revised launcher is NOT approved to run with the old build stamp.** Existing
Git HEAD=embedded build commit check is unchanged. No overlay into the b1d2d94
worktree, stamp relabel or new explicit build-commit override is introduced.
After human source review, the smallest unchanged-contract route is a separately
approved matched isolated build at the final reviewed source, using the same
pinned3.54.1 archive/tooling; measure its actual files and freeze that launcher/
package identity, then seek a new independent GitHub owner one-shot Construct
decision. No build or native execution is performed now. A split launcher versus
Worker freeze would require a separately designed/approved contract, not a hidden
validator bypass in this fix.

No new product P0/P1 found in this bounded source review. The original supervisor
gap is repaired and covered at Mock level; actual Windows cleanup remains NOT RUN.
No descriptor is generated or frozen, no S3-A/S3-B or employee storage authority.
`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
Descriptor NOT GENERATED; S3-A NOT RUN; A04 FAIL; B19/B22 BLOCKED. Human review
pending; no merge, Issue closure, Release or downstream task dispatch.
