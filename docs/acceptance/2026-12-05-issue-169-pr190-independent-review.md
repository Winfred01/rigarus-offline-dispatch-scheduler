# PR190 bounded fault qualification — separate read-only review

## Decision and exact scope

**Changes requested — bounded follow-up needed.** B08/B09/B11/B18's recorded
native evidence is supported by the inspected code and retained event files.
It does not cover the conflicting-terminal branch identified as R190-01 below.
Keep those seven historical PASS results; do not relabel them as failures or as
proof that every possible response transition is safe.

This is a separate source/evidence review, not an independent human approval or
a new native execution. No product source, fixture, database, Store, process,
dependency, workflow or existing evidence was changed by this review.

| Identity | Rechecked value |
| --- | --- |
| Initial fetched main | `d109488d170c88e2e943f7cc0eccc39eee26035f` |
| Final fetched main | `bcab0a78870db269d65501ba85e227c2c86c9fd3` |
| PR190 | [Human-merged during this review](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/190) at21:46:45 UTC; reviewed HEAD `085f133feddc3b6913cc811de1301047d1b2d1c4` unchanged |
| Actual product correction | `ebf8e7b1812249f5ace01192208190bf36e131b3` |
| Native build/test merge | `125e3c6af5ec22a87ae2e1f194b3237cf1f5028b`; runtime tree matches product correction |
| Native qualifier | `0006ecaddf360a8a8ad1f7dc2425e5a2072284ba`, hash `3469878e5ed99723023be0908f39da100b32c67ece8892c204e3bfbc7154b7c5` |
| Final-head CI | [302](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47570049497), completed **3/3 SUCCESS** |
| EXE SHA-256, independently reread | `338155fa188a17eb16f2ba482ece278d5e2442bd4ddbbee2f7810635f6fe0a84` |
| Sidecar SHA-256, independently reread | `3654258a96a162f1a199942ecfc1b52f096dbecfe4abd54f026c78f462beb7f2` |
| NSIS SHA-256, independently reread | `97810b22020b471cb3fed5b94e1b39dbf941e2098bd998001e965cb6b7993575` |

The binaries were hashed, not launched. Later qualifier/docs changes are not a
new product runtime. CI302's newly built installer has not acquired native or
installed qualification merely because its source checks passed.

## Design Compliance Checklist and review plan

December5,2026 UTC. Isolated docs branch
`codex/issue-169-c2b-independent-review`; root README/untracked work and PR190
checkout/evidence preserved. Source of authority: the current owner review task,
[bounded fault authorization](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7444686344),
and [existing B-D1–B-D6](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7436062428).
No later migration, Employee or all-writer authorization was found in the live
Issue169 comments. PR190 was initially Draft/unmerged; final fetch discovered the
human merge above. Main's complete src tree equals the reviewed HEAD, so the
finding remains applicable. The docs branch incorporates that main; this report
neither changes the human merge nor claims Codex performed it. Main CI303
[47573102048](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47573102048)
is separately in progress at the final inspection, not inherited from CI302.

| Source actually read | Revision / relevant review |
| --- | --- |
| AGENTS / DEV-DESIGN-CHECKLIST | main blobs; preserve edits, separate approval and evidence layers |
| 00-PROJECT-PLAN / 09-DELIVERY-PLAYBOOK / 10-CLIENT-DECISIONS | main blobs; bounded Create authorization and retained delivery gates |
| 02-ARCHITECTURE / 03-DATA-MODEL / 05-DEMO-ACCEPTANCE | main blobs; typed history, default-closed writers, installation boundaries |
| Issues168/169/175/167 and live owner comments | stage168 already accepted with conditions; approved D1–D5/conditional D6 remain directions, not migration permission; ZIP sequence confirmed |
| PR190 patch and all nine changed files | exact HEAD above; compare against main, not only PR prose |
| PR188/189 design/prototype reports; C0/C1/C2-A disposition and Closed-Store design | main blobs; original contracts and unsupported scope |
| PR190 design/fault report and local retained evidence | exact HEAD; corrected batch `eb263163-44c4-4909-b78a-e90c33433119`, previous FAIL retained separately |

