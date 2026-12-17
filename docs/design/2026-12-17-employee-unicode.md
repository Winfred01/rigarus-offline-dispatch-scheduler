# Employee text validation (#232)

## Design compliance checklist

Baseline `1a30572f686eae2442c5caf1990635b603818834`, after human merge of
#231. [#232](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/232)
tracks the reproduced input defect. The [employee decisions](2026-12-04-issue-169-owner-decisions.md)
and [change-plan contract](2026-12-16-employee-change-plan.md) remain unchanged.
The current validator accepts an isolated surrogate in employee names, numbers,
skill names and preset names. Strict UTF-8 encoding of those values fails.

Sources read on 2026-12-17 UTC. Revisions identify each source's last change.
Checkout modification times were 2026-12-16 07:41:18–19 UTC for the original
files and 15:55:15 UTC for the change-plan document. They do not establish authority.

| Source | Revision |
| --- | --- |
| AGENTS.md | `880c79b64f058d3f68dd164c84a337e22113392f` |
| docs/DEV-DESIGN-CHECKLIST.md | `d3b9bea778529c47bb502e59914cbdd0100697a0` |
| docs/00-PROJECT-PLAN.md and docs/10-CLIENT-DECISIONS.md | `f03594c6b0eed646826c5dbd410b7e38f4852ca3` |
| docs/09-DELIVERY-PLAYBOOK.md and docs/05-DEMO-ACCEPTANCE.md | `73f5813d37335164dfba9592c3c5171c9fe7bebe` |
| docs/02-ARCHITECTURE.md | `c98e6df34025cdd85500093853a265eb265abc4d` |
| docs/03-DATA-MODEL.md | `b20bd30256334c1284dac3753fbb275b24104ebf` |
| Employee decisions | `e4cc2bf7df6eb56b9c64a5d5b94f5009ccba574a` |
| S1 employee save | `f5d327e9526398ef22641ef83129ed968a1c90e4` |
| Employee change plan | `54eaf37c8efb49c2c683d18bbcc9486993245518` |

| Requirement | Current behavior | Minimal correction | Acceptance |
| --- | --- | --- | --- |
| Saveable employee text | Isolated surrogate code points survive validation | Reject invalid Unicode in EmployeeDraft and shared employee text validation | All surrogate code points refused before persistence |
| International names | Unicode normalization and casefolding already supported | Preserve valid supplementary characters | Valid text still encodes and retains existing normalization |

## Implementation plan

Add pure regression properties first, then adjust the existing validation in
`roster.py` and `employee_foundation.py`. This changes rejection of malformed
text only. No UI layout, API, schema, database, migration, workflow or permission
changes. Original UI figures are not applicable to this domain validation fix.
Existing Crew validation and unrelated text fields are outside this slice.
S3/PR A gates, native qualification and customer acceptance remain unchanged.

## Verification

The JSON-escaped lone-surrogate regression failed on the original code.
After the correction, all 3 Unicode property tests pass. They cover every
surrogate code point in four fields and valid supplementary Unicode scalars.
The 47 related employee planning, preset and normalization tests also pass.
Ruff lint and format checks pass for the changed Python files.

No database, native UI, migration or customer acceptance test was run.
Windows CI is skipped because its PR workflow builds and uploads an offline
installer kit. The existing schema and all authorization gates remain unchanged.
