# Employee aggregate store (#238)

## Design compliance checklist

Baseline `9e10c30a36c96cf55aabd6001b19641e4a35e6d4`, main, inspected
2026-12-17 UTC. #169 is closed, #175 remains open and dependent on qualified
employee persistence. #237 is an unrelated open documentation draft. Root edits,
prior candidates and evidence are preserved. Work is isolated on #238's branch.

Read AGENTS, DEV-DESIGN-CHECKLIST, 00 plan, 09 playbook, 02 architecture, 03 data
model, 05 acceptance and 10 decisions, plus S1 Employee Save and A-M1 readiness.
The source revisions are the last-changing commits below. Checkout timestamps
are not approval dates.

| Source | Revision |
| --- | --- |
| AGENTS | `880c79b64f058d3f68dd164c84a337e22113392f` |
| DEV-DESIGN-CHECKLIST | `d3b9bea778529c47bb502e59914cbdd0100697a0` |
| 00 and 10 | `f03594c6b0eed646826c5dbd410b7e38f4852ca3` |
| 09 and 05 | `73f5813d37335164dfba9592c3c5171c9fe7bebe` |
| 02 | `c98e6df34025cdd85500093853a265eb265abc4d` |
| 03 | `b20bd30256334c1284dac3753fbb275b24104ebf` |
| S1 | `f5d327e9526398ef22641ef83129ed968a1c90e4` |
| A-M1 readiness | `d6b0060fe3183cce7db888ef9775e4191b4b65bc` |

The employee directory layout and L17/L20 interaction contract remain unchanged.
No UI is modified in this storage-only slice. Existing scalar storage cannot save
unassigned employees or skills and must not silently discard aggregate fields.

| Requirement | Existing behavior | Minimal change | Acceptance |
| --- | --- | --- | --- |
| Independent employee | Schema21 requires Home Crew | Add a non-registered aggregate adapter for a candidate schema with nullable Home Crew | Synthetic zero-Crew create and reopen |
| Skill persistence | Pure planner only | Revalidate identities and save confirmed tags and memberships in one transaction | Reopen, reuse tags, rollback on failure |
| Safe edits | No aggregate revision or receipt | Compare revision and bind immutable result to original request | Stale edits and conflicting request reuse refuse |
| Historical evidence | No employee aggregate audit | Append before/after snapshots and receipt atomically | Audit and receipt failure roll back all changes |

## Implementation plan

Implement a connection-scoped adapter that cannot initialize or migrate a
database. A caller must supply an independently verified profile and a
foreign-key-enabled connection to the candidate schema. Reuse existing employee
normalization and planning inside the write transaction. Bind canonical original
request bytes to the request ID and preserve the exact result on replay. Test the
adapter against a deliberately minimal, isolated synthetic SQLite fixture,
including close/reopen and injected failures. The fixture is not a registered
schema descriptor or authorization to migrate a real profile.

Keep existing routes and schema21 behavior unchanged. Production schema SQL,
backup compatibility, native intent/recovery and activation require their own
qualified work. No S3, native process, customer data, product build or release is
run here. All global authority flags remain false and ZIP remains paused.

## Verification and boundary

The new suite initially failed to import the absent adapter. This is a missing
feature baseline, not evidence of a defect in the legacy store. The same suite
now exercises real SQLite on disposable synthetic files, including reopen,
original receipt replay, edits, nullable Crew, normalized tag reuse, stale and
conflicting requests, audit/receipt rollback and missing-schema refusal.

The adapter exposes current aggregate reads separately from original receipt
resolution. A missing receipt remains unknown. It never allocates a Profile,
opens a path, registers a schema or changes the legacy scalar routes. The
fixture's SQL is a candidate for isolated tests only. A verified schema and
profile binding, immutable database constraints, backup compatibility and
native request recovery must be qualified before any application activation.
No current client can use this adapter yet.

An additional regression exposed a real gap in the first candidate. A damaged
receipt and matching damaged audit could pass without validating the snapshot.
The correction checks the exact snapshot shape, scalar types, normalized skills,
original request contents and expected revision before returning a receipt.
The same test now rejects both malformed and well-shaped conflicting snapshots.
The original failed run is retained in this record as 12 PASS / 1 FAIL.

The focused employee suites and Ruff checks passed. Native, migration, full
product CI and customer acceptance were NOT RUN.
