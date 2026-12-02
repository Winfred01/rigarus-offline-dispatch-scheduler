# First Preview — package and installation checklist

**Not an executed installation record.** For the current retained package identity
and completed inspections see the [audit](../acceptance/2026-12-01-issue-143-preview-readiness.md).
Use [release notes](PREVIEW-RELEASE-NOTES.md) and the separate
[customer disclosure/agreement](PREVIEW-TRIAL-CONSENT.md).
Every execution needs its own result and evidence; unchecked does not mean PASS.

## Route and stop gates

| Route | Conditions | Permitted conclusion |
| --- | --- | --- |
| Qualified candidate | supported legally usable separate Win11 x64 device; exact package and all necessary install/retention tests executed | submit RC evidence for owner review, no automatic Release |
| Restricted first customer installation | no other test device; risk disclosure and affirmative customer agreement BEFORE install; named owner asset/device/distribution approval; safe isolated synthetic scope | unqualified restricted trial only; record actual installation outcomes, never certified compatibility/retention |
| No consent, unsupported device or unsafe existing data | any prerequisite cannot be proved | BLOCKED; documentation review only; do not install |

This is an explicit owner-authorized preparation route, not a silent lowering of
35 or final UAT gates. Known blockers remain visible. No route authorizes bypass
of OS licence, security, WebView2 or platform approval controls.

## P — package inspection before distribution

For each row record PASS/FAIL/BLOCKED/NOT RUN, time, exact input/hash and a safe
local evidence alias. A documentation change does not refresh runtime tests.

- [ ] P01 Freeze source commit, build commit, app/sidecar/NSIS versions, tag proposal
  and destination. Distinguish reviewed PR HEAD, CI test merge and human main.
  Current0.1.0 must not be relabelled as a new preview binary without a rebuild.
- [ ] P02 Run/check locked dependencies, Python/frontend/Rust/legacy.NET tests,
  packaged sidecar, PS5.1/dual-protocol/kit, format/types, Release/NSIS and privacy
  for the exact proposed source. Record unique tests separately from repeats.
- [ ] P03 Retain CI artifact before expiry. Compare API artifact SHA and local ZIP,
  strict archive member/path/size/duplicate/case/symlink inventory, build.json,
  source stamp, matching EXE/sidecar/installer hashes and expected helper set.
  Do not execute extracted binaries during inspection or upload the raw kit.
- [ ] P04 Inspect NSIS offline WebView2 payload/runtime/dependency completeness,
  PE x64/version and Authenticode state. Record unsigned/unknown truthfully.
  Hashes prove content identity, not publisher authentication or signing. Never
  instruct the customer to bypass SmartScreen, endpoint security or policy.
- [ ] P05 Public asset privacy review: no database (even synthetic entity files),
  backup, attachment, raw diagnostic, original DOCX/Excel/PDF/image, token or key.
  Do not publish maintainer-only fault/engineering media as an operator package.
- [ ] P06 Named owner approval for tag, Release/prerelease assets and public
  distribution, or separately approved restricted private distribution. Public
  GitHub prerelease is still public. No Release/tag/upload is authorized here.

## I — environment and installation (currently BLOCKED / NOT RUN)

- [ ] I01 Record qualified device alias, lawful Win11 x64 edition/build/current
  evaluation validity if applicable, disk/memory, WebView2 state and network.
  A downloaded official ISO is not a licensed installed test VM.
- [ ] I02 Prove no customer/existing business database or protected recovery scene
  is at risk. Record exact expected synthetic profile identity locally; reject
  unexpected existing profile, pending/journal, attachment or unknown backup scope.
  Do not use130 D10 or uncertain153 retained scenes. No arbitrary DB replacement.
- [ ] I03 Obtain a clean baseline/snapshot on an authorized test device before
  destructive install faults. For restricted customer trial, prove isolated safe
  preparation and a stop/preserve plan. If data isolation cannot be proved, STOP.
  There is no verified customer full-DB restore path to promise as a fallback.
- [ ] I04 If restricted route, complete private prior disclosure/customer agreement
  and separate owner package/device/distribution approval. Enumerate whether
  runtime installation/admin prompt/device restart/upgrade/uninstall are allowed.
  No action proceeds merely because this checklist exists.
- [ ] I05 Fresh install once; exact NSIS/hash, user privilege, installer exit and
  logs. Zero exit alone is not PASS: confirm actual files, Start menu entry,
  matched sidecar, local readiness and visible main UI. Do not accept EULA for the
  operator or modify host/licensing/security policy without applicable approval.
