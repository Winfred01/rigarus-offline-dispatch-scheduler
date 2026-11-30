# #153 — isolated synthetic SQLite recovery qualification

Later independent native fault qualification on main59d9f53 is recorded in the
[follow-up report](2026-11-29-issue-153-native-faults.md). It adds actual held-reader,
write-fault, worker-exit and two-reopen evidence without retroactively changing
this historical build's results or marking the full interruption matrix complete.

Engineering evidence only. Refs #153, #34, #143. No customer database recovery,
complete disaster recovery, UAT, deployment or Release approval. #130 D10 and
the independent #86/#154 failures were not accessed, retried or reclassified.

## Revisions and sources

- Remote main freshly confirmed `9f77430f5316dd6b4d4d7a8473b40db82c6f2299`;
  PR155 merged. Main Windows run46324886694 subsequently confirmed 3/3 PASS.
- Branch `codex/issue-153-staged-restore`; design first `a965ebd`, product
  `c98e6df`, safety/worker fixes `a014adc`, retained identity `67cfcd1`, fault
  isolation `3452181`, native-discovered review-state fix **`0675f91e049ec20ec19c18b92c0c090a6b7d7823`**.
- Fresh named-document/source inventory, Git revision, file hashes and checkout
  modification times were recorded locally before coding. Required AGENTS,
  checklist, plan00, playbook09, architecture02, data03, acceptance05,
  security07, decisions10, ADR002 and #152 design/acceptance were reopened;
  Issues10/34/152/153/143 and actual backup/Draft/sidecar/native code reviewed.
- Original `Rigarus_UI_Design_Updated_2026-11-24.docx` was actually reopened:
  SHA256 `d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`,
  modified `2026-11-24T23:15:38.711423Z`, L25/image77 and associated paragraphs.
  It is a browser concept, not implemented or authorized production Restore.
  Original document/images remain local. See the [Design Compliance Checklist,
  eligibility, protocol and failure plan](../design/2026-11-29-issue-153-staged-restore.md).

## Executed environment and exact artifacts

Windows11 Professional25H2, build **26200.9974**, reported LicenseStatus1;
WebView2 **158.0.4370.45**. Host connected (two up adapters); no disconnected VM
or installed/upgraded customer machine is claimed. No system component,
permission, network, security or license settings changed.

App/sidecar/installer version0.1.0, schema21. Native tests used the exact payload
extracted into a new directory from the completed NSIS package, with embedded
sidecar build stamp0675f91; not a loose binary modified during bundling.

| Artifact | SHA256 |
| --- | --- |
| Native EXE | `3a48cc8c96bb205ba35966e171723d6ece58ed12effd1e41656f29aa5fd3947f` |
| Matching sidecar EXE | `90d281ec4acc4d9ad4df75aa9a5dfba801a9546830301e1816c6e02feaf7c102` |
| NSIS x64 installer | `23c6ea51921577786f834547e33e89f00232404a8333849aad23cb4efc62b24d` |

Raw screenshots, baseline databases, ZIPs, journals and diagnostic output remain
under the task-owned local `.local/staged-restore-evidence/` directory. None is
included in Git. Screenshots were also visually inspected. Public evidence below
contains synthetic aggregates only.

## Contract actually implemented

- Existing backup v1 and its verification-only compatibility wording are unchanged.
  Separate `rigarus-synthetic-db-eligibility-v1` binds newly issued checkpoints,
  exact current build, source archive/full logical/schema proofs and absence of
  unsupported attachment/external Draft state. Verify is not restore authority.
- Only registered new lab A/B roots, exact smoke root, process-local
  `RIGARUS_DATABASE_RECOVERY_TEST=1`, explicit target UUID/plan/confirmation.
  Renderer cannot supply paths/SQL. Matching packaged maintenance CLI runs
  outside HTTP after the owned service stops; no HTTP restore API was added.
- Both root admission guards, target checkpoint/clean SQLite closure, and
  exclusive closed-image handles protect activation. Same-volume Windows11 NTFS
  FileRenameInfoEx activation has no copy fallback or manually deleted WAL/SHM.
  Verified Online Backup safety ZIP and independent rollback image precede it.
- Request header and append-only hash-linked phases preserve the original UUID.
  Before-commit interruption rolls back recognized old/new images; unknown bytes,
  file IDs, journals or failed rollback block initialization. Committed data is
  verified on first startup, its original source lineage retained explicitly,
  and only the matching whole-database pointer retired to retained history.
- No new schema, migration, customer write gate, attachment promotion, Draft
  transaction change, external pending acknowledgement, old-backup deletion or
  automatic retention policy. This is a one-shot fresh-target lab contract.
- UI uses bounded final-response IPC plus explicit original Status/Reconcile/
  Verify; generic busy notice during work, not continuous live phase polling.
  Unknown outcomes keep the original UUID and prohibit replacement requests.

## Real native success and rollback

Visible Windows Tauri/WebView mouse and keyboard input controlled only the
owned EXE/profile. No direct API or script substituted for native Confirm.
Each scene received a fresh lab certificate and two independent fixture DBs
with genuine nonempty DraftVersion/RestoreVersion/receipt from official APIs.

