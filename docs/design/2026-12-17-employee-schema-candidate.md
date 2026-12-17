# Employee additive schema candidate (#240)

## Design compliance checklist

Baseline `1489e63a7c288fb68944d2601a32e2208ba496bc`, inspected December 17,
2026 UTC. #239 and #237 are merged. #175 remains dependent on a qualified
employee foundation. Repository visibility is public. Unrelated root edits and
historical evidence are preserved. Work is on a separate #240 branch.

Read AGENTS, DEV-DESIGN-CHECKLIST, 00 plan, 09 playbook, 02 architecture, 03 data
model, 05 acceptance, 10 decisions, A-M1's proposed entity contract and #239's
adapter and tests. Source revisions below identify their last changes. Checkout
timestamps were inspected separately and do not confer approval.

| Source | Revision |
| --- | --- |
| AGENTS and 10 | `575411ee323b6c454f42ce1fe889edfd65704095` |
| DEV-DESIGN-CHECKLIST | `d3b9bea778529c47bb502e59914cbdd0100697a0` |
| 00 | `f03594c6b0eed646826c5dbd410b7e38f4852ca3` |
| 09 and 05 | `73f5813d37335164dfba9592c3c5171c9fe7bebe` |
| 02 | `c98e6df34025cdd85500093853a265eb265abc4d` |
| 03 | `b20bd30256334c1284dac3753fbb275b24104ebf` |
| A-M1 readiness | `d6b0060fe3183cce7db888ef9775e4191b4b65bc` |
| #239 adapter and tests | `9cda2279a3ac86a4e1ad67a8d1ccc975f0499185` |
| Schema registry | `52de88bc1af3b26b9a084445d65e9fdb0364c103` |

No UI changes are planned. The existing employee directory and L17/L20 design
remain the interaction reference. No new business defaults are selected.

| Requirement | Current behavior | Minimal change | Acceptance |
| --- | --- | --- | --- |
| Exact additive SQL | #239 uses a simplified test fixture | Provide fixed, reviewable candidate statements | Run on owned synthetic SQLite only |
| Historical integrity | Fixture guards are incomplete | Constrain keys, versions and JSON; prohibit audit/receipt edits and replacement | Update/delete/replace and duplicate attempts refuse |
| Employee persistence | #239 expects candidate tables | Exercise its actual save/read/resolve against the candidate | Reopen, replay and rollback |
| Compatibility | Schema21 has a frozen registry and backup format | Leave both unchanged | Existing schema21 remains valid; unregistered objects are rejected |

## Implementation plan

Add a constants-only SQL candidate module and isolated tests. Use the approved
normalizer identity and binary comparison of its stored keys. Keep the exact
candidate unregistered, with no migration runner, schema number or app route.
The fixture's nullable Employees table is synthetic and does not stand in for
the separately qualified three-table rebuild. Test append-only constraints even
with recursive triggers disabled, including SQLite's `INSERT OR REPLACE`.
Verify schema21 rejection using a newly created synthetic database. Do not alter
the frozen registry, backup reader, S3 runner or existing profiles. The candidate
SQL and any future registered descriptor still require review before activation.

No S3, native, customer-data, product-build, ZIP or release operation is included.
Backup v2, native intent/recovery and Windows acceptance remain independent work.

## Candidate and verification

The candidate contains 30 statements. SHA256 of the ASCII JSON array of the
exact statements, serialized with `ensure_ascii=True` and compact separators,
is `be8869329584b7dc947f2b9ef1449cef3d5c75d7b0ff7555a813de7b3058f0a3`.
This is a review fingerprint, not an approved schema or S3 descriptor.
Keys are compared as stored binary text; the application owns the pinned
Unicode normalization. The candidate includes append-only audit/receipt guards
and explicit collision guards for SQLite replacement statements.

The initial test import failed because the candidate module did not exist.
A later test found that SQLite TEXT affinity alone accepted BLOB catalogue
values. Explicit text checks fixed the two failing subcases. The final suite
passes 9 candidate tests, including the #239 adapter, reopen, rollback, immutable
history, replacement attempts and frozen schema21/backup-v1 rejection. The
13 aggregate tests and 71 related employee tests also pass with SQLite 3.50.4.
Ruff, formatting and staged privacy checks are recorded in the PR.

The v1 metadata check succeeds on a fresh synthetic schema21 database and
rejects its in-memory copy after candidate tables are added. No backup-v2
reader or registered descriptor is supplied. The fixture does not rebuild the
three nullable tables, qualify old clients or activate application writes.
