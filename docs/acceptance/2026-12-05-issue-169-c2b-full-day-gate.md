# C2-B single-operation design gate and future acceptance

## Current gate

**Ready with conditions** for owner review of an exact implementation contract.
**Implementation authorization NOT SATISFIED.** Main reviewed:
`bfd4349713872d2d9df0f9a53f6db7e5e697bc9f`; PR #187 merged; #169 Open.
Latest explicit [T4 record](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7434593456)
still blocks C2-B. No later release found in #169 comments or PR #187 reviews.
This task explicitly permits design without treating itself as implementation
approval. Design-First plan `e847b44` precedes the completed documents.

The [design](../design/2026-12-05-issue-169-c2b-full-day-intent.md) and
[approval sheet](../design/2026-12-05-issue-169-c2b-implementation-approval.md)
separate existing receipts, proposed native protections and unknown Store coverage.
No product code/schema/IPC/probe/workflow/lockfile changed; no live database,
WebView Store or protected recovery scene opened. Existing ordinary profiles
and the dirty root worktree are not modified.

## Actual source evidence, not newly executed behavior

| Reviewed path | Supported source conclusion | Remaining limitation |
| --- | --- | --- |
| day-editor-state.ts / day-editor.tsx | Original Create/Edit/Cancel retained before send; exact receipt matching; Pending/false flags; explicit same-ID Retry exists | Browser journal is not native authority; future prototype must not offer Retry-submit |
| main.rs / sidecar.rs | Authenticated serialized call to day-editor submit/receipt;60s request timeout | No native FullDayCreate intent/freeze; generic JSON response is not a strict bounded proof validator |
| day_editor_api.py / day_editor_store.py | Profile-checked GET; exact payload SHA and result in same SQL transaction; idempotence/different-payload conflict | GET omits PayloadSha; hash-bound read-only proof requires a reviewed extension |
| day_editor_migration.py | Existing immutable workspace/receipt tables and triggers | No new schema authorized/needed |
| draft_journal.rs | Native guard/create-new/sync patterns exist for Apply/Restore | Shape/namespace/retirement rules are not a FullDayCreate journal and must not be repurposed |
| compatibility.py / maintenance_attestation.py | C0/C1 strict partial guards and observations, false authority flags | No complete physical WebView/Store proof; no blanket external-file enumeration guarantee |

Existing `test_day_editor.py` contains transaction/receipt/idempotence/conflict/
rollback/typed-history tests. They were read, **not rerun** or counted as new
C2-B tests. A historical same-request replay test does not authorize prototype
replay. PR #182 partial C1, #183 design, #184 source audit, #185 partial native
FAIL, #186 disposition and #187 design remain distinct evidence classes.

## Future test prerequisites

- E1: explicit owner release of T4 for this one operation, exact code list,
  read-only proof API and linearization/file contract; separate product branch.
- E2: fresh test-created schema21 fixture/Profile and owned native instance;
  no actual customer/old pending/130D10. Source/EXE/sidecar hashes recorded.
- E3: actual implementation of durable registration and scoped dispatch gate;
  matching sidecar opt-in and read-only proof. No default production activation.
- E4: independently trustworthy paired WebView/Origin/Store identity for GUI
  claims. A04 remains FAIL; no simulated marker substitutes. If unavailable,
  native-core tests may proceed only under their approval; GUI stays BLOCKED.

All cases below are **future NOT RUN**, not failures reproduced this turn. Native
entries require E1–E3; GUI also E4. No prerequisite is granted by these documents.