Original UI figures are N/A: this review changes no screen, interaction or UI
design. No original DOCX or image is claimed newly inspected. Git-tracked
revisions establish source identity; checkout mtimes are not approval dates.

Plan executed: compare patch/call sites, inspect the seven archived case and
process/event records, independently hash retained binaries, check CI302 completed
job logs, evaluate a pure in-memory contradictory-result contract, then document
findings and the separate [PR A route](../design/2026-12-05-issue-169-pr-a-unlock-plan.md).
No repeat full regression, native fault, build or migration was needed or run.

## A1 — evidence conclusions

| Case | Reviewed result and causal evidence | Qualification limit |
| --- | --- | --- |
| B08 | **Supported PASS**. Existing submit returns only after its SQLite context exits. Before forwarding response-start, a separate query-only connection/transaction reads matching PayloadSha/ResultJson. Its synced event precedes real h11 transport.abort. No response headers/body forwarded. Native records IncompleteMessage at44ms, transient Unknown/no terminal, then read-only exact receipt confirmation | No packet capture independently attests every OS layer; actual transport abort, no-send branch and native error jointly establish this bounded fault. Not a post-response process exit |
| B09 committed timeout | **Supported PASS**. Actual read transaction enters before receipt lookup; native timeout60,000ms, request Blocked/server Committed, release permits same-ID confirmation |75s checkpoint/observer contains the unchanged60s client deadline; not a client-budget extension |
| B09 no receipt | **Supported PASS**.60,002ms real read timeout; Unknown persists after release and reopening; Submit count0 | Unknown is not Rejected and does not permit resubmit |
| B09 actual Busy | **Supported PASS**. Two event records explicitly report code5/SQLITE_BUSY under DELETE EXCLUSIVE locking, chronological elapsed7,421 then7,433ms. Both native observations remain Blocked/Committed; WAL BEGIN IMMEDIATE reader succeeds separately | Whole-handler elapsed is not the configured SQLite5s timeout; additional latency cause was not isolated. No timeout setting/receipt rule changed |
| B11 | **Supported PASS**. Actual packaged-sidecar PID matches the retained owned process. Checkpoint has in_transaction=true, total_changes3, receipt_present=false and Submit1. Separate WAL snapshot sees pre-transaction data. Exact image/handle is verified and terminated79 before20s checkpoint expires. Native observes reset10054 and proof refusal10061 | Full before/after equality supports physical RolledBack through normal SQLite recovery; absent authoritative receipt leaves protocol Unknown, never a safe-retry proof |
| B18 | **Supported PASS**. Archived token_elevated=false, valid normal-path reopen succeeds, fresh-owned junction creation exits0, reparse attribute0x400; Native refuses2, Sidecar exits0, original intent hash/snapshot retained | Non-elevated token is not a claim that the Windows account lacks administrator membership. No ACL/execution-policy/security change was used |

Raw monotonic event order and process exits were read again. For committed B08,
timeout, WAL and DELETE cases, initial Submit count1 and each following sidecar
lifetime count0; no-receipt timeout count0 throughout; B11 count1,0,0 despite
physical rollback. Original ID/payload/files are retained. Ordinary reopens begin
Unknown, including cached historical Committed, before independent proof.

B09-no-receipt has an intentional exit77 and two subsequent process starts: the
first handles timeout/release and the second remains Unknown. It is not an extra
pair of reboots after the timeout. No OS restart was performed in any case.

All seven stored snapshots report integrity=ok/FK0. Four committed cases have
only Draft/history/member/receipt/sequence expected differences; three no-commit
cases have complete equality.21 native exits:18x0,2 intentional77,1 refusal2;
21 sidecars:20x0,1 intentional79; retained handles signalled/no owned survivors.
This review inspected those records rather than repeating DB reads or executions.

