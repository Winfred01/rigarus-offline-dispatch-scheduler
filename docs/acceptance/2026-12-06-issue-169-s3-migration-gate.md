# S3 pre-implementation review and future execution gate

**Ready with conditions for owner review; no S3 execution authorized/performed.**
Baseline main `1b66e307401395a2810a4b567a38c5302837319d`, December6,2026.
Authority: [owner7462328351](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7462328351).
See [architecture/checklist](../design/2026-12-06-issue-169-s3-migration.md),
[frozen source inventory](../design/2026-12-06-issue-169-s3-schema-inventory.md)
and [separate implementation decisions](../design/2026-12-06-issue-169-s3-owner-approval.md).

## Evidence classification and actual checks

| Layer | This review's actual evidence | Cannot establish |
| --- | --- | --- |
| Source/architecture | Actual21 SQL, full registry, incoming/external objects, C0/C1/S2 lifetime and old-reader/API paths reviewed | Runtime DDL/FK switching, actual exclusion or rollback |
| Document validation | Strict UTF8, local links, diff/scope and staged privacy; final commands/results in PR ledger | Any product/native migration PASS |
| Existing S2 | Owner accepted18 bounded M cases;20 Worker/Core,107 source,24 lab repeats at the published matched identities | S3's new FK-OFF/write-enabled session, nonempty version/receipt preservation or postcommit protection |
| Existing CI | PR197 CI331 and merged-main CI332 SUCCESS; retained as exact prior engineering evidence | S3 test implementation or new installer qualification |
| New Unit/API/SQLite/Sidecar/Native/GUI/installation | **NOT RUN**; no initializer, in-memory migration, schema probe, app/Sidecar launch, runtime download or DDL was performed | No cross-layer inherited PASS |

S2's actual original failure/repair evidence stays unchanged. CI297 timeout and
CI309 cancellation causes remain unknown. New document CI, if triggered by push,
is tracked separately in the Draft PR; no manual product build/test dispatch.

Actual document checks on December6: four files strictly decode as UTF8 without
BOM, end in newline, contain no trailing whitespace, have balanced code fences
and resolve every local Markdown link. All42 case IDs are distinct/ordered and
remain NOT RUN. Changed/untracked scope is exactly these four Markdown files;
`git diff --cached --check` passed and `Test-RepositoryPrivacy.ps1` passed for
718 indexed paths. The ignored checker imports no backend/SQLite module and
opens no database. Source-ledger mtimes/hashes/read UTC stay local. Pre-review
checklist/plan was committed as138075d before the completed architecture/matrix.
Full final HEAD and any automatic CI status are recorded in the Draft PR ledger.

## Shared future evidence packet

Every future S3-A fixture starts from an absent task-owned root; fresh constructor,
seed build/definition, file IDs/volume/path pins, Profile and original Request ID
are sealed **before** maintenance. Never copy an existing S2/GUI/customer profile.
Record worker/launcher/control image SHA and real process handles/creation times,
owner thread, generation, absolute deadline, native guard and SQL reservation
lifetimes. Record actual3.54.1 SQL/C API/module Source ID, DLL/PYD/bundle catalog;
do not reuse historical EXE identity as a new S3 image.

Before/after evidence includes all tables with storage-typed values, explicit
keys/member rowids, exact history JSON, full schema/PRAGMA inventory, every
sqlite_sequence row/existence, migrations/Profile and complete logical digests.
Include standalone safety SHA/size/digest/independent Verify, actual exceptions,
SQL extended codes/precise injection phase, DDL/COMMIT request counts, exact
worker/launcher exits and task-owned residual0. Hash old JSON strings without
reserializing. Failures retain the initial files/attempt ID, WAL/SHM and uncertain
SafetyPoint; no restore, rekey, replay, cleanup or blank initialization.

For a successful rebuild: original business rows/IDs/history/sequences unchanged;
only the approved table-definition change and new migration row alter complete
digest. For rollback: exact complete old digest. Nullability/constraint write
probes use separately accounted disposable postmigration fixtures; their expected
DML cannot be called invariant or mixed into a read-only audit.

Each real fault must prove its own checkpoint. An early unrelated error is FAIL
or INCONCLUSIVE, not successful injection. Mark simulated sync/space exceptions
separately from actual disk/full/IO failure; neither proves power-loss resilience.
No larger budget, generic success error whitelist or repeated execution to seek PASS.

## Future execution matrix — all NOT RUN

Layers: U=Unit; API=Python API/contract; SI=SQLite Integration;
PS=Packaged Sidecar; WN=Windows Native; WG=WebView GUI; OI=Offline Installation.
Listed layers are **required future evidence**, not this review's accomplishments.
Rows01–34 are bounded S3-A targets;35–42 are separate application/S3-B targets.
S3-B's prerequisite is BLOCKED; its tests are still unexecuted NOT RUN.