**Success (`native-success-04`):** Data→Backups→Inspect lab→Create eligible
checkpoint→select registered target→Test restore preview→Escape→reopen preview
→Space on exact-scope checkbox→one Restore→Committed→Verify recovered database
→normal close→target first reopen→normal close→second reopen. Independent
checks after UI operations prove source unchanged and target equals source.

- Source/recovered full logical digest:
  `a48f591af90c8220ea59e5130b5884cd87e48eac36573357213add48b889d33f`.
- Old target digest:
  `f51169bee285b1245f51906254de3fce1f63a4b6e76c73dd167d616c468886d1`.
- Independent safety ZIP SHA:
  `999dacbb804db012b02ce0758cfe77eac09bff459dfcb883578049770e500f22`;
  extracted copy reopened independently and matched the original target proof.
- All tables/schema/history/sequence metadata preserved; 8 FullDayDraft rows
  (including Cancelled history), one Legacy AM row with colliding integer ID1,
  notes, actual employee/Rig, Foreman, calendars and availability. DraftVersions1,
  DraftRestoreVersions1, DraftRestoreReceipts1 retained, not regenerated.
- Source A database UUID remains A in target root B, never silently rewritten to B.
  SQLite integrity `ok`, FK empty, source unchanged, no external Draft pending.

**Rollback (`native-rollback-02`):** separate lab/DB identities, same EXE and
sidecar. Exact original request bound to one process-local `activation-verify`
fault. Actual native Restore activated staging, then the verification hook raised;
UI showed **RolledBack**, never Committed. Independent target digest remained
`01fcce08fd9330945e39cbc5d8f8d3094705977ca471164c865a7837bfc95736`.
Source unchanged; safety ZIP SHA
`c05ea6fd2da48ea036ea41f8758fde9a9fab44ee2c7bf1b3bc9d9f1c27e3f3d6`
retained and independently reopened. Both normal target reopens and read-only
verification passed; original target lineage/content/history remained intact.

Both scenes were additionally reopened **without any write test switches**.
Actual keyboard Enter on Inspect lab returned disabled; no operative Restore
control; ordinary backup creation also closed. No further DB change.

Native Escape/Space/Enter, preview modal Tab/ShiftTab containment, 480/613px
scrollable view and reachable controls were observed. Narrator, DPI changes,
high contrast, rapid double-click/close during activation and OS power failure
remain NOT RUN. They are not inferred from DOM labels, contracts or CI.

## Failures found, retained and fixed

1. Native3452181: prepare discarded the prior completed checkpoint/catalogue,
   disabling Cancel→reopen. No target replacement occurred; failed scene retained.
   Design updated, regression added, fixed0675f91, fresh native scene passed.
2. Fault switch wrongly intercepted read-only context. Real subprocess test
   returned `FAULT_ACTION_UNSUPPORTED`; bounded change restricts injection to
   Restore/Reconcile. Same test then passed. Default gate still closed.
3. Driver assumed navigation appearance meant first-run tour finished. Corrected
   to wait for actual Welcome and Skip, not disable the product or edit prefs.
4. Success driver incorrectly required Tab to remain in a **nonmodal** section.
   Restore/reopen core had passed. Failed assertion retained; independent read-only
   supplementary checks proved keyboard Enter, ShiftTab to preceding accessible
   control, narrow view and default gate. No Restore replay or scene reset.

## R01–R20 matrix (layer-specific)

PASS applies only to the named layer/scenario. NOT RUN includes incomplete
composite cases. This maintenance feature has no write HTTP API; API column is
NOT RUN rather than pretending native IPC is API coverage. Rust/frontend cases
are contracts/state tests, not real Windows input. Offline column remains blocked.

| Case | Unit / Python process | HTTP API | Rust contract | Frontend | Native Windows | Offline VM |
| --- | --- | --- | --- | --- | --- | --- |
| R01 eligible synthetic backup | PASS | NOT RUN | PASS | PASS | PASS | BLOCKED |
| R02 invalid Manifest | PASS (v1 verifier) | NOT RUN | PASS (strict response) | NOT RUN | NOT RUN | BLOCKED |
| R03 bad SHA | PASS (v1 verifier/plan proofs) | NOT RUN | PASS | PASS | NOT RUN | BLOCKED |
| R04 incompatible schema | PASS (v1/current canonical schema gates) | NOT RUN | PASS | NOT RUN | NOT RUN | BLOCKED |
| R05 profile mismatch | PASS | NOT RUN | PASS | PASS | NOT RUN | BLOCKED |
| R06 truncated archive | PASS (v1 verifier) | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R07 safety backup failure | PASS | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R08 staging failure | PASS (injected stage/write error) | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R09 file in use | NOT RUN (lease/data-handle probes PASS; full held-reader cases incomplete) | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R10 activation interruption | PASS (real owned worker exit before/after atomic call) | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R11 postactivation failure rollback | PASS | NOT RUN | NOT RUN | NOT RUN | PASS | BLOCKED |
| R12 second rollback failure | PASS (retained copies/blocked startup) | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R13 crash first restart | NOT RUN (four activation/commit cuts PASS; rollback/journal cuts incomplete) | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R14 second restart after crash | NOT RUN (same four cuts PASS; complete matrix missing) | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R15 successful data/history restore | PASS | NOT RUN | PASS | PASS | PASS | BLOCKED |
| R16 same integer typed IDs | PASS | NOT RUN | NOT RUN | NOT RUN | PASS (DB after native recovery; Locate not rerun) | BLOCKED |
| R17 input/safety copies retained | PASS | NOT RUN | PASS | PASS | PASS | BLOCKED |
| R18 external pending refused/unchanged | PASS (fresh synthetic markers only) | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R19 native integrated operation | NOT RUN | NOT RUN | NOT RUN | NOT RUN | PASS (success + injected verification rollback; other faults separate) | BLOCKED |
| R20 qualified disconnected recovery | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |

