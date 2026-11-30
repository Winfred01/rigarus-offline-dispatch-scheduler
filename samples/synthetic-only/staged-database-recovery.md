# Isolated staged database recovery — synthetic only

Refs #153/#34/#143. This is a developer test lab, not customer restore guidance.
See [eligibility/protocol](../../docs/design/2026-11-29-issue-153-staged-restore.md)
and [actual layer-specific evidence](../../docs/acceptance/2026-11-29-issue-153-staged-restore.md).

`tests/db_recovery_fixture.py::lab(new_directory, exact_build_commit)` creates
two NEW independent source/target roots from official synthetic Stores/APIs.
Do not pass an existing directory, real DB or protected recovery scene. It builds
nonempty Draft/Restore history/receipts, people/Foreman/Rig, calendars,
availability and FullDayDraft/LegacyHalfDay ID1 records before publishing the
bounded lab registry and root markers. No unsupported attachment or Published
snapshot is invented. Keep all DB/ZIP/log/screenshot entities local.

1. Build matching app, frozen sidecar and NSIS at the exact commit first.
2. Create a new local lab and baseline each DB's full logical/schema/profile
   proof and integrity/FK. Record original independent root/lineage UUIDs.
3. For that ONE source launch only, set `RIGARUS_SMOKE_DATA_ROOT` to its registered
   root and `RIGARUS_DATABASE_RECOVERY_TEST=1`; no global/permanent environment.
   Normal production Daily/Apply/Restore/Publish switches stay off. Do not set
   the unrelated Draft Restore switch.
4. Data→Backups→Inspect lab→Create eligible synthetic checkpoint→reload lab.
   Select its fixed checkpoint/registered target UUID. Test restore preview,
   inspect both identities/proofs, Cancel/Escape without changes, reopen and
   explicitly confirm the exact synthetic target. No arbitrary path/SQL input.
5. Restore once. Retain original request. Unknown outcome requires original
   Status/Reconcile, never a new key or blindly repeated replacement. Verify
   recovered data and independently reopen the safety archive copy.
6. Close normally; reopen the target with the same lab's exact matching build
   to perform startup verification, then reopen again. Source lineage remains
   source lineage in the target root; never silently edit UUID/history.
7. Remove process-local test switches on a subsequent normal launch and confirm
   the database-recovery UI remains disabled. Compare all source/target facts,
   histories, typed IDs and external pending state to the expected snapshots.

Faults require the separate process-only
`RIGARUS_DATABASE_RECOVERY_FAULT_TEST=1` AND a strict local
`database-recovery-fault.json` binding format1, lab UUID, source-root UUID,
original request UUID, allowed phase and mode. Only Restore/Reconcile consumes
that descriptor; it cannot name paths/PIDs/SQL. A durable one-shot fired marker
prevents a repeated fault. `raise`, `corrupt-staging` or owned-worker `crash`
never changes Windows permissions, disks, security, licensing or other processes.
Preserve failures/journals/safety/rollback images; do not reset them to get PASS.

v1 ZIP Verify remains supported but is **not** sufficient restore eligibility.
There is no attachment/external-journal recovery, customer operation, full DR,
encryption/retention policy or deployment approval in this lab.
