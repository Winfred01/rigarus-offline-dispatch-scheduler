# #154 Foreman clear: bounded native investigation

Refs #154. Independent Phase B after [Phase A Draft PR158](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/158)
received its bounded delivery; no merge performed. Baseline latest fetched main
`30230ad91d09135b7130cc5bb5cb97b025948e59`. Branch
`codex/issue-154-foreman-clear-uia`; design `e293849673e0798b68c2dbda656d48cde2c16fe5`,
tool `429fa67a51322396097cb3a9382d4f3d6041103b`, bounded Expand/kit
`5af5954ae8179789379fdabcb83c14625c8b0baa`, fixture proof
`3438e82a7b3a15d0a00479cedd9f0d47b3e5fc4c`.
See [source checklist and evidence-driven plan](../design/2026-11-30-issue-154-foreman-investigation.md).

**Not a complete native qualification.** Confirmed tool defects are inadequate
selection acknowledgement and stale diagnostic owner. One new Hidden failure
reproduced clear not committing Unassigned. The low-level reason input did not
commit remains Unconfirmed. No React/Tauri/Store defect is established and no
product code, business rule, schema, timeout or production gate was changed.
The complete Normal flow still fails during Employee setup before the target
clear operation. Keep #154 Open and require human review.

## Frozen application and environment

New local Release/NSIS app0.1.0 built at `e293849`. Runtime Python, React and Rust
source is identical to main30230ad and to tool3438e82; only verifier/fixture/docs
changed. EXE and sidecar extracted from this matching installer. No host install
was performed; extraction/build is not install acceptance.

| Artifact | SHA256 |
| --- | --- |
| NSIS0.1.0 x64 | `2bef5db893e213ed4d9ec5657c93a532a38025df398d1ea5a5d474358947fd4b` |
| Extracted EXE | `ff47e17ac87923c3022323d0d04e7c4879b3082445ba87e5464c67dcad08dad5` |
| Matching sidecar | `fc9979bdfcf8593e079f8618a372ad6208c76db3bf18d05a98ad473cb7ee6973` |
| Original official verifier | `4c9ab7b14c9519eb265aa90880abc0008f5879e01d31d5745d59931d43433d03` |
| Corrected official verifier | `7d32d0db9be11a430c8dc6110dc2a2874ec5d036ff63ee77680f41eaeac63c03` |
| Final independent reopen probe | `14b5b561f1de2613d7a6cc780137b3006fea0b540f62498e8a289f32593566e4` |

Licensed Windows11 Pro25H2, Build26200.9974, interactive Session1, network
connected. Windows PowerShell5.1.26100.9818. Actual owned WebView browser child
158.0.4370.45 observed in repeat-full-normal, parent32364/child3368/Session1.
Windows native snapshot SQLite3.53.4; independent audit uses locked backend Python.
Hidden means CREATE_NO_WINDOW for the PowerShell worker in the same interactive
desktop, not Session0 or a headless Windows test. Each case gets a new owned
synthetic smoke root and private WebView folder. No global environment flags,
network/security/ACL/licensing changes or #130 D10 access.

## Minimal reproduction and evidence

1. Official Store/API seeded setup in a NEW empty smoke root creates Crew1 Civil,
   Crew2 Tower Home; active/eligible A and B with HomeCrew2. Appoint A then B,
   rename/inactivate B and remove eligibility. This is **seeded setup**, not
   evidence of native appointment UI. Baseline and full cases separately execute
   the existing native A→B/cancel/invalidate lifecycle.
2. Start real EXE, observe/Skip real first-run Welcome, open Crew1 Foreman and
   verify B plus both warnings and exact A/B history. Close normally, reopen same
   profile, verify retained tour and identical logical database before clear.
3. Select Unassigned, verify actual value, Save state and history; invoke Save
   once only when enabled. Verify newest-first Unassigned/B/A. Appoint A once,
   verify A/Unassigned/B/A and reopen again with identical complete logical digest.
4. Run separately Normal/Hidden. No saved scene is reset or retried via Save.

`unobserved-hidden` on the original input sequence reproduced the target failure:
after Home/Enter and at30.025s the choice still read
`Synthetic Foreman B renamed (current; inactive or ineligible)`, Collapsed,
enabled, visible, focused. RuntimeId `42,2952644,4,5,1,374` remained stable;
owned HWND1640070 and foreground PID32216 matched the app. Authoritative summary
still B with both warnings, Save disabled, database history exactly A/B. Thus
Unassigned was **not submitted**, and disabled Save alone is not a product bug.
No sampled stale reference or foreground theft is shown; unsampled key delivery
or renderer handling is not proved. Dirty React state is not exposed by UIA.

