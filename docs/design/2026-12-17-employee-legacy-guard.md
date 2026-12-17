# Employee legacy writer refusal candidate (#246)

## Design compliance checklist

Baseline `09fcdbdbac8ec01a129bce76964228bfc22b0d16`, fetched December 17,
2026 UTC. #245 merged; #175 remains dependent on a qualified employee
foundation. The repository is public. Preserve unrelated root edits and all
historical worktrees and evidence. This branch is limited to #246.

Read AGENTS, DEV-DESIGN-CHECKLIST, 00/09/02/03/05/10, S1 Employee Save,
#240's schema candidate and #244's receipt proof. Source revisions below are
last-changing commits. Checkout timestamps were checked separately and do not
establish decision authority.

| Source | Revision |
| --- | --- |
| AGENTS and 10 | `575411ee323b6c454f42ce1fe889edfd65704095` |
| DEV-DESIGN-CHECKLIST | `d3b9bea778529c47bb502e59914cbdd0100697a0` |
| 00 | `f03594c6b0eed646826c5dbd410b7e38f4852ca3` |
| 09 and 05 | `73f5813d37335164dfba9592c3c5171c9fe7bebe` |
| 02 | `c98e6df34025cdd85500093853a265eb265abc4d` |
| 03 | `b20bd30256334c1284dac3753fbb275b24104ebf` |
| S1 Employee Save | `f5d327e9526398ef22641ef83129ed968a1c90e4` |
| #240 schema candidate | `7321e151fafed95bd7d44d46f00ea48d63f9b36f` |
| #244 proof | `6c53e1d8c9a87e368209a1e0b9cddb63eeae9115` |

No UI or business-rule change is included. L17/L20 remain the interaction
reference for future UI work. S1 requires legacy scalar writes on a future
employee schema to be refused or routed through the full aggregate transaction.

| Requirement | Current behavior | Proposed candidate | Verification |
| --- | --- | --- | --- |
| Avoid scalar bypass | Legacy EmployeeStore writes Employees independently | Reproduce against an unregistered synthetic schema; propose separate SQL guards | Legacy create/edit refused after guard installation |
| Preserve aggregate transaction | #239 writes employee, skills, audit and receipt atomically | Check exact guard definitions inside its write transaction; scope a connection-local callback to one save | Guarded create/edit, rollback and receipt replay |
| Fail closed | Schema21 has no candidate guard | Reject missing or altered guards and reused callback names | Negative tests, including replacement and post-save writes |
| Preserve trust boundary | SQLite functions can be registered by arbitrary code | Treat the callback as cooperative legacy compatibility only | No claim of protection against hostile writers; no policy changes |

## Implementation plan

Add a separate unregistered SQL-guard candidate and a bounded wrapper around
the existing aggregate transaction. Check the exact trigger definitions after
`BEGIN IMMEDIATE` and before reading or writing the aggregate. The wrapper
requires a fresh caller-owned connection, registers a reserved callback only
for the save, and disables it in `finally`. A missing function fails closed for
old connections. Never change `trusted_schema`; if the runtime disallows the
callback, the save remains blocked. The caller must independently verify the
complete schema and profile. This is not a security boundary against code that
can alter the schema or register functions.

Use disposable synthetic databases and the actual legacy EmployeeStore to
demonstrate the gap and refusal. Keep schema21, the frozen #240 candidate,
routes, migration registration, native execution and all production gates
unchanged. No S3, customer data, product build or release is included.


## Verification and limits

- The actual legacy `EmployeeStore.save` created and edited a synthetic row
  against the unguarded candidate. No employee profile or audit was created.
  This demonstrates a candidate compatibility gap, not a failure in a
  deployed schema21 profile.
- The initial guard module was absent. A subsequent regression exposed an
  identity-change gap for `rowid`, `_rowid_` and `oid` with recursive triggers
  disabled. The trigger now checks every update, including aliases.
- 9/9 guard tests PASS. The combined guard, proof, schema, backup, aggregate
  and legacy employee suites passed 56/56 on synthetic databases. Ruff,
  formatting and static checks are recorded with the PR.
- Guard definitions are checked while the aggregate holds its write
  transaction. A failed save rolls back and disables the callback. Existing
  function names, missing/drifted guards and a stricter `trusted_schema`
  setting refuse. No setting is relaxed.
- The callback is cooperative protection against the existing scalar writer.
  Arbitrary code can register the function or modify the schema. A full
  independently verified schema/profile, reviewed descriptor, old-client
  qualification and native acceptance remain necessary. The proposed guard
  changes the schema fingerprint and has no registered descriptor.
- No product activation, native dispatch, S3, migration, customer data, full
  build or release was run. Full branch CI is NOT RUN.
