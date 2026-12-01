# Issue35 merged-main offline installation qualification — Design First

## Baseline and approved slice

Checked at UTC: 2026-12-01T09:17:12.623606+00:00. Latest fetched main `fbcc849c1f8eaf236d272f25a18adbce7a504299` (human merge164); original root remains on an older checkout with unrelated README/untracked work preserved. Independent worktree/branch `codex/issue-35-main-offline`. Current main Windows CI213 is running; prior212 and candidate Normal2/Hidden2 are historical, not this package's installation evidence. Issues35/143 are Open.

Owner requests latest-main legally usable Windows11 x64 disconnected installation, WebView2, upgrade, uninstall/reinstall, guest OS restart and SQLite retention. No release, merge, customer database, host restart, licensing/security/network change, production switch or protected130D10 access.153 R13/R14/R19 remain independent NOT RUN.

## Design Compliance Checklist

| Inspected source | Last-changing revision | Checkout mtime UTC (not authority) | Relevant use |
| --- | --- | --- | --- |
| `AGENTS.md` | 880c79b64f05 | 2026-12-01T09:12:15.426584+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/DEV-DESIGN-CHECKLIST.md` | d3b9bea77852 | 2026-12-01T09:12:15.434094+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/00-PROJECT-PLAN.md` | a34e3159f1a4 | 2026-12-01T09:12:15.428581+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/09-DELIVERY-PLAYBOOK.md` | 5fc41225cd86 | 2026-12-01T09:12:15.432093+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/02-ARCHITECTURE.md` | c98e6df34025 | 2026-12-01T09:12:15.430084+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/03-DATA-MODEL.md` | b20bd3025633 | 2026-12-01T09:12:15.430084+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/05-DEMO-ACCEPTANCE.md` | 81424d14d1a8 | 2026-12-01T09:12:15.431089+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/07-SECURITY-BACKUP.md` | c98e6df34025 | 2026-12-01T09:12:15.431089+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/10-CLIENT-DECISIONS.md` | c98e6df34025 | 2026-12-01T09:12:15.433094+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/adr/ADR-002-sqlite-backup-restore.md` | c98e6df34025 | 2026-12-01T09:12:15.468162+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `docs/acceptance/2026-11-22-issue-35-stable-offline.md` | 8da57cf145eb | 2026-12-01T09:12:15.440600+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `scripts/Test-TauriOfflineInstall.ps1` | 86966b571e36 | 2026-12-01T09:12:15.526451+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `scripts/Test-TauriAcceptanceHarness.ps1` | 0d9589d91f70 | 2026-12-01T09:12:15.519365+00:00 | Read this session; installer/profile/license or retained acceptance boundary |
| `scripts/New-TauriAcceptanceKit.ps1` | 683ec6e27af3 | 2026-12-01T09:12:15.513365+00:00 | Read this session; installer/profile/license or retained acceptance boundary |

No application UI, layout, schema, domain rule, migration, resource validator or recovery-protocol change is planned. Original November24 UI figures are not applicable to the test-only environment gate; no original figure inspection is claimed in this slice. Existing desktop tour and mixed FullDay/Legacy views remain untouched. Authority is current owner request plus current playbook, not old prototype screenshots.

## Confirmed gap / differences

The current offline installer entry checks package identity, Windows build/x64, network and developer tools but has no pre-install licensing probe. An expired/unknown Evaluation environment could proceed to installation. Prior November22 licensed-Evaluation evidence cannot establish present validity. Existing QEMU images are stopped; current status must be observed without activation/rearm/clock/policy changes. Available binaries or a successful CI build do not prove a qualified guest exists.

## Implementation Plan

1. Add a small PowerShell5.1 read-only Windows licensing preflight helper and a pure decision function. Probe only Windows licensing application records, with a15second CIM operation budget; do not expose keys, machine identifiers, user data or raw paths. Require one current installed licensed base Windows record. Expired/unlicensed/ambiguous/unreadable/evaluation-without-current-expiry evidence is BLOCKED. Technical status is necessary and is not legal entitlement certification.
2. Invoke before installer launch; package helper in acceptance kit. Preserve original waits, exact UIA protocols/assertions, single Save, cleanup and worker/supervisor result distinction. Run child under normal execution policy; remove this entry's explicit Bypass argument rather than changing policy.
3. Add deterministic boundary tests and PowerShell5.1 parser/kit-dependency checks. Tests simulate licensing records only and do not change host/guest licensing. Test invalid package rejection before environment/installation.
4. Obtain main213's exact artifact, verify build/installer/payload identities and hashes. Keep immutable downloaded package distinct from this branch's test scripts. Do not relabel prior artifacts or rebuild the package with unrelated code.
5. Inspect only a new disposable offline overlay over an authorized historical test image, read-only backing. No NIC; inspect actual guest licensing and OS date/status before installation. If expired/unknown or platform refused, stop installation and preserve BLOCKED, continue artifact/tool evidence. Do not activate, rearm, alter clock, bypass policy, install host components or touch prior uncertain recovery files.
6. Only if a qualified guest exists, run new-profile latest-package install/WebView2/upgrade/uninstall/reinstall/actual-guest-restart and SQL logical retention checks. Otherwise mark all unexecuted guest cases BLOCKED, never inherit November PASS. Native host/CI are separate.
7. Commit sanitized evidence, update35/143 and create one Draft PR for35. Human review; no merge/release/Issue closure.

## Failure boundaries and initial matrix

| Case | Failure behavior | Initial result |
| --- | --- | --- |
| Current package identity | Reject wrong commit/hash; no install | NOT RUN |
| Licensing/environment | Unknown/expired/unlicensed -> BLOCKED before install | NOT RUN |
| Fresh no-WebView2 disconnected install | Qualified guest required | NOT RUN |
| Upgrade / uninstall-reinstall / actual guest OS restart | Preserve IDs, notes, revisions, history, receipts, pending; coherent SQL not WAL hashes | NOT RUN |
| Package/script/CI checks | Report engineering evidence only | NOT RUN |
|153 R13/R14/R19 and130 D10 | Out of scope; no access or inherited PASS | NOT RUN |

Raw VM images, screenshots, logs, ZIPs, databases, keys and absolute paths remain local. Only sanitized code/tests/docs enter GitHub. Engineering, native GUI, offline installation, limited customer review, final UAT and production authorization are separate states.

## Resumed preflight boundary inspection — actual CIM evidence

Before adding further tool changes, a real read-only host component probe returned
an unexpected expired decision. A sanitized follow-up established: one installed
base Windows record, LicenseStatus1, non-evaluation edition, DateTime.Kind=Local,
empty-date sentinel equal in UTC but unequal in raw local ticks. No keys, names,
paths or actual date values were returned. This confirms a defect in the new
preflight helper's empty-date comparison, not expired host licensing and not a
Foreman/product defect. The actual guest's explicit expired watermark remains
an independent BLOCKED observation; no guest install becomes authorized.

Plan amendment: normalize typed expiry to UTC before recognizing the known
empty sentinel, retain explicit unspecified/MinValue handling, reject all actual
past non-sentinel dates. Add UTC/local sentinel and real-expiry regression cases,
then repeat only the independent read-only component/contract checks. Do not
rerun the rejected full host harness or change time zone/settings. A local-time
case exercises the actual machine time zone (Eastern on this host; CI may be UTC)
and must not be advertised as validation of every OS zone.
