# Employee change planning (#230)

## Design compliance checklist

Baseline `4ba50be4192927ee70bf73e36d9ecb83c66dd66c`. This is a pure domain slice
following #229. The [employee decisions](2026-12-04-issue-169-owner-decisions.md)
and [S1 contract](2026-12-06-issue-169-s1-employee-save.md) define the scope.
The [priority decision](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7502892306)
allows isolated development. #175 remains dependent on qualified PR A.

Sources read on 2026-12-16 UTC. Revisions are the last changes to each file.
Checkout timestamps were 07:41:18–19 UTC, except the #229 design at 07:47:58.
Those timestamps do not establish authority.

| Source | Revision |
| --- | --- |
| AGENTS.md | `880c79b64f058d3f68dd164c84a337e22113392f` |
| docs/DEV-DESIGN-CHECKLIST.md | `d3b9bea778529c47bb502e59914cbdd0100697a0` |
| docs/00-PROJECT-PLAN.md and docs/10-CLIENT-DECISIONS.md | `f03594c6b0eed646826c5dbd410b7e38f4852ca3` |
| docs/09-DELIVERY-PLAYBOOK.md and docs/05-DEMO-ACCEPTANCE.md | `73f5813d37335164dfba9592c3c5171c9fe7bebe` |
| docs/02-ARCHITECTURE.md | `c98e6df34025cdd85500093853a265eb265abc4d` |
| docs/03-DATA-MODEL.md | `b20bd30256334c1284dac3753fbb275b24104ebf` |
| Employee scope | `8ec85d24153b320b812e22e59d1828bd221f5663` |
| S1 employee save | `f5d327e9526398ef22641ef83129ed968a1c90e4` |
| #229 preset planning | `03bd324779a836f9c4c10ecfb50e2a5e9398911a` |

| Requirement | Existing behavior | Planned change | Acceptance |
| --- | --- | --- | --- |
| Optional Home Crew and explicit Level | EmployeeDraft validates scalar values | Reuse scalar validation and check referenced Crew | Null accepted, unknown Crew and invalid values refused |
| Business number | Existing normalization helper | Check normalized uniqueness across active and inactive identities | Own number retained on edit, another employee's number refused |
| Edit identity | S1 requires an exact revision | Validate the supplied snapshot and expected revision | Missing, malformed or stale identity refused |
| Explicit skills | Existing skill selection policy | Copy validated selections and confirmed new names into an immutable plan | Invalid/inactive skills refused, prior selections unchanged |

## Implementation plan

Add a pure planner in `employee_foundation.py` and synthetic tests. The caller
supplies a complete identity snapshot and Crew/tag catalogues. The future
transaction must reread and revalidate them under its lock. No IDs, revisions,
receipts, or database rows are allocated by the planner.

No UI, API, schema, backup, migration, workflow or permission changes are planned.
No visual design is changed, so original UI figures do not apply to this slice.
The existing schema21 behavior and all S3/PR A gates remain unchanged. Missing
or inconsistent snapshot information must fail closed. Client acceptance and
native persistence remain pending.

## Verification

| Check | Result |
| --- | --- |
| New test before implementation | Expected import failure for missing `EmployeeIdentity`. This is a missing feature baseline. |
| Employee change planning | 10 PASS, including empty catalogues, inactive number conflicts, stale revisions, Unicode and the 50-skill limit. |
| Preset planning, preset validation, employee properties | 8, 15 and 14 PASS respectively. |
| Ruff lint and format | PASS using the locked Ruff version. |
| Storage and native acceptance | NOT RUN. No storage or UI is activated. |

Run the tests with `python -B -m unittest discover -s tests -p <test-file>`
from `src/Rigarus.Backend`. The plan is an in-memory value. It does not prove
that a snapshot is complete or current at commit time. The future transaction
must revalidate the full profile, catalogue and revision under its lock.
