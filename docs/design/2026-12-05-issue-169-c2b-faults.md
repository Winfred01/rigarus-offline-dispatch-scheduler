# C2-B B08/B09/B11 bounded fault qualification — pre-code plan

## Design Compliance Checklist

Latest main fetched: `d109488d170c88e2e943f7cc0eccc39eee26035f`; PR188/189
human-merged. [Owner7444686344](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7444686344)
expressly authorizes this bounded test slice, conditional ordinary-permission B18
and documentation-only PR A dependency classification. Main CI299 is in progress
at this inspection; CI297's unclassified Project mock-harness failure is preserved.

Separate branch `codex/issue-169-c2b-b08-b09-b11-fault-qualification`.
Dirty root README/untracked documents and prior native binaries/logs remain
untouched. No customer/profile/Store or protected130D10/recovery scene is opened.

Read AGENTS/Design-First, current plan/playbook/architecture/model/acceptance/
decisions affected sections;169 authorization/175 dependency,188/189 contracts;
original C2-B design, implementation plan and layered report; actual Rust intent/
native CLI/transport, React editor/state, Python submit/receipt and launcher.
File revisions/UTC timestamps/digests retained locally. UI original figures N/A:
no UI, navigation, renderer or product UX change; no screenshot/GUI PASS planned.

| Requirement | Existing invariant | Planned bounded evidence |
| --- | --- | --- |
| B08 | Original intent/claim, no retry; exact receipt is authority | Abort actual owned h11 transport before forwarding any response headers, only after independent exact committed receipt read |
| B09 HTTP | Existing native HTTP60s unchanged | Pause the matching proof inside its actual read transaction; hold real response until native deadline, record timeout, then release and resolve original |
| B09 Busy | WAL writer usually does not block reader | WAL positive control; isolated DELETE-journal exclusive-lock test; record actual SQLITE_BUSY code/stage/duration, not assumed contention |
| B11 | Existing submit SQL context untouched | Test-only apply_request observer after actual row/history mutation with in_transaction=true, before receipt/commit; bounded checkpoint; owned handle/image-verified sidecar exit |
| B18 | No reparse escape | Ordinary PowerShell junction only between two new owned directories; refuse without reading target; no escalation/fallback/cleanup |
| Safety | Exact Profile/instance/request/payload, flags false | Fixed fault plan validated against existing C2-B scope; no general URL/SQL/fault API |

## Implementation Plan

1. Add a small **process-only synthetic fault module**, enabled only by explicit
   C2-B fault flag plus the existing exact fixture/Profile/instance gates and a
   fixed strict `c2b-fault-plan.json`. Fixed modes only: socket-loss,
   proof-timeout, busy-observe, transaction-pause. Exact original Create and
   fixture identity required; no HTTP control endpoint or arbitrary file path.
   Exclusive event/arm/release files under the new task root; sync/readback;
   no overwrite/deletion. A recorded fired checkpoint prevents re-injection
   after reopen; unknown/mismatched evidence refuses.
2. For B08, a test-only H11Protocol subclass attaches the actual owned transport
   abort callback to its request scope. The existing ASGI handler still executes
   the unchanged submit. Its response-start interceptor reads the immutable
   receipt through an independent read transaction, checks exact hash/result/
   request, syncs evidence, aborts transport and forwards no header/body.
   Actual Native EOF/error plus POST counter and database receipt must agree.
   Locked uvicorn h11 data_received/handle_events lifecycle was inspected; no
   normal-production networking logic or default protocol changes.
3. Test-process-only wrappers observe existing apply_request/receipt/prototype
   scope functions, gated by exact validated request context. They never modify
   submit/hash/receipt/schema or create business rows themselves.
   B11 observes actual connection.in_transaction and uncommitted row/history;
   waits at most20s for the owned harness to end that sidecar. If not interrupted,
   abort safely and mark the experiment inconclusive, never pretend success.
   B09 pauses at receipt lookup inside the existing read transaction, with a
   bounded75s fail-safe and explicit release. Observer wait75s is distinct from
   the unchanged native HTTP60s budget; no artificial Timeout exception.
4. Rust changes only forward the synthetic flag on the native-core path and
   emit bounded local diagnostic events for actual reqwest errors and transient
   native Unknown state. Existing transport destinations/authentication,
   timeouts/retries/claim/freeze/state transitions unchanged.
