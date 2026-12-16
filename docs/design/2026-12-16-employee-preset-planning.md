# Employee skill preset planning

## Design compliance checklist

Follow-up [#228](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/228)
tracks this slice. Baseline `c8471aa80621167e83d24fa0cd4980b2b2bd15a6`. This is a bounded
employee foundation slice. It adds pure rules for preparing a preset change.
It does not activate storage or change the migration gates.

The following sources were read at the baseline. Revisions identify their last
change in Git. Checkout timestamps reflect this checkout and do not establish
decision authority.

| Source | Revision | Relevant section |
| --- | --- | --- |
| AGENTS.md | `880c79b64f058d3f68dd164c84a337e22113392f` | Design First and synthetic testing |
| docs/DEV-DESIGN-CHECKLIST.md | `d3b9bea778529c47bb502e59914cbdd0100697a0` | Checklist and plan |
| docs/00-PROJECT-PLAN.md, docs/10-CLIENT-DECISIONS.md | `f03594c6b0eed646826c5dbd410b7e38f4852ca3` | Employee priority and safety gates |
| docs/09-DELIVERY-PLAYBOOK.md, docs/05-DEMO-ACCEPTANCE.md | `73f5813d37335164dfba9592c3c5171c9fe7bebe` | Engineering and customer acceptance |
| docs/02-ARCHITECTURE.md | `c98e6df34025cdd85500093853a265eb265abc4d` | Domain and storage separation |
| docs/03-DATA-MODEL.md | `b20bd30256334c1284dac3753fbb275b24104ebf` | Schema 21 and history |
| docs/design/2026-12-03-issue-169-employees.md | `8ec85d24153b320b812e22e59d1828bd221f5663` | Preset and tag contract |
| docs/design/2026-12-07-issue-169-foundation-implementation.md | `33192489d565189124d4630c22cf8e3d86c40a3d` | Storage boundary |
| docs/design/2026-12-09-issue-169-employee-preset-parity.md | `6d00204c0a90d13d01478e79ab68c515216d99ca` | Preset application |

The [D1–D6 decision](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7408486493)
confirms normalized names, explicit skills and independent preset copies. The
[employee priority decision](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7502892306)
permits isolated code and pure tests while preserving migration approval gates.
PR #209 already provides employee editing groundwork and #220 repairs preset
application validation. Neither provides preset authoring or storage.

| Requirement | Existing behavior | Planned change | Acceptance |
| --- | --- | --- | --- |
| Reusable preset names | Preset application exists, authoring is absent | Normalize a proposed name using the existing NFC and casefold policy | Equivalent names conflict, distinct names remain distinct |
| Explicit skill membership | Existing skill validation checks active IDs and the 50-skill bound | Reuse that validation for the proposed member list | Invalid, inactive and duplicate IDs are rejected |
| Safe edits | Presets carry revisions, with no change planner | Require the current revision when editing and reject conflicting names | Stale edits and missing identities are rejected |
| Employee independence | Applying a preset copies its members | Return an immutable change plan without modifying existing presets or employee selections | Editing a preset leaves earlier selections unchanged |

## Implementation plan

Add a pure preset planning function and immutable result to
`employee_foundation.py`. The plan contains the proposed name, comparison key,
explicit member IDs and the expected revision. Storage must recheck the revision
and uniqueness in its future transaction. The planner does not allocate IDs or
write records. Add isolated standard-library tests for normalization, conflicts,
revision checks, membership limits and copy behavior.

There are no UI, API, schema, backup, migration or workflow changes. Original UI
figures are not needed for this domain-only change. Employee and preset storage,
native acceptance and production gates remain separately qualified work.
