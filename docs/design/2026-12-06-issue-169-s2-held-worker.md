# S2 held Worker — pre-code compliance and implementation plan

## Authority and current baseline

Owner [7449354430](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7449354430)
and the current explicit S2 continuation authorize this slice; no repeat S1-D1–D5
approval is requested. Fetched main **0736fc95e275625bf47b747c2038137a1d00b794**
contains human-merged195 (head6dacdd9, tested R0 code db747ab). A merge is not
S2/production/migration acceptance. Branch codex/issue-169-s2-held-worker, new
isolated worktree; original README/Chinese guide/design changes remain untouched.

## Design Compliance Checklist

- [x] Reread AGENTS/checklist and current plan/delivery/architecture/data/demo/
  decision sections;193 S1 maintenance lifecycle/FK/ownership/file contract and
  M01–M18,194/195 actual reports and C0/C1/backup/sidecar source.
- [x] Inspect195 actual merged state and explicit S2 grant; dated Proposed/Pending
  language in old reports is not treated as revoking the current authorization.
- [x] UI/DOCX figures not applicable: no screen, browser, HTTP or business API.
- [x] Only private C0/C1/sidecar/offline_lab, dedicated fixture/launcher/tests/docs;
  no schema/registry/restore/lock/workflow/packager/dependency/production change.
- [x] Existing public C0 capture releases on return; serialized reports cannot
  supply held authority. Reuse entered C1 Session rather than nested capture.
- [x] R0 tests are historical prerequisites, never new M-case PASS.
- [ ] Matching newly built Worker+approved lab DLL, exact runtime/source/PYD/EXE.
- [ ] Actual retained source snapshots, controls, failures/reopens and CI.

Source revisions/UTC/read/hash ledger retained locally. Canonical21/history,
all43 tables including sqlite_sequence, both external Weekend Consent triggers,
backup-v1 and C1 Unsupported/negative semantics remain unchanged.

## Implementation Plan

1. Private C1 binding: exact entered object/process/thread/connection/lease and
   pinned DB identity, absolute30s deadline, FK ON. A private lab seal makes the
   reservation query-only and denies transaction control/DML/DDL/pragma writes.
   Any resource loss/forged/expired/closed/inspection-only context refuses.
2. Refactor C0's existing capture body into one private shared primitive, preserving
   public defaults/idempotency/cleanup/verify semantics. New _capture_held uses
   the actual sealed session, same lease/BEGIN IMMEDIATE, absolute deadline,
   counted source reader and independent target Verify; final full source digest
   while still held. No release/reacquire, SQL/DDL callback or JSON permit.
3. Extend offline_lab (retain194 runtime preflight). Early fixed
   --offline-lab-worker sidecar dispatch, no normal fallback. Exact195 candidate
   runtime/Source ID/DLL SHA and matched build/image are required before DB creation.
4. Owned launcher exclusively creates a UUID container and retains its worker
   process handle/image/build identity. Worker creates the previously absent
   profile/db through the existing21 constructor, seeds a fixed synthetic FullDay/
   Legacy/history/high-water fixture before baseline, then retains a named
   query-only WAL keeper. No existing/copy/import/database path is accepted for
   construction. Registration seals creator/root/file/profile/schema/history/
   baseline/fixture/runtime identities, not a marker-only safety claim.
5. Private inherited stdio channel, strict bounded initialization then only
   Inspect/CaptureSafetyPoint/Verify/Cancel/Close. IDs/generation/request must
   match; no path/SQL/process/HTTP/DDL/restore controls. SQL stays on one owner
   thread; input reader may signal cancellation/parent EOF without SQLite access.
   Real parent process identity/liveness and inherited channel bind lifetime.
6. Created -> Reserved -> SourceVerified -> Capturing -> SafetyPointVerifiedHeld
   -> Closing. Launcher alone records ClosedObserved after the exact handle exit.
   Errors/timeout/EOF/resource loss are Blocked/Abandoned; original files remain.
   Missing/uncertain observation never becomes Clean.
7. Reopen only an originally owned fixture with its retained registration/file
   identity: a new private inspection-only session, original request and increasing
   generation. Read-only identity/result audit may inspect an interrupted lab,
   but cannot Capture or produce LabEvidenceHeld. Public C1 interrupted-state
   refusal remains unchanged. Never initialize/replay/restore/clear missing state.
8. Fresh root allowlist includes only fixed DB/WAL/SHM, C0 marker/guard, lab
   registration, known maintenance records and C0 safety files. Unknown files,
   dependencies, state or participants fail closed; no host-wide/old-client claim.
   Coverage is RegisteredLabParticipantsOnly, no WebView/Origin proof.
