# C2 alternatives — documentation and architecture review

## Executive conclusion

**Ready with conditions for owner architecture review only.** No alternative is
implemented or positively qualified. A04 **FAIL**, full C2-A **NOT READY**;
C2-B, three-table migration, Employee PR A and #175 remain **BLOCKED**. The owner
has accepted T1–T4 in [decision 7434593456](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7434593456).
Do not reopen those decisions or silently substitute a different contract.

Baseline main `5bb822b7d54a7eeaa26f464458aa26c260632a91`; merged PR #185/186.
Design-First plan commit `8fee7d7` precedes this review. This slice reads source,
published references and already recorded evidence; **no probe, native test,
build, database, Store or Runtime execution**. There is no new EXE/build/hash to
claim. Historical package identities stay in their original reports. All future
cases below are NOT RUN; document checks are reported separately.

## Historical evidence retained, not rerun or promoted

[Diagnostic report at its exact recorded head](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/blob/c44b889705772590a788a91e695dd6dc5e96fdaf/docs/acceptance/2026-12-05-issue-169-c2a-diagnostic.md)
uses source `8624704cad7c47fe96094b212605d2c99b055781`, diagnostic EXE SHA-256
`64b59e15b26351daa6b04b5339f6056f3020457ee60a81272386a7fc07600f17`.
This is **historical native evidence**, not a binary tested by this slice.

| Recorded case | Synchronous result | Completed callback | Positive lifecycle | Retained judgment |
| --- | --- | --- | --- | --- |
| Owner occupies A; peer accesses A |0x00000000 |Once, 0x8000FFFF; null Controller |No peer Controller/browser lifetime proved |A04 FAIL; source of generic error unresolved |
| Owner alive; peer accesses free B |0x00000000 |Once, 0x00000000; non-null Controller |Matched browser PID/normal exit |Partial positive control accepted |
| Owner exits; peer accesses released A |0x00000000 |Once, 0x00000000; non-null Controller |Matched browser PID/normal exit |Partial positive control accepted |

Actual Runtime 158.0.4370.45 differs from binding target-product 145.0.3800.47;
there is no causal conclusion. Peer uses the base Controller API; locked wry
prefers ControllerWithOptions if Environment10 is available, with fallback.
The actual Owner branch was not instrumented. This **source-level finding** is
an unexcluded interoperability question for the unsent draft, not a new native
measurement. Reference omissions or general UDF-permission documentation do not
prove this failure is caused by permissions or permit 0x8000FFFF as a success.

## Options and fit for a single-operator offline application

| Option | Benefit | Cost / dependency | Limit and current recommendation |
| --- | --- | --- | --- |
| A — await clarification; retain strict validation | Preserves tested boundaries and avoids incorrect positive claims | External response/timing unknown; migration progress remains blocked | **Recommended now:** prepare owner-reviewed unsent material only. Sending needs separate approval; no repeated probes |
| B — App-Owned Native Admission Guard | Bounded local registry/handle/freeze for current cooperating clients | Bootstrap/IPC/writer catalogue changes and crash semantics require separate design/implementation approval | Useful component of C, not WebView2 exclusion or proof against old/non-cooperative clients; not implemented |
| C — Closed-Store Maintenance | Can reduce live-renderer races and make a held local maintenance session explicit | Requires Store binding, durable request authority, full writer freeze, lifecycle proof and C0 live-session composition | Conditional long-term design; no positive proof now. Does not bypass A04, T4 or old-client gaps |
| D — independent Runtime comparison | Could distinguish a Runtime/version-dependent effect in future | Official provenance, servicing/security, license/distribution, packaging/storage compatibility and exact tuple qualification | Deferred research only; no download/install/switch. Do not pin an old Runtime merely to obtain a desired HRESULT |

For D, a proposal must name Evergreen versus Fixed Version, supported Windows/
architecture, official version/checksum/source, security support and updates,
redistribution terms, isolated UDF compatibility, rollback boundary and paired
measurement criteria. Cargo.lock does not freeze the installed Runtime. No
comparison or Runtime choice is authorized by this document.

The minimum C design is one existing native supervisor, one known pair/window,
one normal sidecar and a future bounded maintenance mode, with explicit request
accounting. No permanent service or multi-host coordination. It is still larger
than an Employee-form change and must remain separate from PR A. If the costs
outweigh product benefit, retain Blocked rather than weaken a gate.

## Risk register and stop rules