## A2 — R190-01: preserve old authority when terminal evidence conflicts

**P1, bounded prototype state-integrity follow-up. Source-level finding;
not a newly observed Windows failure or customer-data corruption.**

Location: [unknown lines741–758 and reconcile lines785–808 at reviewed HEAD](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/blob/085f133feddc3b6913cc811de1301047d1b2d1c4/src/Rigarus.Tauri/src-tauri/src/day_create_intent.rs#L741).

The correction fixes repeated `Err`/invalid-proof calls carrying `None`:
TerminalConfirmed -> Blocked/Committed -> Blocked/Committed. The new regression
really covers that transition, immutable terminal bytes and a single claim.
Existing tests additionally cover wrong-profile refusal and fresh-process
Unknown -> independent proof. These are valid achievements, not withdrawn.

However, moving `if server.is_some() { e.server = server; }` outside the previous
confirmed-state branch also changes another path:

1. A request has a confirmed Committed terminal.
2. A new proof has the same original ID, canonical request/hash and profile, but
   a structurally valid Rejected/SQL_GUARD result instead of the original result.
   `validate_proof` checks each proof in isolation, not equality with the previous
   immutable terminal. The ResultJson is not covered by the request PayloadSha.
3. Comparing the proposed terminal to existing terminal.json fails, correctly.
4. `reconcile` then calls `unknown(id,true,Some("Rejected"))` at807.
5. `unknown` keeps request_state=Blocked but replaces in-memory server_outcome
   Committed with Rejected at754–755. Original terminal remains Committed.

The proof is not trusted **relative to the existing immutable result**, even
though it passes standalone structural/request checks. Normal immutable receipt
behavior should not generate this contradiction; corruption, a future backend
regression or a conflicting proof must nevertheless fail closed without
discarding old authority. This is not a claim that bearer auth was bypassed or
that the normal backend was observed returning such a result.

A read-only, in-memory counterexample using the retained synthetic request and
current Python result validator returned: original=Committed, candidate=Rejected,
same request/profile/hash=true, result-validator-accepts=true,
terminal-comparison-differs=true. Rust's matching accepted-code branch and the
above assignments were reviewed directly. **No Rust runtime reproduction was
performed**; Rust/MSVC is not locally available. The first audit read used the
host GBK default and failed decoding; the corrected explicit UTF-8 read succeeded,
with no source/evidence modification. This check is not a new native PASS.

### Required follow-up (merge had already occurred before final reporting)

- Preserve already validated historical Committed/Rejected when newly supplied
  evidence contradicts that immutable terminal; keep native Blocked and retain
  both original request and terminal. Do not silently select a conflicting result.
- Still allow the legitimate **first** exact receipt to establish Committed when
  writing the terminal fails and no prior outcome exists. Do not regress B17.
- Add Rust tests through `reconcile`, not only direct `unknown`: confirmed
  Committed -> valid contradictory Rejected, repeated conflict, and known Rejected
  -> conflicting terminal outcome. Assert old outcome/files/claim count preserved,
  no new dispatch, no false TerminalConfirmed, and reopen requires current proof.
- Keep transport-error/wrong-profile/Unknown/no-terminal-file regressions. Run
  targeted tests and exact-new-HEAD CI; repeat only affected bounded native
  checks if actual runtime changes justify it. No expanded GUI or migration work.

There is **one** P1 source finding and no confirmed P0 in this reviewed scope.
No automatic replay, business mutation, terminal overwrite or admission unlock
was observed from it; the defect is contradictory in-memory authority/reporting.
It would block a new recommendation to merge under this task's explicit
outcome-preservation criterion; the already-completed human merge is a separate
fact. It does not invalidate the four reviewed physical fault mechanisms.

## A3 — test-entry isolation and remaining trust assumptions

| Boundary inspected | Result / limitation |
| --- | --- |
| Default launch | No fault wrapper without explicit `--synthetic-c2b-faults`; Rust forwards it only inside C2B_TEST and native-core mode. Fault env alone cannot enable backend faults. Wrong mode refuses |
| Backend startup | Fault flag requires synthetic day editor + C2-B instance; incompatible writer/maintenance flags reject. Exact root/data/rigarus.db, schema21/profile, fixture marker and strict fixed plan checked before serving; no normal initializer on prototype path |
| File handling | Existing pinned-directory/no-reparse helpers; bounded strict JSON, exclusive event/control names and fsync/readback. No arbitrary HTTP file/SQL/kill control route |
| Transport/API | Authenticated loopback wrapper remains outermost. Exact request equality, Create-only/instance checks and existing read-only receipt route remain; no ordinary API or IPC capability added |
| Test mutation | In-process observers only after explicit scope activation, fixed modes and owned checkpoints. No source Submit/hash/schema changes. Process termination helpers live in tests and verify task-owned image/PID/handle, not an app API |
| Logging | Full synthetic result/request observations stay in owned local files; diagnostic stderr has bounded errors/status. Credentials are not emitted; public attachments contain no raw logs/DB/Store. No production payload logging was enabled by this patch |
| Ownership threat model | Marker/path/Profile checks are opt-in test provenance, **not cryptographic freshness or protection against a malicious same-user operator** who fabricates markers and launch flags. Do not advertise the packaged test code as a customer security boundary or reuse it to adopt ordinary profiles |

No separate confirmed production-entry P0/P1 was found. This is a bounded source
review, not a full application security audit. C0/C1, production flags, old
GET/Submit/hash/schema, #153, bootstrap/UDF and dependency locks have no PR190 diff.

## Evidence layers and stop decision

| Layer | Actual evidence / review status |
| --- | --- |
| Python/Rust/frontend/.NET | CI302 completed logs independently inspected:955 +73 +181 +35 =1,244 unique PASS;9 new in PR190; repeated-error Rust test explicitly passed |
| Packaged Sidecar | CI302:32 repeated tests PASS; not added to unique total |
| Windows Native Core | Existing corrected matching-build7/7 records reviewed; **0 new runs** this review. Pre-fix native FAIL retained |
| WebView GUI | B19/B22 **BLOCKED**: physical Store/Origin/window/close/late-renderer proof missing; Native Core never creates a WebView |
| Installed/offline upgrade/restart | **NOT RUN / BLOCKED** under their original qualification conditions; NSIS build/hash is not installation |
| Review counterexample | Pure validation/source trace only; conflicting-proof Rust runtime regression **NOT RUN**, required before merge |

CI297's [original Project harness failure](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47513713693)
remains unclassified. Later CI299–302 success is not causal resolution. No timeout,
assertion or historical record changed. Published B01–B24 remains its original
22 PASS/2 BLOCKED by layer; R190-01 is an additional review finding, not a covert
rewrite of that matrix.

**No unconditional acceptance recommendation:** PR190 is already human-merged;
resolve R190-01 in a new bounded correction PR and obtain human exact-head review.
Do not rewrite its history or reopen/close it automatically. No full C2-B, PR A,
migration, Store or ZIP qualification follows either way.
`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
No #130 D10 access, pending cleanup/replay, #153 change, host/security change,
automation edit, Issue closure, customer UAT approval or Release.

## Documentation delivery checks

Two intended Markdown files: strict UTF-8 and four relative local links PASS;
staged whitespace/diff PASS; initial index privacy scan686 paths PASS, then
**691 paths PASS** after incorporating the human-merged main.
Public content contains sanitized source/hash/counterexample details only; raw
requests, binaries, logs and snapshots were not staged. No new product tests,
native runs, installer execution or manual CI/build dispatch. Existing CI302
counts above are explicitly attributed to PR190. Any automatic docs-PR CI is a
separate run, not a replacement for the missing conflicting-proof regression.