9. Fixed owned supported/raw writer/reader controls test actual refusal/read
   success. Independent query-only audits after exit record full logical/schema/
   history/table/sequence/FK/integrity state; actual initialization and any explicit
   post-close test edit are accounted separately, never maintenance DML.

## Controlled fault and synchronization contract

Only the new private fresh-lab worker may read a finite test-fault environment
enum. It is not a normal API or generic callback. Source never undergoes DML/DDL
after baseline. Planned faults: target query-only SQLITE_READONLY backup failure,
explicit finite injected sync/readback errors (labelled controlled injections,
not observed OS hardware faults), corruption of this attempt's new unsealed
target before independent Verify, actual30s expiry, loss of this worker's own
lease/connection, cancel and process interruption.

Finite pause checkpoints at reserved/flushed/verified let the owned harness
observe real locks and interrupt a precise stage. Inspect acknowledges such a
test checkpoint; Cancel/EOF/deadline interrupts it. No fixed sleep to force PASS,
timeout extension or general continuation interface. Normal capture has no pause.
S2 retains its uncertain unsealed output; public C0 scratch cleanup stays as before.

The constructor's committed WAL witness compares a closed initial main-file
hash/digest with the post-seed query view while main bytes are unchanged, then
proves full snapshot equality with the independently verified backup. No immutable
read of a live source or direct copying of DB/WAL/SHM for backup.

## Cases, evidence and remaining boundaries

M01–M18 start NOT RUN. Execute actual constructor rejection/physical identity/
same live handle+connection phases/supported and raw writer errors/counts/WAL
reader+snapshot/no nested capture/unknown files+state/fault/cancel/normal close/
owned worker and launcher crash/first+second inspection-only reopen/expired or
lost resources/full invariance/default C0/C1/v1 regressions/runtime cases.
Compound cases are not upgraded on partial subchecks; mark unavailable cases
NOT RUN/BLOCKED. All raw DBs/archives/logs/personal paths remain ignored locally.

No hostile same-user/arbitrary-client exclusion claim: finite named owned actors,
OS lease and SQLite reservation are distinct controls. Unknown participant/state
cannot be waved through by a PID scan or marker. ClosedObserved and backups are
historical evidence only; closing any resource revokes current Held immediately.
Only newly constructed never-HTTP/WebView fixtures can yield live LabEvidenceHeld.

R0 helper safety logic remains untouched; use its exact pinned lab DLL for the
new matching Worker build. No3.50.4 fallback or production adoption. Packaging
collection requiring extra config or any need to break continuous reservation,
change C0 public semantics/153, FK mode, schema, business stores, bootstrap, locks
or workflow stops the affected work for owner review. Existing budgets retained.

migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.
A04 FAIL, B19/B22 BLOCKED; full C2-B/used-profile maintenance/S3/PR A/175 remain
unqualified;153 R13/R14/R19 NOT RUN; offline install/upgrade/reboot BLOCKED.
No customer/130D10/unknown cleanup/replay, host/security/automation change,
automatic merge/Issue close or Release.

## Implementation reconciliation (after the pre-code commit)

The plan above remains historical design-first evidence. Implemented runtime
1e616e7 and actual case results are in the
[S2 acceptance report](../acceptance/2026-12-06-issue-169-s2-held-worker.md).
No approval or schema boundary was expanded. In particular:

- A source reservation's authorizer denies mutation and transaction boundaries;
  table_info/foreign_key_list/index_list are explicit read-only exceptions.
- The planned target query-only fault did not reliably fail Online Backup in the
  initial source probe. The actual test instead opens the new target **mode=ro**
  and observes SQLite refusing backup. No source behavior/contract changed.
- Only fresh constructor-owned execution may seal Held. Private reopens use a
  real new inspection-only C1 Session; interrupted preparation remains blocked
  for ordinary C1/admission. Audit-only code cannot promote or capture.
- Input uses bounded Windows pipe polling and a stopped/joined reader; this
  corrects the demonstrated buffered-stdin shutdown failure. Output pipe loss
  revokes/refuses without a deferred failing stdout flush. Paired launcher
  draining is required; live-consumer backpressure remains a review limitation.
- Real Windows rename testing found metadata-only pins insufficient; private S2
  GENERIC_READ/no-delete source-chain handles are now acquired before SQLite,
  and exclusive output identity is retained through independent Verify. Public
  C0/path interfaces remain unchanged. Five held native rename denials plus
  post-close positive controls exercise the actual new private protection.
- Final exact lab package,18 native scenarios and101 applicable source tests
  were executed; final HEAD CI is separately tracked in Draft PR196. Historical
  failures/packages are retained, not overwritten or counted as final PASS.