| Risk | Evidence / gap | Required disposition |
| --- | --- | --- |
| Generic Controller error mistaken for exclusive ownership | A04 callback differs from strict 0x8007139F | Keep FAIL; no generic HRESULT whitelist |
| Blank renderer key mistaken for resolved requests | C1 lacks full physical/window/request coverage | Unsupported; original pending and IDs preserved |
| Closing browser hides committed-but-unacknowledged Save | Master-data writes lack universal durable receipt | Unknown; no new ID, automatic replay or compensating restore |
| Old/non-cooperative client bypasses cooperative guard | Current C0 is scoped, not arbitrary-client exclusion | Block whole-scope claim; do not assert an app mutex solves it |
| Check-then-act across lease release | Standalone C0 capture releases its live reservation | No report-as-permit; separately approved live-session interface required |
| Handoff from normal sidecar to maintenance worker | Existing code has no continuous cross-process maintenance protocol | Revalidate and retain guards; unaccounted gap blocks |
| Browser exit callback mistaken for future exclusion | Event describes released resources, not prevention of future opens | Require independent ownership/admission evidence; A04 unchanged |
| New bootstrap increases product complexity | No implementation authorization | Staged owner decisions, one bounded prototype only after explicit approval |
| Unknown filesystem/recovery state | No authority to clear/adopt existing state | Preserve; Unsupported/Blocked, no #130 D10 or #153 changes |

These are architectural risks and missing evidence, **not newly reproduced
product P0/P1 defects**. The docs-only review cannot assert absence of latent
defects. Existing UI-stage acceptance, installation qualification, customer UAT
and production approval remain separate.

## Future acceptance design — every case NOT RUN

Prerequisites: P1 separately approved fresh-pair native bootstrap/Store binding;
P2 explicitly authorized durable intent/terminal authority and complete finite
writer freeze; P3 approved held-session C0 interface and maintenance handoff;
P4 independently resolved/owner-reviewed Store-exclusion contract with evidence
(**current A04 still FAIL**); P5 separately authorized native/package environment.
No prerequisite is supplied by this review. A partial one-writer prototype must
not claim P2 complete. Evidence types name the future required level, not a PASS.

| Case | Controlled scenario and expected result | Required evidence | Prerequisite | Status |
| --- | --- | --- | --- | --- |
| CS01 | Normal close and reopen: same physical Store/Profile; new generation, no reused proof | Native lifecycle + identity + first reopen |P1–P5 |NOT RUN |
| CS02 | Browser abnormal exit: missing/abnormal lifecycle invalidates candidate; originals retained | Native callback/handle + durable request inventory |P1,P2,P5 |NOT RUN |
| CS03 | Extra window/instance: reject unless every participant registered and frozen | Native multi-process/window + IPC contract |P1,P2,P4,P5 |NOT RUN |
| CS04 | Non-cooperative old client: unsupported/exclusion unproved means Blocked, not coordinated | Authorized old/current binary pairing + file/DB observations |P4,P5 |NOT RUN |
| CS05 | Concurrent same-Store access: retain strict rejection contract; mismatch cannot pass | Locked API native HRESULT/callback/Controller evidence |P1,P4,P5 |NOT RUN |
| CS06 | Distinct Stores: no identity/request cross-use, matched independent lifecycles | Native pair + profile/store binding contract |P1,P5 |NOT RUN |
| CS07 | Original pending request: block and retain original payload/ID/receipt namespace | Unit/API + native durable-file comparison |P2,P5 |NOT RUN |
| CS08 | Commit succeeds, response lost: Unknown until authoritative resolution; no resubmit/new ID | Controlled native fault + type-specific receipt and SQLite |P2,P5 |NOT RUN |
| CS09 | Store/Profile/directory identity mismatch or reparse escape: reject without scanning unknown data | Native file identity + input contracts |P1,P5 |NOT RUN |
| CS10 | Wrong Origin/partition/window binding: reject renderer claim and revoke session | IPC/Origin contract + real WebView |P1,P2,P5 |NOT RUN |
| CS11 | Native guard abandoned/lost: BootBlocked, no inferred completion | Owned process interruption + first/second reopen |P1,P2,P5 |NOT RUN |
| CS12 | Active SQLite writer/connection: bounded drain/refusal; no false quiescence | API + native connection/lock evidence |P2,P3,P5 |NOT RUN |
| CS13 | SafetyPoint valid but WebView unknown: remain Blocked; backup not authority | C0 contract + native state combination |P1–P5 |NOT RUN |
| CS14 | New write after check: dispatch frozen or generation revoked before use | Paired race injection at native/backend boundaries |P2,P3,P5 |NOT RUN |
| CS15 | Application crash: first and second startup preserve unknown originals; no empty DB/replay | Native interruption + persistent state/digest comparison |P1–P5 |NOT RUN |
| CS16 | New unknown recovery file: preserve, refuse; no clearing or #153 protocol reinterpretation | New owned synthetic fixture + file inventory |P2,P3,P5 |NOT RUN |
| CS17 | Complete read-only maintenance review: data, typed IDs/history/pending unchanged | SQLite full logical/structural comparison + native restart |P1–P5 |NOT RUN |
| CS18 | Standalone capture/nested lease/reacquire attempted: refuse stale proof; no race window | C0 unit/API + native held-handle lifecycle |P3,P5 |NOT RUN |
| CS19 | Queued command/lazy sidecar restart during freeze: reject before effect | Native dispatcher/backend event order + DB comparison |P2,P3,P5 |NOT RUN |
| CS20 | Cancel before/after dispatch: distinguish unsent from unknown outcome; no original deletion | Unit/API + native cancel/close |P2,P5 |NOT RUN |
| CS21 | Unreadable/damaged/oversized metadata, deadline or resource failure: bounded refusal | Contract + isolated native fault |P1–P3,P5 |NOT RUN |
| CS22 | C0/schema21/backup-v1 regressions: verify remains separate from restore/migration eligibility | Python/packaged-sidecar + strict format/identity checks |P3,P5 |NOT RUN |

