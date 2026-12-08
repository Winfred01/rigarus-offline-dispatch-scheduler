# Experiment A: pure outer-verifier correction acceptance

**Ready for bounded code/design review. No native run or record disposition authorized.**

Owner approval in the current chat permits only pure-test correction and old
release disposition *design review*. See [pre-code checklist and disposition
options](../design/2026-12-07-issue-169-release-readback.md), committed as
`931f8fa` before code. Baseline fetched main:
`80d15e8fe8909e85fbee3329385904acaf49c46a`. Final code HEAD is in the Draft PR.

## Actual change

| File | Scope |
| --- | --- |
| `scripts/ExperimentAReleaseReadback.ps1` | New function-only replacement for the failed outer readback block; bounded strict UTF-8/JsonDocument, six string fields, duplicate rejection and exact byte comparison |
| `scripts/Test-ExperimentAReleaseReadback.ps1` | Explicit synthetic memory-only regression suite; no native child, Pipe, file fixture, Guard, Worker or SQLite |
| Design document linked above | Checklist, proposed block diff, immutable occupied-slot options and future approval sequence |
| This acceptance document | Actual results and limitations |

The original ignored local orchestration script/result/audits are not edited.
The correction is deliberately **not wired into an execution workflow**. It has
no record writer, path parameter, process action, clock or run-authorization
capability. Dot-sourcing only defines functions. A successful observation always
returns `NativeRunAuthorized=false`; no caller is provided that can dispatch.

Frozen driver/helper, strict D-to-C/D-to-owned-Launcher-to-C identity rules,
original Full Pipe assertions, LabOutput and production files are unchanged.
UTC syntax, IDs/hashes, actual owner authority, exact file/environment identity,
time window and supervision budget remain the separate frozen validator's job.

## Executed pure checks

Environment: Windows host with **PowerShell 7.6.9** (pwsh, not Windows
PowerShell5.1); actual check time December8 UTC / December7 local. No new Python
diagnostic process or Python runtime/assertion check was performed.

Command: `./scripts/Test-ExperimentAReleaseReadback.ps1`

**45 PASS / 0 FAIL**. These are PowerShell pure in-memory cases, not Windows
Full Pipe qualification, packaged/native-child tests or database regression.

| Evidence group | Actual result |
| --- | --- |
| Actual old ConvertFrom-Json converts both synthetic UTC strings to DateTime; corrected parser preserves exact strings | PASS; DateTime is observed from parsing, not inserted by a fake |
| Complete byte equality; changed value/date, reordered fields, extra whitespace and equivalent escaped text mismatch | PASS |
| Six required string fields; missing/unknown/case-altered keys, duplicates including escaped duplicate key | PASS |
| Null/numeric/Boolean/array/object values; wrong fixed format/plan | PASS |
| Malformed JSON, invalid UTF-8, excessive nesting, empty/null/oversized bytes | PASS |
| Exact 32768-byte limit, retained copied values after parser disposal | PASS |
| Expired-looking or semantically invalid ID/hash strings cannot produce native permission | PASS as static-only observation; frozen semantic validation still required |
| PowerShell parser checks on both new scripts | PASS, zero parse errors |
| UTF-8, relative documentation links, diff whitespace and staged privacy | Recorded in final PR validation |

Measured script SHA-256:

- Verifier: `1c0d60210078d358709c7cacb513cf8f96c7d286a4727c734b29feb25f7b8da5`.
- Pure tests: `1b470184f20b9a7d249055f670a3317e528b02163aa663602304e1a2a54a3a8c`.

Local full CI/discover/build/restore/native tests: **NOT RUN**, deliberately
excluded by this pure-test authorization. Commit skip markers prevent normal CI
from running its real Pipe/database suite; no workflow or assertion is changed.
No CI PASS is claimed for this correction. Any provider skip/pending status is
reported separately in the Draft PR, never inherited from earlier CI.

## Read-only preservation verification

Actual post-correction hashes matched **14/14 frozen sources, 14/14 Python
support files, 2/2 Launcher/Base images and 221/221 historical evidence files**.
Frozen source remains `962c2293783e8133e43d299ea4b97313e8c31139`, clean.
Both old Guard records remain unchanged. Existing user README/design edits in
the root worktree are preserved. Raw paths/logs/records stay local and ignored.

| Record | Actual retained SHA-256 |
| --- | --- |
| freeze.json | `89013a532c1afdc862588ceee795e90a57bb64b9032393f6c8072b6c969d4fff` |
| release.json | `26f44b1e7438b5809c98b4476194ac328b71ee1b0edf56ac08fbd31793f58f70` |

No release edit, replacement, renewal, move, delete, successor record or new
Guard occurred. `.local/experiment-a-7500593368` is still absent. This does not
revive the stopped workflow's authority. Old run remains **INCONCLUSIVE / Full
Pipe NOT RUN**, with zero driver/diagnostic Popen/Full Pipe entries. The raw
`release_created=false` flag is preserved and separately explained in the design;
no historical result or report was silently repaired.

## Disposition recommendation and remaining approval

**Retain the expired occupied slot in place.** No disposal action is needed or
authorized now. If the owner later wants another experiment, first approve a
bounded successor *design/implementation* with a fixed new binding, explicit
links to the old immutable records and fresh source review/freeze. Actual record
creation/run requires a later distinct approval. Reusing old Run ID7500593368,
editing its window, renaming/removing its release or silently rotating IDs is
not an approved solution. See the design's comparison and approval sequence.

No new product P0/P1 was demonstrated. The confirmed outer preparation error is
corrected in an isolated pure helper; actual workflow integration/native behavior
remain **NOT RUN**. No new experiment or data risk is asserted resolved.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
CI337 FAIL/unclassified,344 CANCELLED,347 FAIL, A/A-P1 INCONCLUSIVE, A04 FAIL,
B19/B22 BLOCKED and S3 failure remain unchanged. Descriptor NOT GENERATED,
S3-A NOT RUN, experiment B/PR A/175/auto-scheduling/ZIP independently gated.
Human review is pending; no automatic merge, Issue closure or Release.