5. Add reproducible owned-process native fault harness under backend tests,
   reusing the existing synthetic fixture/full snapshot. Record exact EXE/
   sidecar/build, full requests/session/generation, actual server POST count,
   checkpoints, receipt/PayloadSha, files, both reopens and retained process
   handles. No process-name kill; verify exact executable image before exit.
   Add source/packaged sidecar contracts; short-client unit timing is labelled
   separately and cannot replace native60s timeout qualification.
6. Build matched Windows EXE/sidecar through existing authorized CI (no local
   Rust/MSVC install). Verify artifact/installer/payload hashes; extract only,
   never install. New fixtures per scenario. No WebView created; B19/B22 BLOCKED.
7. Publish a separate report with actual statuses, updated B01–B24 by layer,
   full logical differences/integrity/FK/history/sequences, retained historical
   FAIL and PR A dependencies A/B/C. Run applicable regressions/locked restores/
   formats/privacy/UTF-8/links. Draft PR and169 progress; human review only.

## Stop and interpretation rules

Implementation/qualification follow-through: ebf8e7b is the final runtime
correction. CI301 build125e3c6 is its matching test-merge (empty source-tree
diff, parents verified). Qualifier0006eca ran one corrected Windows group:
B08, known/unknown60s Timeout, WAL control, repeated real DELETE Busy, in-SQL
packaged sidecar exit and ordinary-token junction refusal all PASS.
See the [actual report and PR A dependency classification](../acceptance/2026-12-05-issue-169-c2b-faults.md).
The earlier source fixture errors and pre-fix native FAIL remain separate.
All claimed B01–B24 PASS entries are labelled by layer; B19/B22 GUI BLOCKED,
full C2-B/migration and all three authority flags remain unchanged.

B09 bounded hypothesis: two consecutive failed revalidations after a verified
commit must preserve that known server outcome on both calls. A source review
suggests the second failure might overwrite the known outcome when already
Blocked. First probe the current matching package on a new DELETE-journal root;
retain actual results. Only a reproduced failure permits the minimal coordinator
state-retention correction and its regression; do not change receipt semantics.

Confirmed on CI300 package/a17885a, owned repeat-Busy batch
94c9274e-6abd-46f4-81ae-bcf81509d437: first failure Blocked/Committed, second
Unknown/null. Actual SQLITE_BUSY5; POST1; database/files unchanged; later exact
resolve restores Committed. Minimal approved-scope fix: keep already-confirmed
server outcome and native Blocked on repeated failed proof. Cached historical
outcome on a reopened Unknown request must not become current confirmation.
Add a Rust regression and repeat actual Busy twice in the corrected native run.

Source-control fixture correction: Windows venv launcher PID and actual base
Python server PID can differ. Capture the server's checkpoint PID and verify
its exact image plus direct parent PID through a retained Windows handle before
termination; never infer ownership from its process name. The new Busy observer
uses8s to observe the unchanged SQLite5s timeout (native remains60s); the old5s
helper is untouched. Explicitly close test lock connections. Retain first-run
fixture failures separately from product faults and packaged-native evidence.

Stop for any need to change production startup/IPC/UDF, submit/hash/receipt
semantics, C0, Schema,153, all-writer coordination, original-request protection,
host policy/ACL/elevation, unknown data/process access or authoritative gates.
The explicit test-only flag/module is not a general maintenance or recovery API.

B08 passes only with independent committed receipt **before** actual socket
abort and actual native transport failure **before** any response. B09 Busy
passes only on observed SQLite lock error, not latency. B11 passes only with
observed open business transaction and bounded checkpoint before controlled
process exit; post-commit termination is not enough. Otherwise retain
NOT RUN/INCONCLUSIVE/BLOCKED. No retries merely to obtain PASS.

All future cases are NOT RUN until executed. `migration_allowed=false`,
`preparation_allowed=false`, `Verified Quiescent=false`. A04 FAIL/full C2-A
NOT READY; full C2-B, migration, PR A/175, customer UAT and installation retain
independent gates.153 R13/R14/R19 untouched. No automation change, merge, Issue
closure, Release, Runtime/host changes or vendor contact.
