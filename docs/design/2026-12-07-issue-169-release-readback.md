# Experiment A: outer release readback correction and occupied-slot review

## Design Compliance Checklist

- Approved slice: owner chat approval following [the stopped run report](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7501447839): pure-test correction of the outer PowerShell verifier and design review of safe disposition of the old release. No native rerun, record replacement or relaxed safety gate.
- Checked at 2026-12-08T01:21Z (December 7 local). Fetched main: `80d15e8fe8909e85fbee3329385904acaf49c46a`; no open PRs at inspection. PR206 is merged. An isolated branch preserves unrelated root README/design edits and the frozen worktree.
- Live #169 comments were read through the stopped-run report; the new approval is the owner's current chat, not a fabricated new GitHub authorization ID.
- Readable references, last-changing revisions: project plan `f03594c`, delivery playbook `73f5813`, architecture `c98e6df`, data model `b20bd30`, acceptance overview `73f5813`, decisions `f03594c`, Design-First checklist `d3b9bea`, [activation acceptance](../acceptance/2026-12-07-issue-169-a-activation.md) `962c229`. Checkout timestamps were observed on December 8 at 01:20Z; timestamps establish neither authority nor source identity. Relevant source sections: offline single operator, human merge, synthetic evidence, independent engineering/native/production gates, schema21 unchanged, fixed record admission.
- Inspected frozen authorization helper, original local outer script, supervisor result and separate read-only JSON audit. UI figures are not applicable: no UI/domain/API/storage change.

| Requirement | Authority / implementation before this change | Preserved contract / planned evidence |
| --- | --- | --- |
| Correct timestamp type handling | Approved; outer verifier incorrectly rejects its own strings | Parse JSON string kinds without PowerShell date coercion; synthetic pure tests |
| Immutable release and historical evidence | Confirmed; old release exists and Guard is absent | Read-only hashes before/after; no writer, renamer, launcher or cleanup capability |
| Native execution | Not authorized in this slice | No invocation, Guard, Pipe, Worker or database tests |
| Safe old-slot disposition | Design review only | Options and exact future owner decisions; no disposition action |

## Implementation Plan (before code)

1. Add `scripts/ExperimentAReleaseReadback.ps1`: function-only, in-memory UTF-8 byte readback verification using System.Text.Json. Compare bytes exactly, reject malformed/oversized/duplicate/unknown/non-string fields, preserve UTC strings, dispose parser resources. Return a narrow readback observation, never a run permit. No path input, I/O, process action or clock/authorization substitute.
2. Add `scripts/Test-ExperimentAReleaseReadback.ps1`: explicit synthetic, in-memory regression cases including the old ConvertFrom-Json timestamp failure. No Pester installation, Python invocation, native child or database. Do not wire it into CI or alter frozen code.
3. Keep the local failed orchestration script untouched as evidence. The new function is a reviewed replacement for that failed block only; it is not connected to a runnable workflow. Any future integration must retain the original frozen native validator, exclusive creation, flush/readback, freshness checks, identities and strict native assertions.
4. Document occupied-slot options below and record actual pure-test results in a separate acceptance report. Run PowerShell parser, UTF-8, diff and staged privacy checks. Commit/push this focused test-only Draft PR with a CI skip marker: ordinary full CI includes currently prohibited native/database tests. No dependency restore or product build is needed for this script-only change.

## Confirmed error and evidence boundaries

The outer script used `ConvertFrom-Json -AsHashtable` and then required every value to be `[string]`. The saved read-only audit proves all six JSON fields have kind String, but PowerShell converted both UTC timestamp fields to DateTime. This is a preparation-script defect, not evidence of a frozen product failure. The raw supervisor's `release_created=false` was assigned after the failing check; physical exclusive creation, flush/close and byte readback preceded it. Preserve that raw report, with this separate interpretation.

Original workflow result remains INCONCLUSIVE / Full Pipe NOT RUN: zero driver invocations and zero diagnostic child launches. Guard `.local/experiment-a-7500593368` is absent. Absence does not revive authorization or justify a retry. Python runtime/assertion flags and native cleanup were not newly observed.

| Retained record | SHA-256 |
| --- | --- |
| freeze.json | `89013a532c1afdc862588ceee795e90a57bb64b9032393f6c8072b6c969d4fff` |
| release.json | `26f44b1e7438b5809c98b4476194ac328b71ee1b0edf56ac08fbd31793f58f70` |