CS17 must compare Projects/WorkItems/Crews/Employees/Rigs, actual members/notes,
FullDayDraft and LegacyHalfDay with the same integer ID, calendar/availability,
revision/history/DraftVersions/RestoreVersions/receipts and pending files.
Require logical digest and schema/migration identity, integrity_check=ok and
FK violations=0; separately account for intentional synthetic Save setup.
Never substitute row counts or a backup hash for full semantic preservation.
All raw evidence remains local; only sanitized summaries may be published.

## Review checks and evidence boundaries

Review basis: current code and locked dependency source inspection; historical
native records above; official Win32 lifecycle/security/distribution and SQLite
backup/WAL references linked in the [architecture](../design/2026-12-05-issue-169-closed-store-maintenance.md)
and [unsent draft](../design/2026-12-05-issue-169-webview2-upstream-clarification.md).
No new hypothesis is labelled measured. Prior reports/probes/locks remain intact.

Local verification for this slice: strict UTF-8, Markdown local targets/anchors,
staged whitespace/diff, approved-path/privacy and docs-only scope checks. Final
results and exact head/CI are recorded in the PR. No historical test count is
added to a new total; new product/native tests and builds **0**. Existing CI may
run automatically on push/PR; it cannot qualify these future cases.

| Check actually executed | Result / bounded evidence |
| --- | --- |
| UTF-8, conflict markers and Markdown structure | PASS for six changed Markdown files, including four new deliverables |
| Local link targets and heading anchors | PASS,99 references checked; external official/API references separately read, not claimed as99 network tests |
| Staged whitespace and working diff | PASS; only six Markdown paths differ from origin/main; source/probe/Cargo.lock/workflow changes0 |
| Staged repository privacy | PASS,676 tracked index paths; new text additionally checked for user/device paths and secrets |
| Required source revision/read metadata |28 source files recorded locally with last-changing revision, checkout mtime and verification-read UTC; affected-section review, not full security audit |
| Latest baseline CI | [Windows CI287](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47496744786), main5bb822b7,3/3 success; **not this new documentation branch's CI** |
| New native / product tests / diagnostic builds | NOT RUN,0; explicitly excluded by this authorization |

These are document-validation results, not an automated product-test total.
Any later automatic branch-CI status is recorded against its exact head in the PR.

Independent #153 R13/R14/R19 remain NOT RUN. Qualified offline installation,
upgrade and OS restart remain BLOCKED. No host change, customer UAT, production
approval, Release, merge or Issue closure is performed. Current values stay
`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.

## Owner review recommendation

Accept these documents as decision material, not complete C2-A/C2-B or migration
qualification. Review the [new Proposed decisions](../design/2026-12-05-issue-169-next-owner-decisions.md).
No next implementation starts until its named scope is explicitly approved.