| ID | Fixture / action and exact stop condition | Expected future result | Required layer | Actual |
| --- | --- | --- | --- | --- |
| S3-01 | New constructor-owned empty21, zero Crew/Employee; sealed file/Profile | Recognize exact21; one approved N transformation, no fabricated Crew | U,SI,PS,WN | NOT RUN |
| S3-02 | Nonempty Employees/Crew/Foreman, inactive and cross-Crew appointments | All positive HomeCrew, scalar values, IDs and appointment history unchanged | SI,PS,WN | NOT RUN |
| S3-03 | Both member tables nonempty, sparse composite keys/hidden rowids | Exact key/value/storage/rowid preservation | U,SI,PS,WN | NOT RUN |
| S3-04 | Same integer FullDay/Legacy IDs, AM/PM and notes/revisions | Typed identities/history remain distinct, no conversion or attendance recomputation | SI,PS,WN | NOT RUN |
| S3-05 | Valid nonempty versions, receipts and JSON snapshots seeded before baseline | Every original ResultJson/PayloadSha/RequestId/raw string and FK preserved | SI,PS,WN | NOT RUN |
| S3-06 | Original HomeCrew integers plus separate N nullable probes on all three tables | Integers unchanged; explicit NULL accepted; non-existent nonnull Crew rejected with FK ON | U,SI,PS,WN | NOT RUN |
| S3-07 | All PK/FK/CHECK/default/unique/index metadata | Only reviewed nullability/DDL spelling difference; constraints retain semantics | U,SI,PS | NOT RUN |
| S3-08 | Four member guards and two external WeekendConsent triggers | Exact restored SQL, behavioral guard tests and saved-context validation | U,SI,PS,WN | NOT RUN |
| S3-09 | Unexpected index/trigger/view/table or missing dependency | Reject before any DDL; full old digest unchanged | U,SI,PS,WN | NOT RUN |
| S3-10 | Employee sequence above MAX(Id), empty-deleted table and absent sequence row | Exact high-water/existence preserved; no scratch/member sequence artifacts | U,SI,PS,WN | NOT RUN |
| S3-11 | Uncheckpointed committed WAL plus counted reader/keeper | New verified safety contains complete baseline, original physical identity stable | SI,PS,WN | NOT RUN |
| S3-12 | Backup write/Verify/hash/readback refusal before DDL | No rebuild/COMMIT, original source preserved, incomplete evidence retained | U,SI,PS,WN | NOT RUN |
| S3-13 | New S3 connection policy and every phase identity/deadline sample | FK0 readback before BEGIN; single reservation through Verify; FK1 after transaction; unchanged S2 | U,SI,PS,WN | NOT RUN |
| S3-14 | Supported storage.connect attempt during policy and after commit audit | Actual guard refusal; no business write; original same guard held | U,SI,PS,WN | NOT RUN |
| S3-15 | Exact owned raw writer while BEGIN reservation held | Actual SQLITE_BUSY before and after safety/DDL; source delta only approved migration | SI,PS,WN | NOT RUN |
| S3-16 | Request to start raw actor before BEGIN or paused raw actor at COMMIT | Admission refuses; commit barred until exact handles exited; no claimed universal lock | U,PS,WN | NOT RUN |
| S3-17 | Lost lease/pin/connection/thread/parent or substituted file | Immediate revocation, rollback if precommit; preserve Unknown otherwise | U,SI,PS,WN | NOT RUN |
| S3-18 | Cancel and natural deadline at each precommit phase | No budget reset; no release/reacquire success; original request retained | U,SI,PS,WN | NOT RUN |
| S3-19 | Output consumer stops reading while parent stays alive | Deadline/cancel still unwinds owned resources; stale output not authority | U,PS,WN | NOT RUN |
| S3-20 | Inject copy failure after confirmed actual copies start | Full SQL rollback; original complete digest and row/sequence states equal | U,SI,PS,WN | NOT RUN |
| S3-21 | Failure at exact index recreation | Entire transaction rollback including copies/drop/rename | U,SI,PS,WN | NOT RUN |
| S3-22 | Failure recreating member/external trigger or final schema parse | Full rollback, no error checking disabled, original trigger set restored | U,SI,PS,WN | NOT RUN |
| S3-23 | Actual final FK/integrity check failure on controlled candidate | COMMIT never requested; old complete result restored after rollback | U,SI,PS | NOT RUN |
| S3-24 | Controlled low-space/IOERR/BUSY during DDL or COMMIT | Record actual error/state; rollback observed or Unknown, never inferred success | U,SI,PS,WN | NOT RUN |
| S3-25 | started/safety/prepared sync/readback failure before COMMIT | No COMMIT if prepared unproven; retain all originals | U,SI,PS,WN | NOT RUN |
| S3-26 | Actual owned worker interruption mid-rebuild before COMMIT | Engine recovery gives exact21 or Blocked; no automatic rerun/new ID | SI,PS,WN | NOT RUN |
| S3-27 | COMMIT invoked, success independently proved, response truly lost | Exact approved N/prepared digest; CommittedObserved plus uncertain native status | SI,PS,WN | NOT RUN |
| S3-28 | After COMMIT native result write fails | Keep known committed evidence and Blocked native state; no backup restore | U,SI,PS,WN | NOT RUN |
| S3-29 | COMMIT BUSY with live transaction versus handle lost | Separate actual transaction states; no automatic DDL or commit replay | U,SI,PS,WN | NOT RUN |
| S3-30 | First and second new read-only audit sessions | Same original ID; exact old or prepared N result; no Capture/DDL/Restore | U,SI,PS,WN | NOT RUN |
| S3-31 | Missing/corrupt prepared record, contradictory observations, missing DB | Unknown/Blocked even with plausible N; never initialize blank DB | U,SI,PS,WN | NOT RUN |
| S3-32 | Frozen21/v1 Inspect/Verify, unknown N/format or hash/history mismatch | Original semantics unchanged; strict dispatcher rejects unsupported combinations | U,SI,PS | NOT RUN |
| S3-33 | Private new N reader and safely routed exact old21 CLI control | New private reader accepts exact N; approved old reader refuses without mutation or test BLOCKED | U,SI,PS,WN | NOT RUN |
| S3-34 | Normal/abnormal owned close, launcher exit, pins and controls | Actual exit/residual evidence; old ClosedObserved never new Held; all data audited | U,PS,WN | NOT RUN |
| S3-35 | Existing GUI-used/default/customer profile or unsupported client | Refuse S3-A; S3-B only after independent Store/writer qualification | API,PS,WN,WG | NOT RUN |
| S3-36 | Original native/renderer Pending, Receipt, Journal or Unknown Save | Preserve original ID/payload, independently reconcile or block; no cleanup | U,API,PS,WN,WG | NOT RUN |
| S3-37 | Old .NET/old Tauri/old API attempts normal application access | No unsafe startup or scalar save; unsupported binaries remain excluded | API,PS,WN,WG | NOT RUN |
| S3-38 | Nullable Employee search/edit/calendar/Week/staffing readers | Explicit Unassigned, correct actual Crew/worker context and no false Saved | U,API,PS,WN,WG | NOT RUN |
| S3-39 | New-schema backup writer, frozen v1 and independent N restore eligibility | Explicit version/coverage; no downgrade/relabel or Verify-to-Restore promotion | U,API,PS,WN | NOT RUN |
| S3-40 | Exact candidate install/upgrade/OS restart and data retention | Qualified licensed isolated Windows target, exact app/sidecar/runtime identities | PS,WN,WG,OI | NOT RUN |
| S3-41 | Employee aggregate original-ID/skills/receipt atomicity | Separate approved schema/API/intent/revision, no scalar bypass or contradictory outcome overwrite | U,API,PS,WN,WG | NOT RUN |
| S3-42 | Same actor/store provenance cannot be proved across crash or external access | Fail closed; never use S3-A pass as general migration permission | U,PS,WN,WG,OI | NOT RUN |

