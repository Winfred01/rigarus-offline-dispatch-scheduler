# C2-B bounded prototype — owner approval sheet, NOT APPROVED

## Existing authorization

T1–T4 remain effective under [owner comment7434593456](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7434593456).
PR #187 is merged, but its Proposed CS-D4 was not an implementation grant.
The current task authorizes design/source review/document checks and a Design-only
Draft PR. **No explicit limited C2-B release found at this inspection.** This
sheet is proposed decision text, not a statement that the owner has approved it.

Review [the one-operation contract](2026-12-05-issue-169-c2b-full-day-intent.md)
and [future acceptance matrix](../acceptance/2026-12-05-issue-169-c2b-full-day-gate.md)
before deciding. Engineering recommendation: **Ready with conditions**.

## Decisions requiring explicit owner acceptance

| Item | Exact proposed approval | Current status |
| --- | --- | --- |
| B-D1 — limited T4 release | Implement only existing receipt-backed Full Day Draft Create, one new synthetic Profile/owned native test instance; production default off |NOT APPROVED |
| B-D2 — file/retention contract | New native-only intent/attempt/terminal format under owned fixture directory; full original payload, create-new/sync/readback, no original cleanup or auto replay; specified bounds |NOT APPROVED |
| B-D3 — freeze semantics | Final native transport claim is linearization. Freeze rejects all unclaimed/new work; previously claimed work may send/commit and must settle. Frozen is scoped, never all-writer quiescence |NOT APPROVED |
| B-D4 — exact receipt proof | Synthetic-only read-only resolve-create API uses existing PayloadSha/ResultJson and current canonicalization; no schema/hash/transaction changes, no auto-submit |NOT APPROVED |
| B-D5 — native and GUI boundary | Native-core tests separately authorized; GUI tests require trustworthy fresh Store/Origin binding or remain Blocked. No A04 bypass or production bootstrap change |NOT APPROVED |
| B-D6 — narrow source scope | Only the source/test components listed in design section7; C0 sustained-lock interface, existing Draft Journal/Apply/Restore and153 untouched |NOT APPROVED |

## Suggested precise implementation authorization text

“I explicitly release T4 **only for B-D1–B-D6's bounded FullDayCreate prototype**
and the exact source/test list in the reviewed design. I approve native durable
intent-before-dispatch, the stated freeze claim boundary, read-only hash-bound
receipt proof and Unknown/restart preservation on one fresh owned synthetic
Profile/instance per isolated run. This is not a universal writer coordinator.

I authorize a separate `codex/issue-169-c2b-full-day-prototype` product branch,
ordinary scoped coding/tests/build/CI/native qualification and Draft PR, with
source/package identities and synthetic data only. Missing real Store binding
keeps dependent GUI cases Blocked; no new Store/bootstrap architecture is implied.
Test-only fault controls must be confined to newly owned fixtures and the one
operation, not general production fault injection.

I do not authorize new Schema, migration, C0 interface changes, C2-A error-code
relaxation, production Full Day/Apply/Restore/Publish, PR A,175, customer data,
automatic retry/rollback/unknown cleanup,130D10,153 protocol changes, Runtime or
host changes, Microsoft contact, automation changes, merge or Release.
`migration_allowed=false`, `preparation_allowed=false`,
`Verified Quiescent=false` remain mandatory.”

This is a **draft to approve or amend**, not an actual authorization. Approval of
this documentation PR alone, or a general acceptance of architecture principles,
must not be recorded as that implementation release.

## Stop / return-to-owner rules

- If exact request/receipt hashing cannot be proved without altering existing
  semantics, stop; do not use result similarity or changed Schema as a workaround.
- If actual freeze requires a different dispatch boundary, client transport,
  C0 interface, product startup/store permissions or broad master-writer changes,
  stop for a revised slice rather than enlarging this PR.
- If a paired Store/native caller cannot be established for GUI tests, retain
  Blocked. Native-only results cannot stand in for GUI qualification.
- If original unknown files/requests would require adoption, clearing, replay or
  recovery, refuse. Do not resolve old uncertain commits by creating a new ID.

After any future product PR, require independent human review and applicable
qualification. Even a PASS prototype cannot unlock full C2-B, Closed-Store
Maintenance, migration, employee/skills or bulk import.