Observed old-protocol successes showed Home already changing the collapsed value
and enabling Save, followed by blind Enter expanding the select. Inter-key
diagnostic work can change timing; successful observed samples do not erase the
failed unobserved sample. Early auxiliary choice-state calls had wrong argument
order; their independent foreman-boundary records remain separate. Final calls
are corrected and fresh runs used. Original failure owner `tour:Skip Tour` was
also wrong; new exact regression failed before the ownership correction.

Corrected final audited Hidden: retained B is Collapsed/Save=false before and
after reopen. Before Save it is exactly Unassigned, Collapsed/Save=true. Target
RuntimeId after reopen `42,19334702,4,5,1,374` stays the same through clear.
Target-only UIA property events: Expanded340ms → Unassigned499ms → Collapsed580ms
and Save enabled580ms. Event arrival and boundary timestamps are recorded
separately, not treated as OS-level keyboard delivery proof. Observer binds exact
owned HWND/PID and only choice Value/Expand/Focus and Save Enabled properties;
max256 events/45s, callbacks perform no UIA reads or input, always unregistered.
Unavailable selection patterns/selected flags remain unknown, not fabricated.

## Fix scope and safeguards

- `TauriForemanChoice.ps1`: only Foreman employee/Employee Active/Foreman Eligible
  fixture selectors. Exact known synthetic labels, fresh resolution, owned focus,
  confirmed expansion, ONE Home/arrows sequence, exact target acknowledgement,
  Enter only when expanded, final exact same value+Collapsed. No Save/HTTP/SQL.
- Up to3 Expand attempts only after a fresh still-Collapsed read,250ms apart,
  sharing the original total30s. This addresses observed silent no-effect Expand;
  no selection/Enter/Save resend. Never increase GUI30 or exit12.
- `Test-TauriDesktop.ps1`: routes those selectors; binds button failure owner and
  actual target before locate/enabled wait. No former Tour Skip context leakage.
- New exact missing/disabled button tests and15 protocol cases; generated kit
  includes and verifies matching helper. Existing assertions remain intact.
- Independent reopen probe, optional event observer, official synthetic fixture
  and3 fixture safety/proof tests. No product Defect Issue is justified currently.

## Every native attempt retained

Fixed supervisor300s. `worker/outer` below are seconds; outer exit0 means the
supervisor captured the result, **not** that GUI passed. Every FAIL below has
outer exit0; TIMEOUT worker2, other failed assertions/tool failure worker1.

| Case | Mode | Worker/outer seconds | Worker exit | Actual result |
| --- | --- | --- | --- | --- |
| baseline-normal | Normal | 42.592/43.106 | 2 | FAIL second Save A→B; before invalidation/clear |
| baseline-hidden | Hidden | 14.138/14.667 | 1 | FAIL warning: B eligibility false but Active still true; clear NOT RUN |
| observed-normal | Normal | unknown/38.977 | 2 | FAIL Employee saved before Foreman; target NOT RUN |
| seeded-normal | Normal | 10.109/10.611 | 0 | PASS observed original sequence, invalid B reopen/clear/history |
| seeded-hidden | Hidden | 9.891/10.373 | 0 | PASS observed original sequence |
| unobserved-normal | Normal | 9.287/9.785 | 0 | PASS original key timing, no inter-key reads |
| unobserved-hidden | Hidden | unknown/36.477 | 2 | FAIL exact target: B still selected, Save disabled30.025s |
| corrected-seeded-hidden | Hidden | unknown/67.213 | 1 | FAIL new tool recursive probe parameter; no Restore/product claim |
| protocol-hidden | Hidden | 9.532/10.056 | 0 | PASS after probe recursion correction |
| final-full-normal | Normal | 38.546/39.709 | 2 | FAIL eligibility Expand unchanged; before target |
| final-full-hidden | Hidden | 21.491/22.007 | 0 | PASS full A→B/cancel/invalidate/clear/A/reopen/exit |
| final-reopen-normal | Normal | 9.791/10.307 | 0 | PASS explicit invalid B reopen, events, clear and4history |
| final-reopen-hidden | Hidden | 9.721/10.230 | 0 | PASS same target flow |
| qualified-full-normal | Normal | 39.166/39.669 | 2 | FAIL Employee saved before target; retained |
| qualified-full-hidden | Hidden | 20.983/21.555 | 0 | PASS latest selector full lifecycle/reopen/exit |
| qualified-reopen-normal | Normal | 9.795/10.319 | 0 | PASS latest selector target/events/reopen |
| qualified-reopen-hidden | Hidden | 9.381/9.892 | 0 | PASS latest selector target/events/reopen |
| audited-reopen-normal | Normal | 9.752/10.244 | 0 | PASS final fixture table proof, target/reopen |
| audited-reopen-hidden | Hidden | 9.592/10.112 | 0 | PASS final fixture table proof, target/reopen |
| repeat-full-normal | Normal | 39.147/39.649 | 2 | FAIL Employee saved again; no assertion removal/re-save |

