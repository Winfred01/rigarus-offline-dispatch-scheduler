# Issue35 latest-main offline qualification — December1,2026

## Scope, identity and actual outcome

Owner-directed next slice after human merge164. Latest fetched `origin/main`:
`fbcc849c1f8eaf236d272f25a18adbce7a504299`; isolated branch
`codex/issue-35-main-offline`, [Draft PR165](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/165).
[Design-first2511564](../design/2026-12-01-issue-35-main-offline.md) preceded tool
implementation `a8640f68966cec2cd7b2dbf8c2f2cab36e7ad67b`. No application/runtime,
SQLite, installer, deployment policy or production gate change.

**Offline installation qualification is BLOCKED.** A new disposable QEMU overlay
was actually booted with `-nic none`,4TCG vCPUs and6144MiB. Backing test disks were
not activated as writable targets. The native Windows desktop showed:
`Windows 11 IoT Enterprise LTSC Evaluation`,
`Windows License is expired`, `Build 26100.ge_release.240331-1435`.
This is a fresh visual observation, not a current CIM licensing query, legal
entitlement certification or an inference from November screenshots. The prepared
read-only guest CIM script was not executed. The media contained only preflight
scripts, no Rigarus installer. No installation/upgrade/reboot/uninstall was attempted.
No activation, rearm, product-key, time, security, ACL or network-policy change.

The owned VM was shut down using normal ACPI `system_powerdown`; afterward its
monitor was closed, owned process absent and `qemu-img info` reported overlay
`dirty-flag=false`, `corrupt=false`. This confirms controlled test teardown, not
SQLite integrity, restored data or actual installed-app OS restart.

## Confirmed test-tool gap and minimal change

`Test-TauriOfflineInstall.ps1` previously checked Windows11/x64, offline network,
absence of developer tools and package hash, but did not check licensing before
launching NSIS. Add `TauriOfflineEnvironment.ps1`: a bounded15second read-only CIM
query selects installed base Windows products; one unambiguous licensed record,
readable edition and valid evaluation evidence are required. Unknown, missing,
expired, ambiguous, addon-only or unreadable evidence returns BLOCKED before
installation. No product keys, machine names, raw CIM exceptions or absolute
paths are logged. A technical-ready result is **not** proof of legal entitlement;
the operator must still supply an authorized, legally usable environment.

A subsequent actual read-only host component probe exposed a new-tool defect:
CIM localizes the UTC empty-expiry sentinel. One licensed non-evaluation Windows
record had DateTime.Kind=Local; UTC sentinel equality was true while raw ticks
were unequal, causing false expired. Design amendment6c1c071 preceded the fix.
Normalize the represented instant to UTC and retain explicit unspecified/MinValue
sentinels; ordinary old dates still block. Before-fix actual component returned
false/evaluation-expired; after-fix returned true/technical-license-ready-entitlement-separate.
This is not a legal entitlement assertion or evidence that the expired guest is
usable. Four added date cases use the host time zone (Eastern); CI may use UTC,
so no universal time-zone or native-guest test claim is made.

The helper is copied into the acceptance kit. New deterministic/entry-point tests
are called by the existing harness. Remove only this installer entry's explicit
child `ExecutionPolicy Bypass` argument: use the existing execution policy, never
change or circumvent it. Preserve all UIA Project Unicode, Employee navigation,
Foreman pointer guard, exact values/Collapsed, single Save, existing budgets and
worker/supervisor assertions. No duplicate input protocol or feature is added.

## Actual execution matrix