Real worker process exit86 was injected at activation intent, after activation,
before commit and after commit. The following first/second startup checks used
the retained original journal and actual file identities/SHA; precommit cuts
rolled back, committed cut stayed committed. These were Python worker/process
tests with bootstrap checks, **not** a Windows GUI crash/restart claim.

Constructor fault hooks covered safety, backup flush, stage write/validation,
quiescence, replacement intent, activation verification and commit boundaries.
Deliberate unknown image/journal damage blocked startup twice; second rollback
failure retained safety/rollback copies. No real disk-full volume, permission
change, mid-kernel power cut or production corruption is claimed.

## Commands and regression

Commands ran in the isolated worktree with process-local toolchain paths.
Test/build raw output, exact command drivers and timestamps are local.

| Check | Result |
| --- | --- |
| `uv sync --locked --group bundle`; Ruff check/format | PASS |
| `python -m unittest discover -s tests -v` | PASS 870 on3452181; backend source unchanged in0675f91 |
| `npm ci`; `npm test`; `npm run format`; `npm run build` | PASS; 159 frontend tests on0675f91 |
| cargo1.95 fmt/fetch/test release locked, custom protocol | PASS; 51 tests on0675f91 |
| .NET locked restore/format/Release build/test | PASS;35 tests, legacy source unchanged |
| packaged `test_sidecar.py` loopback | PASS;21 repeated validations, not added to independent count |
| Windows Release / NSIS build | PASS on0675f91 |
| `powershell.exe -NoProfile -File scripts/Test-TauriAcceptanceHarness.ps1` | PASS in supported Windows PowerShell5; synthetic protocol harness, not native/offline installation |
| staged privacy / diff whitespace / UTF8 / local document links | PASS before commits; final evidence staged and checked separately |
| Windows CI | exact branch-head run tracked on the Draft PR after push; not substituted for native/offline acceptance |

Initial branch CI196 (run46332470844) passed .NET and Tauri, and passed all870
Python tests in827.279 seconds. It built the frozen sidecar, then the existing
15-minute backend job timeout cancelled the packaged-sidecar repeat step (six
cases had passed; the interrupted case is not counted as PASS). No unittest
assertion failure was logged. The backend budget alone is raised to20 minutes;
all commands/assertions/per-operation limits remain unchanged. The subsequent
exact-head result is tracked on PR156; the initial cancellation is retained.

**1,115 independent tests** =870 Python +159 frontend +51 Rust +35 .NET;
**32 more than the1083 baseline** (24 Python,6 frontend,2 Rust). Cross-language
fixture invocations are helper work, not extra independent test cases. Separate
21 packaged-sidecar repeats and native scenario observations are not double-counted.

The first local harness invocation under PowerShell7 failed in its Windows
PowerShell child (sandbox registry denial, then command-resolution error in the
invalid-kit probe). The original script passed under Windows PowerShell5, as
used by CI, after the tool's approved execution. No execution-policy bypass,
system setting, script assertion or product behavior was changed for this result.
No platform automatic-review rejection occurred. Formal sandbox approvals were
used for allowed builds/native tests; no denied action was rerouted.

## Remaining boundaries

R13/R14 complete interruption matrix, real held-reader/rename/flush/space faults,
GUI close/double-click/cancellation races, Narrator/DPI and full recovered
Schedule/Locate navigation still need independent evidence. Runtime deadlines
and rollback do not prove power-loss durability on every disk/controller.
Profiles are fresh one-shot lab targets; arbitrary/customer profiles and older
build/schema restores are refused. Safety packages remain v1 verification-only;
there is no generic customer safety-backup restoration policy.

The expired Evaluation VM has no qualified replacement: actual disconnected
install, upgrade, WebView2 offline supplementation and OS reboot remain BLOCKED.
Existing #86/#154 failures remain separate. Encryption/retention, complete DR,
customer UAT and production permission remain unresolved. Next smallest task:
finish the bounded R09/R13/R14 interruption/held-handle matrix and native journal
recovery evidence; do not enable customer recovery or publish a release.
