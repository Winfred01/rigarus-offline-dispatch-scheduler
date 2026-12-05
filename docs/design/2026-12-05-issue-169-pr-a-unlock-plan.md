# PR A — shortest bounded unlock route after the C2-B fault review

## Authority and decision

**Ready for owner planning review; PR A implementation/migration NOT APPROVED.**
This document accompanies the separate [PR190 review](../acceptance/2026-12-05-issue-169-pr190-independent-review.md).
It changes no schema, startup, C0 interface, Store, scheduling rule or Release.
Initial main inspected: `d109488d170c88e2e943f7cc0eccc39eee26035f`.
Final main: `bcab0a78870db269d65501ba85e227c2c86c9fd3`, human merge of190 during
review; product src equals the reviewed190 HEAD. No new feature/migration grant
was found. CI303 is separate from the successful candidate CI302.

[168 Accepted with conditions](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/168#issuecomment-7406210865)
and [D1–D5/conditional D6](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7408486493)
are already recorded. Do not request those decisions again. The
[existing migration/model design](2026-12-04-issue-169-migration-review.md) and
[owner decision sheet](2026-12-04-issue-169-owner-decisions.md) retain historical
Pending labels; latest owner statements take precedence. The bounded
[B-D1–B-D6 grant](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7436062428)
does not cover Employee or whole-profile migration.

This is a documentation-only plan. All proposed future executions below are
**NOT RUN** and need the stated authorization; descriptions are not permits.
Read-at December5 UTC; tracked source revisions are main and exact PR190 HEAD
recorded in the review. No original UI figure was newly inspected because no
form/layout design is changed here. Original L17/L20 evidence remains in PR180.

## What is actually available

| Existing capability | Positive evidence | What remains excluded |
| --- | --- | --- |
| C0 schema registry | Frozen21 descriptor, ordered migrations/object identity, backup-v1 association, unknown refusal | No registered next schema or activated migration; Verify is not Restore permission |
| C0 connection lease/SafetyPoint | Registered synthetic roots coordinate supported storage.connect lifetimes; Online Backup and separate verification | Unknown old/raw writers, browser requests and persistent live use after capture returns are not proved |
| C1 negative protection | Known pending/corrupt/mismatched/generation evidence blocks and preserves originals | No complete positive physical WebView/Origin coverage |
| C2-A partial lifecycle | Isolated valid Controller/browser exits/reopen observations | A04 **FAIL**, strict0x8007139F retained; no exclusive-store qualification |
| Bounded C2-B | One receipt-backed FullDayCreate intent-before-dispatch, exact claim/freeze, read-only original receipt and restart protection; PR190 adds real fault evidence | Edit/Cancel/master/legacy/background writers not covered; R190-01 still requires correction; no global Frozen/Quiescent |
| Existing SQL history | Typed FullDayDraft/LegacyHalfDay, members/revisions/receipts retained | New nullable/schema readers, Employee aggregate receipt and migration acceptance not implemented |

Do not expand FullDayCreate's coordinator to every writer merely to obtain a
green migration flag. Database snapshot, empty localStorage, application mutex,
closed window and process-name enumeration are individually insufficient.

## The actual PR A blockers

1. **Live, exact maintenance scope and uninterrupted authority.** All writers,
   old clients, relevant windows/Stores/Origins and original pending outcomes
   that could affect the selected target must be accounted for or reliably
   excluded. There must be no check-then-act handoff gap. A report/boolean is not
   a held capability; C0 capture currently releases its lease on return.
2. **Compatible, qualified three-table change.** Actual NOT NULL remains in
   Employees.HomeCrewId, AssignmentStaffingMembers.HomeCrewId and
   DayDraftMembers.HomeCrewId. The two immutable snapshot tables must permit
   future null observations while preserving every old positive value. Preserve
   PK/FK/index/trigger/sequence/history and the external WeekendConsentRoster /
   WeekendConsentSavedContext dependencies. No fake Crew/0, overlay IDs or
   history-JSON rewrite is an acceptable shortcut.
3. **Independent versions and safe refusal.** Keep schema21/backup-v1 readers
   frozen; independently register a reviewed future descriptor/format without
   inventing its approved number now. Verify old-binary refusal and preserve
   original backup/recovery files. A new backup format cannot imply production
   Restore or full disaster recovery qualification.
4. **Employee-specific atomic Save and Unknown boundary.** Employee+Profile+
   explicitly approved new Tags+members+audit+receipt must commit atomically.
   Resolve the original operation across response loss/reopen; DayEditor receipt
   authority cannot be borrowed. Conditional D6 needs this concrete contract,
   tests and implementation approval, not renewed approval of basic business rules.

Schema21 equality alone supplies none of the missing migration permission.
Nullable changes propagate strictly through API/stores/Rust/React/week/search/
calendar/staffing. Unassigned never implies attendance, driver approval, Foreman
eligibility or working-day approval.

## Smaller alternative to a general online coordination system

Recommend reviewing an **offline, closed-profile synthetic maintenance worker**
before any larger online all-writer implementation. One short-lived local worker,
the existing schema registry/lease/backup validators and an explicit closed-target
contract are sufficient components to investigate. No permanent service, cloud,
multi-user coordinator, generic replay engine or complete disaster-recovery
platform is justified for this product.

Two scopes must remain distinct:

| Candidate scope | Necessary positive evidence | Consequence |
| --- | --- | --- |
| Fresh fixture never opened by a business WebView | Worker creates/owns isolated schema21 fixture, no renderer/localStorage origin has ever belonged to it, finite owned processes, no external/pending state, exact schema/profile/path identity and continuously held SQLite/C0 protection | Potential **synthetic migration-development lab only** after explicit alternate-scope approval; cannot migrate an existing/default profile or claim A04/Verified Quiescent |
| Any previously used profile, including a normal synthetic GUI profile | Reliable Store/Origin/window identity and terminal accounting for all admitted requests, browser/resource exit evidence, complete writer freeze, old-client exclusion, continuous handoff/lease/reservation | Still BLOCKED by missing qualifications; closing the UI or copying its DB does not make it a never-used fixture |

The fresh-only lab is a **Proposed alternative eligibility contract**, not an
automatic bypass of the previously approved conjunctive gates. Owner must decide
whether to permit this narrowly different development scope. T1/A04 remains
unchanged for its original exclusive-UDF claim. If owner retains complete Store
qualification as a prerequisite even for fresh-only lab development, this route
stays Blocked; do not quietly reinterpret the decision.

For a used profile, copying a database into a new directory cannot erase its
lineage, pending requests or external history. Do not adopt it through a fabricated
synthetic marker. No customer migration is proposed by either lab design.

### Old binaries and non-cooperative processes

Cooperative guards only exclude cooperating clients. SQLite reservations can
coordinate SQLite writers, not malicious file replacement, browser stores or
all existing readers. File pins and process handles must be validated separately.
Same-user markers/obscure paths are provenance, not access-control proof.

A future lab must test actual old-build open/write attempts against the exact
held target and verify safe refusal/unchanged digest. After a future schema
commit, old binaries must reject it before initialization or writes; the older
.NET reader must be assessed separately. A process scan is not exclusion.
Unsupported participants or abandoned locks mean Blocked and original evidence
retention. If safe exclusion cannot be demonstrated, do not run the migration.
Do not change ACL/security policy, kill unknown clients, delete WAL/SHM or assume
an application mutex supplies those guarantees.

## Minimal separately reviewable sequence

Rows may be combined only where a single atomic change requires it. Each product
row starts from human-merged prerequisite main; none is an implementation grant.

| Slice | Minimum deliverable | Prerequisite / authorization | Acceptance before dependent work |
| --- | --- | --- | --- |
| S0 — close PR190 review | New bounded follow-up PR fixes only R190-01, exact conflicting-proof and repeated-error regressions; retain merged190 and every original PASS/FAIL | Owner confirms this named correction slice; current review is documentation only | Contradictory terminal preserves prior outcome/files, Blocked, no POST; correct first-proof terminal-write failure still reports known commit; exact-head CI and human decision |
| S1 — offline eligibility **design only** | Exact fresh-only versus used-profile contract, finite writer/old-client matrix, native ownership and live C0 SafetyPoint handoff API/lifetime, Employee Save/Unknown contract | Current planning permission covers documentation, not changing C0/bootstrap/Store; owner must select the alternate synthetic scope and name any future interface changes | Reviewable protocol has no unowned participants, gap, boolean permit or silent adoption; unresolved cases explicitly Blocked |
| S2 — unchanged-schema maintenance qualification | Only after S1 approval: one fresh synthetic lab worker, continuous lease/reservation and verified safety point, no DDL or production bootstrap | New named implementation grant, including any C0 in-session adapter; not a generic C2-B rollout | Schema21 WAL snapshot, active writer/old-client refusal, Unknown/pending refusal, failed backup/cancel/crash/restart invariance, ownership loss, no check-act gap; native and CI evidence |
| S3 — PR A compatibility/model foundation | Approved single-transaction three-table rebuild plus additive employee/profile/tags/preset/audit/receipt models and strict nullable consumers; preserve frozen archive readers | S2 qualified/human-merged or separately approved equivalent proof; explicit schema descriptor/migration/backup and D6 implementation authorization | Nonempty old staff/day/legacy/FullDay/history/sequence, both external triggers, mid-copy/index/commit faults, old-binary refusal, versioned backup Verify; atomic employee+skills and original-ID outcomes |
| S4 — PR A compact Employee workflow | Zero-Crew New Employee, optional Home Crew/number, reusable Tags and copy-on-apply Presets, exact errors/search/month/week read refresh | Qualified model foundation, named UI/save scope; keep as one focused PR A UI slice rather than another maintenance rewrite | Single Save, Unassigned/reassign/unassign, normalization/duplicates, cancellation, real save/reopen/response loss, history/availability unchanged; matching Windows GUI and accessibility scope |
| S5 —175 PR B | Input/Review/Confirm; paste/CSV/TSV/XLSX/templates; selected Create Only atomic batch, dedup/original-key outcomes | PR A human-merged and accepted, separate import approval |10 pasted/50CSV/100–250XLSX, unknown skills explicit consent, duplicate files/numbers, rollback/cancel/reopen and packed parser limits |
| S6 — WorkItem requirements then scheduling integration | Required tag/minimum distinct people; then dated actual-employee skill/count/availability/resource evaluation with explanations | Qualified employee skill model; schema/write design approval for requirements; recommendation contract acceptance. May prepare design alongside S5, not evade its owner release order | Multiskilled distinct counting per tag, missing evidence, overlap, dates, crew/driver/Foreman/Rig/weekend checks, stale evidence and earliest finish/start; no Home Crew or tag-based qualification inference |
| S7 —167 portable qualification | Real runnable app+sidecar/resources ZIP, checksums and bilingual extract-all instructions; exact candidate | Owner's completed-function sequence and independent packaging authorization | Standard-user/no-devtools run, paths/resources, absent/present WebView2 strategy, move/update/restart persistence, privacy, qualified offline conditions; exact-asset owner release approval remains separate |

S3/S4 split storage safety from UX while retaining one atomic Employee aggregate.
Do not split employee creation and required skill/audit/receipt persistence into
independent commits at runtime. If a smaller implementation would break that
atomicity, retain the reviewed foundation boundary instead of creating extra PRs.

### Designs that can proceed now without migration

- Optional Employee Number is text, separate from internal ID; preserve leading
  zeroes and approved normalization/uniqueness direction; name-only similarity
  is human review, never automatic merge/update.
- Tag catalog/search/multi-select and versioned Preset contracts; normalization
  does not imply translated synonyms. Preset applies a copy/union, later edits
  never silently change employee skills/history. Level/Driver/Foreman independent.
- One compact Employee dialog, Unassigned/zero-Crew states, errors, success/read
  refresh, keyboard and exact nullable readers. Design may use synthetic examples;
  no enabled zero-Crew production Save before compatible storage exists.
- Employee receipt/payload/revision/Unknown acceptance contract and WorkItem
  tag/headcount/counting/explanation contract. Do not implement new tables/APIs,
  bulk import or scheduling logic under documentation permission.

## ZIP gate: necessary versus unrelated work

[Owner167 sequencing](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/167#issuecomment-7444737795)
requires qualified human-merged Employee+Skills,175 and real WorkItem skill/
headcount/dated-person recommendation integration before the next downloadable
ZIP. An unchanged old preview recommendation is not that completed integration.
Requirements UI alone also does not satisfy actual scheduling validation.

ZIP packaging/source/version hashes, sidecar lifecycle, persistent data location,
standard-user launch, update/move behavior, WebView2 prerequisites and honest
offline-install limits are essential. Portable application is not automatically
portable user data; zipping NSIS is not acceptable. Customer installation consent,
customer UAT and public publication remain distinct owner decisions.

Do not add formal PDF/Excel, production Publish/Apply, general all-writer online
coordination or complete V1 disaster recovery as automatic prerequisites for the
limited synthetic Preview ZIP. Conversely, do not assert exports/production/
restore work when they remain Disabled. R13/R14/R19 and installation risks retain
their actual states and must be assessed for the exact candidate, not waived by
this plan. Universal no-installer/offline/absent-WebView claims need actual tests.

## Next concrete Codex task and owner decisions

**Immediate: address R190-01 in a new bounded follow-up PR**, because190 was
human-merged during review. Limit it to the state conflict fix/regressions, not
a new broad safety architecture. Owner confirms this named next implementation
scope; human reviews its exact HEAD. No repeated whole-GUI qualification is
requested solely to inflate PASS counts.

**Next planning task:** S1 offline synthetic maintenance eligibility and Employee
Save authority contract. It can be drafted under design authorization. Before
any S2 implementation, owner must explicitly approve:

1. Fresh-only no-prior-WebView lab scope versus used-profile scope; acceptance
   of the distinct lab eligibility argument without declaring A04 passed.
2. Exact worker/native/C0 live-session APIs allowed to change and old-client
   exclusion tests; existing C0 capture cannot be treated as a held permit.
3. Original Employee request/receipt/Unknown restart boundary under conditional
   D6; no DayEditor receipt reuse or automatic replay.
4. Later, a separate reviewed schema/backup registration, three-table migration
   and PR A implementation decision after S2 evidence. No actual version is
   assigned by this document; existing approvals are not requested again.

If any of these cannot be proved at acceptable single-operator scope, stop at
Blocked and let the owner choose scope; do not grow a distributed platform or
relax safety checks. All future matrix executions remain NOT RUN here.

| Final gate | Current decision |
| --- | --- |
| PR190 finite prototype | Already human-merged; Changes requested for R190-01 in a separate bounded correction, then human exact-head review |
| PR A implementation | BLOCKED / not authorized |
| Full database migration / used-profile maintenance | BLOCKED; positive scope/handoff/compatibility proof missing |
| C2-A / complete C2-B | A04 FAIL / not qualified; no general freeze |
| Portable ZIP / customer UAT / production | Not qualified / NOT RUN / NOT APPROVED |

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
No schema/DDL, source/test implementation, C0/153 change, pending cleanup/replay,
130D10/customer data, host setting/restart, merge, Issue closure or Release.