| Case | Layer/environment | Result | Evidence / limitation |
| --- | --- | --- | --- |
| Latest main/164 merge and source protection | Git / live GitHub | PASS | Main fbcc849; original dirty checkout preserved; separate worktree |
| Current main Windows CI213 | Windows GitHub runner | PASS | [run46613711815](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/46613711815),3/3; not native installation |
| Windows licensing property contract | Host read-only CIM class metadata | PASS | Required field names and actual Ready/Reason-only CIM component verified; no keys or raw records logged; host result is not guest qualification |
| New licensing/kit/entry-point regression | Host Windows PowerShell5.1; synthetic CIM records + inert installer | PASS |36 checks;4 child entries return3 before installation. Not guest/installed GUI evidence |
| PowerShell parser | Static,38 script files | PASS | No parse errors |
| Staged privacy/diff | Git index | PASS |569 tracked/staged paths at tool commit; only source/tests/docs staged |
| Full local acceptance harness | Developer host | BLOCKED | Automatic approval rejected possible install/environment modification through entry chain. Not executed, not retried via another path |
| Live existing VM qualification | Real QEMU native Windows desktop | BLOCKED | Current expired Evaluation watermark; no installer executed |
| Fresh install with no WebView2 | Qualified offline Windows11 guest | BLOCKED | No qualified replacement environment |
| WebView2 offline provision and first app launch | Qualified guest | BLOCKED | No current package installed |
| Installed-to-installed upgrade, SQLite IDs/notes/history retention | Qualified guest | BLOCKED | No old/new current fixture run |
| Uninstall/reinstall and default-profile retention | Qualified guest | BLOCKED | No uninstall action performed |
| Actual guest OS restart and installed-app persistence | Qualified guest | BLOCKED | Normal shutdown of preflight VM is not this case |
| Interrupted installer/upgrade recovery | Qualified guest | BLOCKED | No safe qualified test environment |
| Current installed SQLite integrity/FK/logical digest | Installed current candidate | NOT RUN | No application database opened/created/modified in guest; no SQL PASS claimed |
| Current main EXE/sidecar/NSIS hashes | Main push artifact | NOT RUN | Workflow upload restricted to PR/manual events; main213 retained0artifacts. Do not substitute212 or prior frozen binaries |
| Current PR HEAD Windows CI/artifact | Windows GitHub runner | NOT RUN at this record | Earlier CI runs are superseded for head qualification; final exact-head results in PR165. Artifact hashes, if obtained, are PR candidate provenance only |
| Main installed full Normal/Hidden | Actual current installed package | NOT RUN |164 candidate2/2+2/2 remains historical; not inherited |
|153 R13/R14/R19 | Separate recovery composite | NOT RUN | Outside35; unchanged |
| Customer limited review / final UAT | Customer | NOT RUN | No customer decision requested or fabricated |
| Pre-release / production | Owner | BLOCKED | Not approved; no merge, release or gate opening |

Initial synthetic harness run correctly failed its new test fixture because the
wrapper did not propagate the child exit3. Corrected the fixture to return the
entry-point exit; an additional old-expiry boundary prevents treating arbitrary
past dates as empty expiry. Final standalone36checks passed (the earlier31-check
run and32-check intermediate run are repeat subsets, not additional independent cases). This was not a product defect
or a native installation attempt. No failed sample was converted to native PASS.

## Package and CI traceability

Main213 independently ran locked restore/format/build/tests, including883Python,
159frontend,51Rust and35legacy.NET =1128 independent framework tests, plus21packaged
sidecar repeated checks. Counts come from that run, not the new branch. The
maintained PowerShell tools are additional checks, not silently added to1128.

The main push build created NSIS in its runner but its existing conditional
artifact upload did not execute. A manual dispatch attempt could not start
because the existing local gh CLI has no authenticated session; no auth settings,
credentials or workflow were changed. GitHub connector provides reads/PRs but no
workflow_dispatch. This is not a refused install rerouted through CI. PR165's
normal declared CI is a separate engineering environment; it cannot authorize
or substitute for the rejected host harness or missing qualified guest.

## Data/privacy and local evidence index

Original root edits remain intact. Only a new disposable overlay and local
preflight media/metadata were created. No Rigarus SQLite opened or restored,
no profile/journal/receipt copied, no production gate enabled, no130D10 access.
FullDayDraft/LegacyHalfDay IDs and history are untouched. Native UI images,
monitor metadata and raw diagnostics stay local. No database, backup ZIP, original
DOCX, personal data, image or raw log is committed.

Local-only index (relative to the authorized task evidence root):
`vm-preflight/qemu-args.json`, `monitor.json`, `observation.local.json`,
`shutdown.local.json`, `qemu-output.local.txt`, `qemu-error.local.txt` and the
owned `test.qcow2`/preflight media. Raw files are not GitHub attachments. The live
native screenshot observation is also retained in the local tool session; no
public screenshot upload or independently saved screenshot is claimed.

## Remaining prerequisite and next execution

Obtain a legally usable Windows11x64 guest, confirm its current licensing and
clock without changing either to bypass expiry, freeze it after normal shutdown,
and create fresh owned no-NIC overlays. Retain an exact-main manual CI artifact
or reproducible exact-main local build with all hashes before guest install.
Then run first install/WebView2, installed upgrade, default/synthetic data
retention, uninstall/reinstall, actual guest restart and interrupted installation.
Record complete worker/supervisor exits, SQL integrity/FK/logical identities and
process cleanup.35 and143 remain Open.34/153 safety,36integration/accessibility,
owner RC/tag/assets approval, customer UAT and production remain separate gates.
