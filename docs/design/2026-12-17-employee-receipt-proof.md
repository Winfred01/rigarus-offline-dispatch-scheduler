# Employee original-request receipt proof (#244)

## Design compliance checklist

Baseline `47fe5300cf45588df3912ec76d8ef395c7178566`, fetched December 17,
2026 UTC. #243 is merged; #175 remains dependent on qualified employee
persistence. The repository is public. Preserve the root edits, old worktrees,
and all historical evidence. This is a separate bounded #244 branch.

Read AGENTS, DEV-DESIGN-CHECKLIST, 00/09/02/03/05/10, S1 Employee Save,
A-M1 readiness, #239's store and #242's backup contract. Revisions below are
the last-changing commits. Checkout timestamps were checked separately and do
not establish decision authority.

| Source | Revision |
| --- | --- |
| AGENTS and 10 | `575411ee323b6c454f42ce1fe889edfd65704095` |
| DEV-DESIGN-CHECKLIST | `d3b9bea778529c47bb502e59914cbdd0100697a0` |
| 00 | `f03594c6b0eed646826c5dbd410b7e38f4852ca3` |
| 09 and 05 | `73f5813d37335164dfba9592c3c5171c9fe7bebe` |
| 02 | `c98e6df34025cdd85500093853a265eb265abc4d` |
| 03 | `b20bd30256334c1284dac3753fbb275b24104ebf` |
| S1 Employee Save | `f5d327e9526398ef22641ef83129ed968a1c90e4` |
| A-M1 readiness | `d6b0060fe3183cce7db888ef9775e4191b4b65bc` |
| #239 store | `9cda2279a3ac86a4e1ad67a8d1ccc975f0499185` |
| #242 backup candidate | `fab5447841a86e79fe013d38ef859aba654dcf61` |

No UI or business-rule change is included. The existing L17/L20 interaction
references remain applicable to future UI work. S1 describes a proposed
authority contract. This slice models only its committed-receipt branch.

| Requirement | Existing behavior | Minimal change | Verification |
| --- | --- | --- | --- |
| Bind original request | Store validates canonical request and receipt internally | Provide a bounded, versioned candidate proof carrying the original canonical request and hashes | Reject changed identity, payload, result and unknown fields |
| Resolve lost response | Store can read its immutable receipt; no proof envelope | Wrap the read-only resolver; absence remains Unknown | Commit in a synthetic DB, reopen and resolve without a second save |
| Preserve conflicting evidence | No native reconciliation contract is active | Model first-proof retention and sticky Blocked state | Contradictory or malformed proof blocks; later observations cannot unblock |
| Separate trust from integrity | A hash cannot authenticate a producer | Require independently verified profile and authenticated transport at future integration | No path, dispatch, cleanup or authority is granted by this model |

## Implementation plan

Add a standalone Python proof adapter and pure observation model using the
existing store's request, snapshot and receipt validation. Use strict canonical
ASCII JSON, a 256 KiB request limit and a 1 MiB complete-proof limit. Retain
the original request bytes and result identity; do not derive approval from a
hash or current employee row. The read adapter requires an independently
verified connection/profile. Only its authenticated output may be trusted by a
future caller. No rejected receipt is fabricated when the current store has
none. Missing or unreadable evidence cannot authorize a new save.

Test with new synthetic SQLite fixtures, including restart-style reopen,
malformed/oversized evidence, changed requests and contradictory observations.
No native file I/O, API route, schema registration, migration, UI, real data,
S3 or release is included. Native durable intent, dispatch claim, authenticated
transport and terminal persistence require separate approval and validation.

## Verification

- Initial test import failed because the candidate module did not exist.
  This is a missing-feature baseline. A later test had an incorrect fixture
  helper call; correcting the fixture did not change product expectations.
- 11/11 proof tests PASS, including an actual synthetic commit and reopen,
  query-only resolution, corrupted audit refusal, exact original request and
  edit revision binding, conflict retention and sticky Blocked state.
- Combined focused employee proof, schema, backup and aggregate suites:
  43/43 PASS. Ruff lint and format PASS.
- The prior #242 managed-v1 publication run remains 10 PASS / 14 FAIL, with
  one native junction case excluded. Windows denied the synthetic hard-link
  operation; the cause is unproven. This slice does not retry or change it.
- No authenticated transport, native durable intent, terminal persistence,
  production schema, migration, Windows UI, product build or S3 was exercised.
  Full CI is NOT RUN. Proof bytes contain the original request and must be
  protected as sensitive if a future approved implementation persists them.
