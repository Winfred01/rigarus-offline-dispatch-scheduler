# S1 — Employee aggregate Save and Unknown authority contract

**Proposed design only, conditional-D6 clarification.** Main43de109; no route,
schema/table, native file, UI or business operation is implemented here. This
document complements [offline eligibility](2026-12-06-issue-169-s1-offline-maintenance.md)
and existing [PR A model](2026-12-04-issue-169-migration-review.md). Existing owner
D1–D5 directions and168 acceptance are not reopened.

## Actual gap and operation boundary

Current `roster_api.EmployeeInput` requires a positive HomeCrewId; current
EmployeeStore.save opens its own BEGIN IMMEDIATE, checks Crew and saves scalar
Employee fields. It has no Employee request receipt, aggregate revision or skill
transaction. Existing errors do not establish whether a lost response committed.
DayEditorReceipts prove **FullDayCreate only**, not Employee Save.

Future scope is one Employee aggregate Create or Edit. Delete/Merge, bulk175,
Crew assignment to an actual date, Driver approval, scheduling and Publish are
excluded. Before activation, every writer of this aggregate must use the same
revision/audit/receipt transaction or be refused for that new-schema scope.
Do not silently adapt a scalar legacy PUT by erasing skills. Schema21/default
profiles keep current behavior; no compatibility gate is relaxed now.

## Versioned request, authority and persistence proposals

Proposed fixed submit/resolve operations identify **EmployeeSave**, format1,
Profile UUID and original Request UUID. They are operation names for review,
not activated HTTP/IPC routes or approved schema versions. No arbitrary SQL/path.

| Payload part | Required meaning |
| --- | --- |
| Create | No EmployeeId or expected_revision property; server assigns internal ID. Name and existing explicit Level1–3; nullable optional Home Crew and business Number; explicit scalar flags and skill selection |
| Edit | Exact EmployeeId + positive expected aggregate revision; complete scalar/skill selection, present nullable HomeCrew field; no name-based target lookup |
| Skills | Explicit existing Tag IDs plus separately confirmed pending new Tag names under pinned normalization/version; tags are not certificates/driver consent |
| Preset | Copy of selected skills; optional observed PresetId/version is provenance, not permanent binding or permission to change staff later |
| Business number | Optional text with approved normalization/uniqueness direction and leading-zero preservation; never an internal database ID |

Preserve existing defaults where explicitly applicable (current ForemanEligible
false, Active true); create omission/default and null normalization must be
specified in the DTO version. Preserve raw wire field presence and original
request; empty versus null collections follow the approved Employee contract,
not copied accidentally from DayEditor. No unentered qualification is invented.

Recommend hashing the strict input DTO **before business name/tag normalization**
(apart from the explicitly versioned wire defaults). Keep string contents and
list order recoverable; altered order/content under the same key is not silently
a retry. Backend returns its exact sorted-key/compact/ASCII canonical request
and SHA; Rust validates that canonical input against the retained original and
allowed defaults. Do not require Rust to reproduce Python Unicode casefold bytes
or assume serializers match. Business normalizer/version is independently pinned
and checked in server result validation. This is a new operation's proposed
contract; existing DayEditor hash/receipt semantics remain untouched.

Before dispatch, persist full original Employee payload/Profile/operation/version,
native session/generation and identity digest with exclusive creation, sync and
strict readback. Use an **Employee-specific namespace**, not FullDayIntent or
Draft Apply/Restore journal identities. Reuse reviewed low-level file primitives
only where a separately approved extraction preserves all old formats/tests;
do not create a universal request-coordination service. S2 does not implement
this persistence. Local payloads may be sensitive: no public logs or attachments.

## Atomic server transaction and read-only proof

Retain the earlier D6 proposed engineering envelope for review: at most50 selected
skills,100 catalogue search results,256KiB Save and1MiB proof. These are not new
business defaults or activated limits. Implementation must specify byte accounting
for raw/canonical Unicode and the full native envelope, test boundary cases and
refuse safely; it cannot discard raw request data to fit a hash-only record.

The future registered schema must separately add the reviewed Employee profile,
skill/history and **EmployeeSaveReceipts** model. No schema version number is
reserved here; frozen21/backup-v1 and old archive readers remain unchanged.