**New S3 execution totals:0 PASS /0 FAIL /42 NOT RUN /0 execution BLOCKED.**
The S3-A implementation approval and S3-B prerequisite remain separately CLOSED /
BLOCKED; the table does not turn unapproved work into executed results. S3-35–42
are not added as mandatory implementation work to the minimal S3-A PR.

## Review findings and stop conditions

| Review finding | Classification / action |
| --- | --- |
| Existing S2 transaction cannot switch FK or allow DDL | Confirmed interface incompatibility, addressed by independent S3 session proposal; no product defect inferred |
| SQL reservation ends at COMMIT; external guard does not control arbitrary raw clients | Critical qualification condition; finite actors must be stopped before COMMIT; general profiles remain Blocked |
| N stored SQL hash/version and M_N not approved/generated | Open owner decision; no guessed22/hash or automatic descriptor acceptance |
| S2 versions/receipts were empty | Evidence gap for stronger S3 preservation; future nonempty fixture required |
| Old Employee Week/Save is not nullable/aggregate ready; .NET not universally guarded | Separate reader/business qualification and implementation authorization |
| C0 public metadata-only path controls not generally qualified | Reuse only reviewed real-read pin pattern in private S3; no public guarantee |
| No new executed failure or observed database corruption in this review | No new confirmed P0/P1; no complete safety audit claim |

Stop if continuity requires releasing/reacquiring the guard, a raw actor cannot
be accounted stopped, FK policy is set in a transaction, unknown schema/attempt/
store files appear, old request identity is missing, a frozen hash must change,
the3.54.1 image is unmatched, deadlines cannot bound work, or normal bootstrap/
production API/153/C0/C1 semantics must change. Return a separate owner decision;
never change assertions, budgets or accepted error codes to make qualification pass.

## Final bounded decision

Review artifacts can support a precise S3-A owner decision; they do not establish
execution safety. Recommend **Ready with conditions**, with the explicit choices
in the approval sheet resolved before product development. S3-B/Employee PR A/
175/167 require their own gates. No new schema/backup format, customer DB access,
native run, migration, cleanup/replay, host/runtime/security/automation change,
merge, Issue closure or Release occurred. All global authority flags stay false;
A04 FAIL, B19/B22 BLOCKED,153 R13/R14/R19 NOT RUN and installation/upgrade/reboot
qualification remain independent.
