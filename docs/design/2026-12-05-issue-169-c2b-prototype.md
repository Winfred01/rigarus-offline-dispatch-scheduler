# C2-B bounded implementation checklist and plan

## Design Compliance Checklist — before code

Main fetched `1aa17cd9c9519252e4217d79e96e1b786bec06ab`; PR188 human-merged.
[Owner7436062428](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7436062428)
explicitly approves B-D1–B-D6. Earlier NOT APPROVED/T4-blocked design entries are
historical for this **one** prototype; no repeated approval is requested.
Branch `codex/issue-169-c2b-full-day-prototype`, isolated worktree; dirty root
README/untracked documents preserved. Source/checkout/read metadata stays local.

Reread AGENTS, Design-First, current plan/playbook/decision sections; approved188
intent/file/API/freeze contract, approval sheet and24-case matrix; affected
architecture/data-model and C0/C1 evidence; current editor state/UI, main/sidecar,
native Draft Journal, Python API/store/receipt transaction and sidecar launcher.
No new layout; existing Dialog/buttons/status style reused. Original UI figures
not inspected in this component slice; no claim of a new UI-design comparison.

| Requirement | Preserved contract / code action |
| --- | --- |
| Before dispatch | Complete original Create; native exclusive write/sync/readback; no existing id/revision |
| Freeze | Short state lock, no I/O/network inside; final sidecar-slot claim; queued/deadline checks |
| Outcome | Existing immutable receipt/hash; new fixed read-only synthetic proof; Unknown retained |
| Files | Fresh owned fixture only, no reparse escape/overwrite/deletion; session identity, exact payload |
| Compatibility | Existing submit/hash/GET/schema/Apply/Restore/C0 interfaces unchanged |
| Qualification | Native core versus GUI versus installation separate; real Store identity missing -> GUI BLOCKED |
| Authority | All preparation/migration/Verified Quiescent flags false; no A04 relaxation |

## Implementation Plan

1. Add read-only resolve-create proof using the existing Pydantic normalization
   and canonical JSON expression, without modifying submit/old GET/Schema. Scope
   via dedicated opt-in, fresh fixture marker, exact path/Profile/instance.
2. Implement one-operation Rust coordinator/files/proof validator. Reuse native
   create-new/sync/guard patterns, not Draft Apply/Restore namespace. Register
   before sidecar dispatch; read-only reconciliation after uncertain outcome.
3. Integrate narrowly into existing day_editor/sidecar helpers under opt-in;
   retain default behavior. Native test entry may run the same core without a
   WebView on exact owned fixtures; default Tauri startup remains unchanged.
   Real GUI cannot obtain positive Store attestation from an ID/flag.
4. Add compact React prototype status/Freeze/read-only Resolve; block unsupported
   actions and prototype Retry; preserve both journals on mismatch.
5. Tests: explicit POST counter, durable failure/race/restart/proof cases and
   existing regressions; packaged sidecar, Windows CI and bounded native core.
   No local Rust/MSVC on PATH; evaluate existing/CI tools, no host installation.
6. Preserve raw evidence locally; report B01–B24 by evidence layer, exact source/
   EXE/sidecar identity, logical differences/integrity/FK/processes. Commit/push
   Draft PR and169 update; human review only.

Stop for any required schema/C0/recovery/production bootstrap/Store architecture
change or inability to prove claim ordering. No automatic retry, new request ID,
unknown cleanup, customer data,130D10,153 changes, vendor/Runtime/host/automation
changes, merge, Issue closure or Release. `migration_allowed=false`,
`preparation_allowed=false`, `Verified Quiescent=false` throughout.

## Implementation result and qualification boundary

Final review follow-up, before the affected correction: a failed later receipt
revalidation must block native admission even if a prior proof had already
terminalized the request. Preserve the known server outcome and immutable files;
do not leave TerminalConfirmed as a substitute for the failed current check.
Add one exact Rust regression for unavailable and mismatching revalidation, change
only Coordinator::unknown, then qualify the corrected runtime package separately.
The earlier five native passes remain earlier-build evidence, not new-build PASS.

Design commit3e29709 preceded product f43a20b.6dea161 corrects only native
envelope canonicalization and fixture imports;9b263b4 supplies bounded native
qualification checkpoints/counters;21b15e2 adds source-backend interruption
tests.3ec2b8f then fixes the separately reviewed terminal revalidation admission
boundary; the corrected package passes six fresh native-core cases, including
owned Sidecar interruption. Earlier five-case evidence remains separate.
Existing Pydantic hash/submit transaction/GET receipt are unchanged.
See the [actual qualification report](../acceptance/2026-12-05-issue-169-c2b-prototype.md)
for exact package/source identities, retained failures,6 actual Windows core
cases, B01–B24 evidence layers and unresolved GUI/fault prerequisites.

Product scope: four backend files, three native files (one new), two existing
React files; corresponding tests/fixture and these scoped documents. No
dependency, workflow, production bootstrap/IPC permissions, Schema, C0 or
Apply/Restore implementation change. Native CLI dispatch requires its explicit
synthetic flag/exact fixture; renderer Submit remains blocked without real
Store/Origin proof. This intentionally avoids pretending a fixture marker is
WebView attestation. Original UI figures were not inspected; no native GUI
layout/accessibility acceptance is claimed. The existing Dialog is reused only
for defensive prototype status, Freeze and read-only Resolve controls.