One transaction must revalidate Profile, expected revision, Crew if nonnull,
business-number uniqueness, tag normalization/catalogue, explicit new-tag consent
and complete selection; then save Employee/Profile, new Tags, memberships,
append-only audit and immutable receipt together. Do not call the current
independently committing EmployeeStore.save from inside the aggregate operation.
HomeCrew changes never rewrite old Staffing/DayDraft snapshots or actual Crew.
Preset edits never rewrite saved skills. Foreman and dated Driver rules remain
independent; DriverStatus is not assigned from a Tag.

Same original ID+payload returns the original immutable outcome; same ID with
different payload blocks without mutation. A definitive business rejection may
have an atomic Rejected receipt with no Employee/Tag change. Validation before
dispatch may be locally rejected; an HTTP error/Busy/disk error after dispatch
without a verifiable receipt is **Unknown**, not inferred Rejected. Receipt/audit
failure rolls back the aggregate, but the client still requires outcome proof.

The fixed read-only resolver accepts the retained original request and checks
schema/Profile/operation/RequestId, actual stored PayloadSha and ResultJson.
Return only bounded typed original EmployeeId/revision, selected tag snapshots,
normalizer identity and exact result. A current edited employee row cannot stand
in for its original receipt. Hashes bind contents; authentication plus controlled
database receipt authority is separate, not a signature created by SHA alone.

```mermaid
stateDiagram-v2
  [*] --> Editing
  Editing --> DurableIntent: Save once; sync and readback
  DurableIntent --> InFlight: scoped native dispatch claim
  InFlight --> Unknown: timeout or close or lost response
  Unknown --> Unknown: no authoritative receipt; retain original
  Unknown --> CommittedKnown: exact original receipt
  Unknown --> RejectedKnown: exact original rejection receipt
  CommittedKnown --> NativeBlocked: terminal persistence or proof conflict
  RejectedKnown --> NativeBlocked: proof conflict
  CommittedKnown --> ReadRefresh: persist terminal; then read current state
  ReadRefresh --> ReadRefresh: refresh failure; no second Save
```

Freeze for this later operation would cover EmployeeSave only. It cannot inherit
FullDayCreate admission or imply all writers/Stores quiescent. Queue/claim and
late-session behavior need its own bounded acceptance before activation.

## Restart and user-facing outcome rules

Employee durable files are external state, not automatically covered by the old
database-only backup-v1. Later maintenance must inventory them and retain the
matching Profile/receipt relationship; a verified SQLite backup cannot clear
them or establish complete disaster recovery. Format/coverage changes require
separate version approval, not a silent change to old v1 manifests.

- Cancel before dispatch creates no Employee/Tag; preserve any already registered
  local evidence according to its phase. Cancel/close after claim cannot undo a
  possibly committed transaction or justify a new Request ID.
- First and second reopen read the same original, bind exact Profile/session and
  query its authority **without resubmit**. No row/name/number similarity inference.
  Unreadable/unsupported/mismatched source remains Unknown/Blocked.
- Carry forward S0's rule: first valid receipt survives failed native terminal
  persistence; contradictory proofs preserve original authority, explicitly block
  and retain files. Cached terminal evidence is historical until independently
  revalidated. No unknown file deletion, ID replacement or compensating restore.
- Committed plus search/calendar refresh failure retries reads only. Display Saved
  only for the actual confirmed transaction; report later current revision
  separately. Pending recommendation/Available/driver approval never follows from
  saving an employee. Existing one-dialog design remains; no new management app.

## Decisions and dependencies

An approved fresh-schema development lab would not by itself qualify Employee
GUI dispatch. That later flow needs independently verified current Profile/native
caller/session and durable-original routing, with no unaccounted browser journal
or legacy writer bypass. No existing user profile may be adopted through this
design. Store-exclusive A04 and future maintenance of a GUI-used profile remain
separate unresolved qualifications; do not infer either from a saved Employee.

Owner review must confirm this exact Employee-specific durable Create/Edit scope,
canonical-input/result-proof boundary, definitive rejection receipt rule,
legacy-writer/version handling and restart behavior under conditional D6. This
is not another request to approve HomeCrew optional, Tag/Number normalization or
Preset copying already decided. No new policy is activated by the examples.

Actual Employee/Skills code and native tests wait for S2 or separately approved
equivalent maintenance evidence, version/nullable compatibility, explicit S3/PR A
implementation authority and schema approval.175 waits qualified human-merged PR A.
The [future matrix](../acceptance/2026-12-06-issue-169-s1-gate.md) remains NOT RUN.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