| Case | Controlled setup / expected result | Required future evidence | Status |
| --- | --- | --- | --- |
| B01 | Persist original intent, sync/readback, then one dispatch; exact parameters retained | Rust file/transport contract + native timeline |NOT RUN |
| B02 | Open/write/flush/readback failure: POST count0; partial originals retained, Blocked | Rust controlled fault + native owned files |NOT RUN |
| B03 | Same original ID/body repeated at native entry: return existing state/proof, no second POST; backend idempotence unchanged | Rust/API + native transport count |NOT RUN |
| B04 | Same ID/different body or envelope: reject before dispatch; original byte content unchanged | Contract + file comparison |NOT RUN |
| B05 | Claim wins before FreezeRequested: one admitted attempt, actual outcome reconciled; no false Frozen while active | Barrier-controlled native race + SQLite receipt |NOT RUN |
| B06 | Freeze wins final admission: no claim/POST; request remains preserved | Barrier-controlled native race |NOT RUN |
| B07 | Command queued waiting sidecar slot when freeze latches: later slot acquisition cannot bypass latch | Rust slot/gate race + native count |NOT RUN |
| B08 | SQLite commits then response is lost: retain original, read-only matching receipt -> same committed record/history, no retry | API fault + real native restart + DB digest |NOT RUN |
| B09 | Receipt lookup busy/timeout/NotFound/malformed/hash mismatch: Unknown/Blocked, not Rejected/Committed | Python/Rust contract + controlled native fault |NOT RUN |
| B10 | Native interruption after intent/attempt/commit/before terminal flush: first reopen reconciles only; no replacement request | Native owned process interruption + original files/receipts |NOT RUN |
| B11 | Sidecar exits during transaction: Unknown until authoritative proof; no assumed rollback or automatic operation replay | Native sidecar/process/SQLite evidence |NOT RUN |
| B12 | Second reopen: same original ID, no auto POST/new ID/file cleanup; terminal proof stable or Unknown retained | Two real native reopens + digests/files |NOT RUN |
| B13 | Wrong Profile/native session/new-dispatch generation/build/path: reject; old valid receipt can only reconcile its original | Unit/API + native binding checks |NOT RUN |
| B14 | Edit/Cancel/Employee/Project/Crew/Rig/Apply/Restore/import submitted to prototype: Unsupported, no dispatch | Rust finite-action contract + native count |NOT RUN |
| B15 | Ordinary profile/default mode and existing Create/Edit/Cancel/Legacy/master paths: existing behavior/flags/history unchanged | React/Python/Rust regression + native baseline |NOT RUN |
| B16 | C0 safety backup valid with prototype pending/unknown WebView: never changes the three authority flags or grants migration | C0/C1 + native negative-state combination |NOT RUN |
| B17 | Successful server receipt but terminal-file write fails: known server commit distinguished from blocked native persistence; original retained | Contract/native fault + receipt/DB comparison |NOT RUN |
| B18 | Corrupt/oversized/duplicate-key intent or terminal, path/reparse escape, unknown file, second coordinator: fail closed without overwrite | Rust filesystem/JSON contracts + owned native fixtures |NOT RUN |
| B19 | Close/Cancel while queued/in-flight; late response after UI closes: no resubmit/false rejection, native result belongs only to original | React race + real native close/reopen |NOT RUN |
| B20 | Proof hashing: ASCII/Chinese/emoji/escaping/null-vs-empty/member order/default fields; exact existing PayloadSha preserved | Python/Rust parity fixtures + API |NOT RUN |
| B21 | Existing row later edited/cancelled: Create receipt remains historical proof, no overwriting current row | API + native inspect/typed IDs/history |NOT RUN |
| B22 | New renderer/source/window or missing physical Store proof: reject/Unsupported; no positive attestation from labels | Real native GUI and binding evidence |NOT RUN |
| B23 | Freeze/status/receipt completion: no mutex deadlock; current60/150/30s budgets unchanged; no extra retries | Rust event ordering + native bounded run |NOT RUN |
| B24 | Backup-v1 Inspect/Verify, schema21 migrations/history and C0/C1 protections unchanged | Python/Rust/packaged-sidecar + scope regression |NOT RUN |

### Explicit race oracle

The native dispatch claim is the final irrevocable transport handoff under the
gate and sidecar slot, not a packet-observation claim. B05 may emit bytes after
FreezeRequested for already claimed work. B06/B07 must emit **none**. Frozen
requires complete scoped accounting, not merely a UI latch. If this linearization
does not meet the owner's intended freeze semantics, stop before implementation
and revise the design; do not silently relabel an arbitrary queued job InFlight.

## Evidence and data preservation protocol for later execution

For each authorized case record exact source/EXE/sidecar identities, native
instance/Profile/original request, step order, pre/post request/file hashes,
single-POST count, receipt proof, SQL outcomes, process exit/residuals and first/
second reopen results. Physical UDF/Origin evidence is separate; if absent, say
BLOCKED rather than populate a synthetic identity as measured.

Compare full schema/migration/profile identity and logical digest. For no-write
cases require unchanged business/history/version/receipt data, integrity_check=ok,
FK violations=0. For an intentional committed Create, separately account for
DayDraftAssignments, DayDraftChanges, actual DayDraftMembers and DayEditorReceipts
(including applicable sqlite_sequence high-water marks); no unrelated change.
Stored rejection adds its matching receipt only; SQL failure rolls all applicable
changes back. FullDayDraft/LegacyHalfDay equal integer IDs must remain separate;
employees, Rig, notes, revisions, Apply/Restore histories/receipts and pending
remain intact. Native intent evidence is an intentional new fixture-side file,
not an unauthorized business mutation or a complete disaster-recovery package.

Keep raw logs/databases/journals/Store files/screenshots local, publish sanitized
summaries only. No unknown process termination, host changes, old-state cleanup
or protected130D10 inspection. Installed/offline/upgrade/restart qualification is
independent;153 R13/R14/R19 remain NOT RUN, offline VM gates BLOCKED.

## Design verification actually performed

| Executed review check | Actual result |
| --- | --- |
| Strict UTF-8, conflict markers and fenced-block structure | PASS, five changed Markdown files |
| Local Markdown targets and heading anchors | PASS,103 references; not103 network or product tests |
| Future matrix and retained flags | PASS,24 cases all NOT RUN; three false authority flags present |
| Product/probe/workflow diff | PASS, no source/test/script/lock/workflow changes |
| Required source metadata |26 affected-section sources recorded locally with baseline revision, checkout mtime/read UTC and content hash |
| Staged diff and privacy | PASS, whitespace checks and679 tracked index paths; no private path/raw database/log/Store content staged |
| Current baseline CI | [Windows CI289](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47502035272), main bfd43497, SUCCESS; separate from this new branch |
| New product/native tests or diagnostic builds |0 / NOT RUN; design-only scope |

Source/authority/PR review and document checks only. Exact UTF-8/link/privacy/diff
counts, commits, Draft PR and automatically triggered CI state are recorded in
the PR delivery. No new product code, native experiment, build, database or Store
was executed. Existing full-suite counts must not be copied as current C2-B PASS.

The future product PR must include applicable Python/React/Rust/.NET/packaged-
sidecar/locked-dependency/format/privacy/Windows CI evidence for its exact head,
plus separately labelled native tests and unqualified GUI/installation cases.

`migration_allowed=false`, `preparation_allowed=false`,
`Verified Quiescent=false`; C2-A/full C2-B/Closed-Store/PR A/#175 not unlocked.
