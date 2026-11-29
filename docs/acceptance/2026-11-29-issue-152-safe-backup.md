# #152 safe consistent backup qualification

Baseline `700b596e203a91737dfa15d64ed21114e5bf316d`; isolated branch
`codex/issue-152-safe-backup`. Design-first commit `45f89a4`.
Engineering evidence only; no customer UAT, production, release or restore approval.
No #130 D10 files accessed. Existing #86/#154 native failures remain separate.

## Scope and evidence rules

See [fresh sources, original L25 figure review and pre-code contract](../design/2026-11-29-issue-152-safe-backup.md).
Only new synthetic roots, fixed `data/rigarus.db`, schema21. FullDayDraft and
LegacyHalfDay remain typed independent records, even with the same integer ID.
Source logical digest covers sqlite_schema, every typed table row and sequences;
integrity and FK checks are separate. No WAL hash substitutes for logical proof.
Raw archives/databases/logs/screenshots stay local under the task evidence root.

## Current matrix (updated after actual execution)

| Case | Status | Evidence and remaining boundary |
| --- | --- | --- |
| B01 WAL snapshot | PASS | Unit: committed uncheckpointed WAL included; complete logical/schema copy matches; main-file hash unchanged. |
| B02 coordination | PASS | Unit: independent SQLite writer blocked by reservation; preexisting writer causes bounded refusal. |
| B03 integrity/schema/profile | PASS | Unit: corrupt source and unknown migration/table refused; immutable profile enforcement retained; no repair/migration. |
| B04 cancel/deadline/exit | PASS | Unit: explicit cancel, deadline and shutdown during verification preserve source/existing archives. Native exit coverage pending. |
| B05 inspect/reopen/verify | PASS | Unit/API: independent reopen, MetadataOnly vs Verified vs Unverified kept distinct. Native pending. |
| B06 no overwrite | PASS | Unit: final collision after manager restart and owned partial collision retain existing material. |
| B07 storage faults | PASS | Constructor-only synthetic write/flush/publish faults and mocked permission/free-space errors fail closed. Not host disk/ACL changes. |
| B08 manifest | PASS | Unit: fields/types/schema/identity/hash changed in independent archive copies rejected. |
| B09 member hash | PASS | Unit: database member mutation rejected. |
| B10 truncation | PASS | Unit: truncated independent archive rejected. |
| B11 duplicates/paths | PASS | Unit: duplicate/colliding/traversal members rejected. No supplied path is extracted. |
| B12 budgets/ZIP metadata | NOT RUN | Existing strict bounds implemented; exhaustive corruption/budget variants pending. |
| B13 path safety | PASS | Windows synthetic junction catalogue refused; no outside file reads. |
| B14 attachments | NOT RUN | Nonempty controlled directory refused. No formal attachment references exist; missing-reference and copy-change scenarios are not implementable here. |
| B15 gate | PASS | Unit/API: default/marker/profile mismatch closed; no path or SQL interface. |
| B16 histories/journals | PASS | Unit rich synthetic source retains typed IDs/schema/history; newly created external recovery fixtures excluded and unchanged. No130D10 access. |
| B17 native create | NOT RUN | Await matching Release + sidecar. |
| B18 native reopen/verify | NOT RUN | Await native execution. |
| B19 native corrupt copy | NOT RUN | Await native execution. |
| B20 native cancel/keyboard/narrow/exit | NOT RUN | Await native execution; partial successes cannot certify composite. |
| B21 qualified offline delivery | BLOCKED | Expired Evaluation VM has no qualified replacement; no offline install/upgrade/OS reboot claim. |

## Outstanding policies and #153 prerequisites

Production encryption, destination/export and retention policies remain Open.
No automatic deletion. There is no attachment/reference model. External recovery
journal/receipt coverage needs explicit reconciliation before a full recovery set
can be defined. #153 must separately design compatibility checks, maintenance,
pre-restore verified safety backup, staged atomic activation and failure rollback;
none is implemented or exercised here. SHA proves content, not authenticity.
