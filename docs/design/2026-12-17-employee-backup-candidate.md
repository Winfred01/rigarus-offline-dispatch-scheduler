# Employee backup-v2 candidate (#242)

## Design compliance checklist

Baseline `19571af0d8cccbf9086b8c79b7418ebf6a1f06c1`, inspected December 17,
2026 UTC. #241 and #239 are merged. #175 remains dependent on qualified
employee persistence. The repository is public. Root edits and prior evidence
are preserved on a separate #242 branch.

Read AGENTS, DEV-DESIGN-CHECKLIST, 00, 09, 02, 03, 05, 10, the employee schema
candidate and A-M1 backup contract. Inspect the frozen v1 codec, registry,
snapshot verifier and managed backup writer. Last-changing revisions are below.

| Source | Revision |
| --- | --- |
| AGENTS and 10 | `575411ee323b6c454f42ce1fe889edfd65704095` |
| DEV-DESIGN-CHECKLIST | `d3b9bea778529c47bb502e59914cbdd0100697a0` |
| 00 | `f03594c6b0eed646826c5dbd410b7e38f4852ca3` |
| 09 and 05 | `73f5813d37335164dfba9592c3c5171c9fe7bebe` |
| 02 | `c98e6df34025cdd85500093853a265eb265abc4d` |
| 03 | `b20bd30256334c1284dac3753fbb275b24104ebf` |
| A-M1 readiness | `d6b0060fe3183cce7db888ef9775e4191b4b65bc` |
| #241 candidate | `7321e151fafed95bd7d44d46f00ea48d63f9b36f` |
| v1 codec and registry | `52de88bc1af3b26b9a084445d65e9fdb0364c103` |

No UI or business-rule change is included. Original L17/L20 interaction
references remain applicable to later UI work.

| Requirement | Existing behavior | Change | Verification |
| --- | --- | --- | --- |
| Preserve old backups | v1 is fixed to schema21 | Leave v1 and registry unchanged | Read v1; reject v2 in v1 |
| Bind new backups | v1 cannot describe candidate tables | Add a separate candidate codec requiring a fixed, independently supplied schema descriptor | Reject wrong version, migration history, schema hash and profile |
| Verify actual data | Existing writer verifies the extracted database | Provide bounded streaming archive handling and separate exact database metadata verification | Round-trip synthetic snapshot and reject altered content |
| Preserve safety | Managed paths, authorization and recovery are separate | No path creation, publication, restore or registration | Reject unsafe archive shapes and nonempty outputs |

## Implementation plan

Add a candidate-only codec with strict v2 metadata, archive streaming and an
explicit database verification step. It accepts caller-owned streams and
connections, never discovers or approves a schema from the input. The caller
must supply a separately frozen `Schema`, an exclusive empty output, pinned
source and a controlled scratch database. An extracted archive is not verified
until the database metadata is independently checked. Existing v1 code and
managed backup activation remain unchanged.

Tests use a newly created synthetic schema21 copy plus #241's SQL and a test-only
migration marker. Its deliberately fictitious version and fixed fingerprint do
not reserve a production schema number or represent the S3 nullable rebuild.
Test corruption, unsafe ZIP entries, identity mismatches, v1 compatibility and
bounded outputs. No migration, restore, S3, native execution or release is run.

## Verification and limitations

- The initial candidate test could not import the absent candidate module.
  This is a missing-implementation baseline. It does not prove a defect in v1.
- Candidate backup and schema tests passed 19/19. The isolated employee
  aggregate store tests passed 13/13. The new backup tests include a readable
  v1 archive, strict version separation, wrong descriptors and identities,
  tampered data, conflicting local headers, duplicate JSON keys, compression,
  unsafe names, nonempty outputs and interrupted writes.
- A separate managed v1 backup regression run had 10 passes and 14 failures.
  Its native junction test was excluded. The failed jobs reached the existing
  publication step and returned `BACKUP_FAILED`. A minimal synthetic local
  hard-link check returned `PermissionError`, Windows error 5, both with and
  without the existing pin. The cause of the access denial is unproven. No
  permissions, policy or v1 code were changed. Managed publication remains
  unverified in this environment and needs a separately authorized, supported
  Windows test environment before qualification.
- The candidate never registers a schema or backup format and has no managed
  publication or restore path. No customer data, migration, product build,
  native acceptance, S3 or release was exercised. Full CI was not run.