20 attempts:12 PASS/8 FAIL. No sample discarded. Tool revisions/source hashes
for each retained in local supervisor reports. Recursion-development failure
required normal close of its exact owned window after path verification; not a
natural GUI pass. FAIL cleanup uses original exact-owned process cleanup, not
proof of normal application exit. All pass exits observed app/sidecar code0.
Final exact-package process/sidecar residue0 for both Phase A and B.

## SQLite audit and persistence

All20 exact owned generated databases: schema21,43tables, integrity=ok, FK0,
logical/schema/profile proof retained. No versions/RestoreVersions/receipts or
Draft pending introduced. Full flows intentionally edit demo/master data;
they are not described as globally read-only.

Final audited Normal/Hidden seed proofs: **only ForemanChanges and sqlite_sequence
changed** across the UI lifecycle; all other41 table hashes unchanged. IDs1/2
and original A/B snapshots preserved; additions exactly3=None and4=A. A retains
HomeCrew2/Active/Eligible; B retains HomeCrew2/inactive/ineligible and renamed
current display; both DriverStatus Unverified. Complete database logical digest
before/after final reopen identical in both modes. No migration, ID conversion,
automatic staff assignment or production gate change. FullDay/Legacy tables
unchanged; these focused fixtures do not claim a new nonempty schedule test.

## Engineering checks

PASS: locked uv bundle restore during build, npm ci --offline, locked Rust
release build/test51, NSIS and matching extraction; Ruff/format; frontend159,
Prettier/type/Vite; .NET locked restore/format/build35; Foreman Store/API6;
new fixture3; packaged sidecar21 repeats. Local framework subset254 distinct
cases; do not add repeats to independent totals. Full backend execution belongs
to exact-head Windows CI, not these nine local Python cases.

PowerShell5.1 parsing and full acceptance/UIA harness PASS, including15 protocol
cases,2 owner cases and matching-kit dependency assertion. First harness after
adding the dependency failed because the generated kit omitted it; fixed kit
and hash assertion, rerun PASS. First frontend restricted-context run had151
reported cases,143PASS/8FAIL including Python child timeout/cascading missing
fixture; normal permitted execution159/159PASS. No runtime policy changed.
The first new protocol harness failed due callback-name recursion; corrected
before final native runs. Tool failures are not native product PASS.

Document UTF8/local links, staged privacy and exact-head CI are tracked in the
Draft PR with actual results. Expected full framework count after the three
new fixture tests is1118, but this is not a PASS until that CI executes.

## Remaining matrix and raw evidence index

| Gate | Normal | Hidden |
| --- | --- | --- |
| Invalid B close/reopen then exact clear+one Save | PASS | PASS |
| Four exact history rows and final reopen | PASS in seeded target flow | PASS seeded and full native |
| Complete native A→B setup/lifecycle on final selector | FAIL Employee setup | PASS |
| Root low-level key delivery/render handling | Unconfirmed | Unconfirmed |
| Tool closed-choice/exact-value contract and owner | PASS automated/native | PASS automated/native |
| SQLite integrity/FK/expected changes | PASS | PASS |
| Native Narrator/DPI/offline host install | NOT RUN | NOT RUN |
| Qualified offline VM install/upgrade/OS reboot | BLOCKED | BLOCKED |

Local-only index: `uia-154-evidence/` supervisor JSON, console/acceptance logs,
UIA JSONL, audit-results.local.json, own synthetic roots, original design
extractions, hashes/environment, build/regression logs and process-exit report.
No raw logs, screenshots, original design, database or backup uploaded. Three
worker-duration values were not emitted by early failed probes and remain
unknown, not guessed from supervisor duration. The recursive case's complete
local root was retained and later read-only audit succeeded.

#130 D10 untouched; PR157 read-only; #153 R13/R14/R19 NOT RUN. Customer UAT
NOT RUN, production/Release unapproved. No automatic merge, Issue closure,
customer data operation, Release or production permission change. Next minimum
work: independently diagnose the remaining Employee setup saved-state timeout
and repeat full Normal; no business-rule change is supported by this evidence.