Freeze source is `962c2293783e8133e43d299ea4b97313e8c31139`; freeze owner ID7478868548 and expired run ID7500593368 remain distinct. The old window was 2026-12-08T01:01:31Z through 01:11:31Z. No extension, replacement or reissue is authorized.

## Old release.json: safe disposition design, NOT executed

| Option | Safety / cost | Recommendation |
| --- | --- | --- |
| Retain occupied slot permanently, no further run | Preserves all raw evidence and current fail-closed behavior; cannot complete the experiment | Default now; requires no new action |
| Retain old slot in place; design a new immutable, explicitly owner-approved successor plan/slot | No overwrite/move/delete of old evidence; requires a reviewed test-only fixed-slot binding change, new source review/freeze, explicit run approval and one-shot policy | Preferred only if owner wants a future experiment; not a silent random ID rotation |
| Archive/move/delete old release and reuse the old slot | Removes the existing duplicate-attempt barrier, risks reviving old authority and breaks the fixed occupied-slot invariant | Not recommended or authorized; no implementation supplied |
| Resume against the expired release or edit timestamps/Run ID | Violates freshness, no-retry and immutable-record conditions | Reject |

A successor is a *new* owner decision, not continuation under7500593368. It must explicitly acknowledge the stopped workflow and preserve the original INCONCLUSIVE result, raw supervisor discrepancies and all historical evidence. Keeping an archival copy alone cannot substitute for the old slot remaining occupied. Existing frozen driver only accepts the old fixed plan/slot; a second slot cannot be used by passing an arbitrary path or environment override.

### Future approval sequence, if requested

1. Owner decides whether to abandon further execution or authorize **design/implementation only** of a bounded successor fixed-plan binding. This PR authorizes neither action nor new records.
2. If approved separately: review the exact source/outer-script diff and pure tests, measure all source/Python images/support/old Guards/221 historical evidence again, and freeze a precisely identified successor. Do not substitute latest main or modify the original frozen worktree/records.
3. A distinct explicit run decision must name the exact new plan, immutable record locations, code/freeze hashes, environment, one diagnostic Popen, original strict assertions and stop rules. Independently re-read authority/revocation and duplicate-task state. Old Run ID cannot be reused.
4. Only that later grant can permit exclusive creation of successor records/Guard and one execution. No cleanup, renewal, second attempt, alternate configuration or inferred grant on failure. Unknown state stops.

New approval must specify how old and successor records are linked (original plan/run/freeze IDs and raw record hashes), while the old slot and evidence remain unchanged. No arbitrary path/SQL/process interface, altered LabOutput or1168 whitelist is needed or permitted.

## Remaining gates

Pure readback verification establishes only that the caller-supplied bytes match a bounded static string schema. It cannot establish owner consent, file/parent identity, sync durability, freshness, Python identity, native ownership, I/O completion or permission to run. Those remain separate, unchanged checks.

The reviewable replacement for the failed outer block is the following; it is
**not applied to the original local evidence script or any execution path**:

```diff
- $parsed = $text | ConvertFrom-Json -AsHashtable
- foreach ($key in $release.Keys) {
-     Need ($parsed[$key] -is [string] -and $parsed[$key] -ceq $release[$key]) 'Release field mismatch'
- }
+ $null = Assert-ExperimentAReleaseReadback -WrittenBytes $raw -ReadbackBytes $readback
```

The helper retains the six-field schema and byte equality, and additionally
refuses duplicate keys, malformed UTF-8 and bounded-parser failures. It performs
no UTC/ID/hash *authority* validation; the existing frozen validator must still
perform those checks, including its time window. Successful static validation
of an expired-looking synthetic record never makes it executable. Future
supervisor reporting should separately record exclusive creation, sync/close,
byte readback and schema verification; the old raw false flag stays unchanged.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
CI337 FAIL/unclassified,344 CANCELLED,347 FAIL, A/A-P1 INCONCLUSIVE, A04 FAIL,
B19/B22 BLOCKED and S3 failure remain historical facts. Descriptor NOT GENERATED;
S3-A NOT RUN; experiment B/PR A/175/auto-scheduling/ZIP remain independently gated.