- [ ] I06 Separate no-WebView2 disconnected fixture: actual offline prerequisite
  install, first run with no SDKs/dev tools/login/cloud. Existing WebView2 is a
  different case; runtime presence or bundled bytes alone is not installation PASS.
- [ ] I07 First tour Finish/Skip/Escape/Help replay, normal exit/reopen, persisted
  preferences, no business-data delta; service errors distinct from empty data.

## F — linear supported-feature check

- [ ] F01 Projects/WorkItems/search/detail; ordinary synthetic CRUD only when
  separately included, accounting for intended saved changes.
- [ ] F02 Employees/Crews/Home Crew/Skill/Crew Type and Rig; Foreman A→B→Unassigned→A
  only in approved synthetic lifecycle scope, exactly4histories and single saves.
- [ ] F03 Full Day/Legacy calendar and Availability, positive/negative/missing,
  Needs Review/Stale/source error, owner/week switching and Reload.
- [ ] F04 Job Schedule/Crew Board/Employee Week, actual saved workers/Rig/notes,
  same integer ID across two kinds, typed search/Locate and return navigation.
- [ ] F05 Auto-Recommend finish/start, Preview Impact, matching synthetic
  Downstream JSON/Before-After/locks/warnings, Stale/recompute, Cancel without
  saving. No sample policy inference, chain save or production gate opening.
- [ ] F06 Supported read-only history/versions; Data Backups list/inspect/verify
  only when an existing approved synthetic archive is available. Default Create
  remains closed; do not use it as an untested customer safety procedure.
- [ ] F07 Help/Appearance, keyboard/focus/narrow window, actual Narrator/DPI and
  policy conditions. Record unsupported/unexecuted subsets individually.
- [ ] F08 Normal/Hidden official complete regression on the **same** candidate,
  two fresh profiles per mode, observers off; exact values/Collapsed, single Save,
  original budgets, worker AND supervisor exits, owned residue0. Hidden is in the
  same interactive desktop, not Session0. A partial run is not complete PASS.

## D — data preservation and upgrade (not inferred from CI)

- [ ] D01 Before/after logical snapshot, schema/migrations/profile identity,
  IDs/revisions/notes/staff/Rig, FullDayDraft/LegacyHalfDay, versions/audit/receipts
  and permitted external pending inventory. Read-only flows unchanged; expected
  synthetic CRUD deltas separate. SQLite integrity=ok and FK0. WAL/file hash or
  equal row count is not a logical preservation proof.
- [ ] D02 Installed-to-installed upgrade on independent fixture; record both
  versions/commits/hashes. Two0.1.0builds test replacement, **not version-number
  upgrade**. Compare complete logical state and retained recovery evidence.
- [ ] D03 Uninstall/reinstall data/settings retention, documented actual behavior;
  do not select destructive data removal or delete old profiles/backups.
- [ ] D04 Real authorized test OS restart and startup/data/sidecar verification;
  closing/reopening the app, a CI build or VM shutdown is not this case. Host
  restart remains prohibited; do not schedule it to complete this checklist.
- [ ] D05 Interrupted setup/upgrade, Busy/low-space/endpoint restriction and
  bounded failure handling only on rebuildable isolated fixtures with explicit
  fault scope. Do not inject these faults on a customer's daily-use device.
- [ ] D06 Recovery safety: declare152 coverage/exclusions and153 qualification;
  R13/R14/R19 stay NOT RUN until independently complete. Do not promise customer
  restore, overwrite current DB or clear unknown pending to manufacture PASS.

## Decision record (blank until executed)

| Item | Value |
| --- | --- |
| Source/build/tag/app version | ____ |
| NSIS / installed EXE / installed sidecar SHA-256 | ____ (separate archive and installed identities) |
| Device/network/WebView2; agreed route | ____ |
| Consent and owner approval references | ____ (private record, safe reference only) |
| Actual P/I/F/D results, evidence aliases, failures | ____ |
| Worker/supervisor/installer exits and residue | ____ |
| Logical delta/integrity/FK/pending outcome | ____ |
| Customer scope outcome | ____ Accepted / Accepted with conditions / Rejected |
| Remaining blockers / retest owner | ____ |
| Release approval | NOT GRANTED by this checklist |

After any unknown result: stop further writes/upgrade/reinstall, preserve original
request/receipt/journal and existing verified copies, capture safe local evidence
and ask the owner to review. No repeated Save, replacement request ID, WAL/SHM
deletion, live DB replacement or security workaround. Resolve unknown outcomes
within the applicable approved workflow, not by resetting the profile.
