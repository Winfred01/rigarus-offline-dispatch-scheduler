# Fresh nullable employee schema candidate (#248)

## Design compliance checklist

Baseline `d8b10249ab60aebe5502f78901c4a3224b1e6a2f` from main, December 18,
2026 UTC. The original workspace and historical candidates remain untouched.
The repository is public. #247 is merged; #175 remains dependent on a qualified
employee foundation. #169 production gates remain closed.

Read AGENTS, DEV-DESIGN-CHECKLIST, 00/09/02/03/05/10, S1 Employee Save,
the S3 schema inventory, and #240/#242/#246 candidates and tests. Source revisions
below are last-changing commits. Checkout mtimes were checked separately on
December 18 UTC and do not establish approval authority.

| Source | Revision |
| --- | --- |
| AGENTS / 10 | `575411ee323b6c454f42ce1fe889edfd65704095` |
| Checklist | `d3b9bea778529c47bb502e59914cbdd0100697a0` |
| 00 | `f03594c6b0eed646826c5dbd410b7e38f4852ca3` |
| 09 / 05 | `73f5813d37335164dfba9592c3c5171c9fe7bebe` |
| 02 | `c98e6df34025cdd85500093853a265eb265abc4d` |
| 03 | `b20bd30256334c1284dac3753fbb275b24104ebf` |
| S3 inventory | `f2f7d73d14e9094c63c9c022a9b1e7aacbcc0418` |
| S1 | `f5d327e9526398ef22641ef83129ed968a1c90e4` |
| #240 | `7321e151fafed95bd7d44d46f00ea48d63f9b36f` |
| #242 | `fab5447841a86e79fe013d38ef859aba654dcf61` |
| #246 | `51de1875eebe5c0d4949b8842bac5e31b77d3f2b` |

| Requirement | Existing behavior | Planned change | Acceptance |
| --- | --- | --- | --- |
| Optional Home Crew | Schema21 requires it in three tables | Provide final CREATE literals for fresh synthetic fixtures only | Create without Crew, assign and clear Crew |
| Preserve history | Staff and Day Draft members store their own snapshots | Preserve all other constraints and stored values | Editing a person leaves both historical snapshots unchanged |
| Atomic save | #240 and #246 provide separate candidate tables and guards | Compose them only in disposable tests | Receipt replay, legacy refusal and rollback |
| Backup identity | #242 requires a pinned exact schema | Test-only fingerprint for the composed fixture | Old fingerprint refuses; synthetic v2 round trip verifies |

No UI or business defaults change. L17/L20 remain the UI reference. The reviewed
S3 inventory specifies the final column definitions. The historical S3 execution
and production upgrade remain separately gated.

## Implementation plan

Add three final-table SQL constants without an executor or registration. Build
only fresh synthetic databases in tests using the constants and #240/#246.
Exercise the existing aggregate, receipt and v2 codec on independently pinned
test data. Test that old fingerprints fail and historical snapshots survive
edits. Do not alter schema21, existing readers, routes, workflows or frozen
candidates. No existing database rebuild, migration runner, schema version,
production descriptor, native dispatch, S3-A, customer data or release is
included. Full product builds and native acceptance remain outside this slice.

## Verification

- Initial RED was a missing candidate module. This establishes the missing
  implementation baseline, not a defect in schema21.
- 3/3 new tests PASS. Exact normalized SQL differs only in the three intended
  `HomeCrewId` nullability clauses. Fresh synthetic creation, assignment and
  clearing preserve both historical member snapshots and their immutability.
- A fresh synthetic database exercises receipt-failure rollback, guarded save,
  original proof, old-fingerprint rejection and v2 archive/extraction/verification.
  The fingerprint is calculated only for the test fixture and grants no approval.
- Combined focused employee suites: 59/59 PASS. Ruff lint and formatting PASS.
  No existing database was upgraded. Test-only substitution affects CREATE
  statements during fresh fixture initialization, and is never registered.
- Native qualification, production schema/descriptor, S3-A, migration, full
  product build and release remain NOT RUN. The historical managed-backup
  hard-link access-denied result remains unresolved and was not retried.
- Windows `dotnet restore Rigarus.sln --locked-mode` returned exit 1 during
  restore graph evaluation with zero reported errors. Diagnostic output included
  missing workload locator directories; the cause is unconfirmed. Dependent
  .NET format/build/test were NOT RUN. No SDK or permissions were changed.
