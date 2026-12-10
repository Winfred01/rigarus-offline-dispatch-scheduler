# Issue 216: P06 regression-first repair

Status: engineering verification of pure rules; Draft PR and human review required.

Baseline: `012fda470f875fd607ab88a44176cb94bed04980`. Original PR 217 head:
`e45f3132635647546cf076d2a6b138400635d199` (unmerged). This is a separate product
repair requested by review 6258743856, not a deletion or persistence activation.

## Actual RED / GREEN evidence

- Design first: `b113083add2f25fb13d9efe3480a889164794d79`.
- RED tests: `ddec82ac518af4d9cc66de7d9abab9e04204211c`.
- Minimal repair: `0f8dd9365052fec90ec35abbb14792b5e28b6a6f`.
- Before repair, two actual-source tests failed (2 failures, 0 errors, exit 1):
  selected `(1,)` with preset `(True,)`, and selected `(1,)` with `(1.0,)`.
  Python equality made both invalid raw IDs disappear during deduplication.
- After repair, all 15 new pure tests passed (0 failures/errors, exit 0).
  Every raw member is now validated before deduplication. The 50 limit still
  counts unique valid skills. Valid ordering, messages and preset validation remain.
- Rollback mutation: replacing only the function in memory with the reviewed old
  implementation killed both counterexamples (2 expected failures, exit 1).
  The tested physical product file was not modified by this mutation exercise.
- The original 11 PR 217 tests also passed on its exact clean head and original
  product source. They missed P06; that result is not merge approval.

The actual Windows Python was 3.13.7, assertions enabled, isolated mode, bytecode
writes disabled. All 27 applicable locked dependencies matched `uv.lock` under
Windows markers. No dependency was installed or updated. A local audit harness
imported the real project/test files after blob checks and denied SQLite,
subprocess, socket, ctypes and OS execution calls; no forbidden call was attempted.
Raw local evidence remains outside Git. This is deterministic seeded stdlib
property coverage, without Hypothesis or shrinking claims.

## Measured identities

| File/state | SHA256 |
|---|---|
| Original product | `266cfd04c0253d70ba746cb5184c49315ba32152e1d270cf4dd0b3571eecd4ae` |
| Repaired product | `feeb038673db743315c4d5ee757365c96ef40af35e1d51ed826b78a456ce97b7` |
| Formatted regression module | `2b923e56794c04a8f1b8e01ff1d2e571df305a8f6c35168f0b5e92489781405a` |
| Unchanged lock | `4aeb52907cc12e760e089c1323f1df0894cb21861d46e3ac911cf659f2fec2c9` |

Ruff check and format checks passed on the two Python files. Full CI, native GUI,
Pipe, database, CIM and migration testing were NOT RUN. Commits use `[skip ci]`
because a broad workflow would run tests outside this pure-only slice.

## Limits and preservation

No code deletion is claimed: product change is 5 added / 2 removed physical lines.
The 50% reduction and exhaustive historical bug conversion remain unachieved.
Tests/docs, frozen schemas, migration history, old readers, WPF compatibility,
native evidence and safety gates are not deletion targets without separate proof.

No existing worktree, frozen source, package, Guard, release or diagnostic was
written. The 221 private evidence files were not independently rehashed in this
slice; do not interpret non-access as a new 221/221 verification.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
Descriptor NOT GENERATED; S3-A NOT RUN. Employee persistence remains blocked by its
separate schema and transaction qualifications. Nothing here grants execution.
