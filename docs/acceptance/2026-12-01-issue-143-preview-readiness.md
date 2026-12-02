# First Preview — current feature audit and readiness record

## Identity and evidence rules

Audited December1,2026 against fetched main
`41f8271cefcca300d7a511a0c33faa7270dc56f8`; documentation branch
`codex/issue-143-preview-readiness`, design-first `989a10b`.
See [design/source review](../design/2026-12-01-issue-143-preview-readiness.md),
[release notes](../release/PREVIEW-RELEASE-NOTES.md),
[package/install checklist](../release/PREVIEW-INSTALL-CHECKLIST.md) and
[advance disclosure and consent](../release/PREVIEW-TRIAL-CONSENT.md).
This is a source/evidence audit plus read-only package inspection, **not a new
native GUI, installation or customer acceptance run**.

Implemented = inspected current source; Tested always names its layer and date.
Preview-only = cannot save that proposed operation; Disabled = actual closed gate;
Deferred = excluded. Missing evidence is not a demonstrated product defect.
No capability receives customer acceptance from its code/CI status.

## Current desktop capability matrix

Paths are relative to `src/Rigarus.Tauri/src/` unless specified.

| Capability / real entry | Classification | Current source and dated evidence | Limit before a customer claim |
| --- | --- | --- | --- |
| Project Management: Project/WorkItem list, search, create/edit | Implemented; Tested(automated and164 candidate native) | `projects.tsx`, `main.tsx`;164 official combination | ordinary CRUD writes; synthetic only; current main installed round trip NOT RUN |
| People: Employee, Crew, Foreman/history | Implemented; Tested(automated and164 candidate native) | `employees.tsx`, `roster.tsx`, Foreman editor; exact4history in164 | master membership/qualification does not establish dated attendance; issues86/154/161 remain Open |
| Items: Rig inventory | Implemented; Tested(existing tests/dated native subcases) | `rigs.tsx`; inventory stores | final main complete Rig lifecycle/native fault coverage NOT RUN; default Rig is not actual dated allocation |
| Working calendars | Implemented; Preview-only daily view; Legacy editors retained | `working-calendar.tsx`, `daily-evidence.tsx`;148 evidence | Full Day Daily Evidence is independent; Crew/Project separate; WorkItem inherits Project; no production daily write |
| People Availability | Implemented; Preview-only daily view; Legacy editing retained | `availability.tsx`, daily evidence API;148 evidence | two positive AM/PM entries do not prove Full Day Available; unknown/read error never available |
| Job Schedule / Crew Board | Implemented; saved-record read-only Full Day workbench | `day-workbench.tsx`;145/147/164 dated native | typed FullDayDraft and LegacyHalfDay retained; no merging, conversion or invented workers/Rig |
| Employee Week | Implemented; Tested(147/native and automation) | `employee-week.tsx`, shared weekly source | saved actual workers only; Home Crew is not attendance; exact main installed proof NOT RUN |
| Global Search / Locate | Implemented; Preview-only reader; Tested(149/native and automation) | `system-tools.tsx`, typed search Rust/API | kind+ID+revision; changed/cancelled result rejected; limited loaded result set is not an exhaustive count |
| WorkItem Auto-Recommend | Implemented; Preview-only | `day-recommendation-preview.tsx`; dated resource/native evidence | explicit positive Remaining Days, finish/start sorting, Pending reasons; no dispatch permission |
| Preview Impact | Implemented; Preview-only | `impact-preview.tsx`;18 exact scope/revision contract | single WorkItem before/after is not chain Apply |
| Preview Downstream Impact | Implemented; Preview-only | `replanning-preview.tsx`, `replanning_api.py`;145/146 evidence | explicit matching synthetic JSON only; no persisted customer dependency/lock manager; Current is scoped equality at a read |
| Candidate selection and locks | Implemented for read-only review; production lock editor Disabled | existing independent locks/graph input and comparison | choice does not change saved B/C; lock override and completion workflow Deferred |
| Full Day editor / exact reviewed Draft recording | Implemented; default production Save Disabled | `day-editor.tsx`, `draft_apply_api.py`, exact journals/history | engineering opt-in is not a trial instruction; no customer test flags; master/Legacy writes remain possible elsewhere |
| Draft History / Versions | Implemented; Preview-only inspection | `draft-confirmation.tsx`, exact versions/read-only inverse | finite supported history is not a complete Published version browser |
| Single-version Draft Restore / receipt recovery | Implemented; production new Restore Disabled | `draft-restore.tsx`, exact append-only inverse/native journal |130 remaining faults incomplete, D10 BLOCKED and untouched; preserve unknown original request; not whole-DB restore |
| Data → Backups | Implemented List/Inspect/Verify; Create synthetic-gated | `safe-backup.tsx`, backup manager/API;152 | v1 database-only unencrypted snapshot; external pending/archive files excluded; **not a customer safety backup service or complete DR** |
| Synthetic whole-database recovery | Implemented test-only; customer operation Disabled | `database-recovery.tsx`, maintenance worker;153/157 | independently registered fixtures/eligibility only; R13/R14/R19 composite NOT RUN; no production recovery |
| First-run tour / Help replay | Implemented; Tested(150/151 native subsets) | `guided-tour.tsx`, `guided-tour-state.ts`, `system-tools.tsx` | nine steps, persistent exit;151 T08 actual WebView faults PASS; T10 full composite still incomplete; tour is not training certification |
| Help / Appearance / error recovery | Implemented; Tested(dated subsets) | `system-tools.tsx`, appearance/dialog | Narrator/DPI/high-contrast complete matrix NOT RUN; local preference failure differs from DB failure |
| Import preview / Bulk Add | Implemented; Tested(dated synthetic cases) | `import-preview.tsx`, `bulk-projects.tsx` | no customer files/import authorization; not PDF/Excel output |
| Reports / formal Publish / PDF / Excel | Disabled; Deferred | actual `main.tsx` disabled report controls | formal exports after first limited feedback; no confirmed dispatch or official employee documents |

## Native stability and residual risks

Human-merged164 contains the causally reproduced Foreman pointer-over-popup
guard. Its [frozen candidate evidence](2026-12-01-issue-154-causal.md) records
Normal2/2 and Hidden2/2 PASS, exact4Foreman histories, stable Employee/Project
fields, integrity/FK and zero owned residue. Its earlier failed experiments remain
in that record. Candidate runtime `9232da99...` and package hashes are different
from the main41f8271 package below. **No four-run installed-main PASS is inherited.**
The precise older premature-collapse cause remains unconfirmed; finite native
passes are not a universal reliability guarantee. Issue titles/bodies contain
historical failures and are not rewritten as new product failures or closed here.

| Risk / gate | Actual state at this audit | Scope consequence |
| --- | --- | --- |
| Exact main installed Normal/Hidden complete flow | NOT RUN | do not relabel164 candidate as this installed package |
| No qualified independent Windows test device | BLOCKED |35 install/upgrade/no-WebView2/OS restart/retention remain unqualified |
| Hyper-V prerequisite | BLOCKED by platform approval before launch; host restart prohibited by owner | no retry, component enablement or VM operation in this slice |
|130 D10 original scene | BLOCKED; protected | no inspect/copy/retry/cleanup |
|153 R13/R14/R19 complete recovery faults | NOT RUN | no reliable customer full-DB recovery or DR claim |
| Rig full final-candidate GUI /100–250+ projects, long-horizon performance | NOT RUN as complete integrated suite | preserve36 scope; bounded counts/source tests are not capacity certification |
| Full Narrator/DPI/high-contrast integration | NOT RUN | do not claim accessibility certification; arrange supported customer interaction if later agreed |
| Synthetic data bootstrap without development tools | Needs Review | no default customer-ready A→B→C fixture installer exists; maintainer preparation must be separately reviewed; no real DB or open test flags |
| Code signing / managed endpoint policy | Verify per package/device | unsigned status and SmartScreen/policy incompatibility disclosed; never bypass controls |
| Customer installation agreement / named owner distribution approval | NOT RUN / not granted by this document | mandatory before any restricted trial, no Release created |

## Exact retained main package — inspection only

[CI220](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/46735974975)
jobs rechecked:3/3 success; artifact15536596379 is associated with **main41f8271**,
not a PR merge ref. Artifact expiry is December4,2026 per current API; retention
is not a distribution channel. App/sidecar versions0.1.0; schema21 in existing
contracts. Suggested tag `v0.1.0-preview.1` is **unassigned**, not equivalent to
an already versioned preview executable. Do not rename0.1.0 into a supposedly
rebuilt preview. A version change requires a new build/hash and qualification.

| Retained member | SHA-256 (rehashed this slice) |
| --- | --- |
| CI artifact ZIP | `a819db4a607cf5766b78c5991893080b3c8b039735581e415743276d6fd10720` |
| NSIS `Rigarus-Dispatch-x64-setup.exe` | `d8c2c94ff335f0c8390d84c5d847fcd89fe5bbbc4cb974f99b4f91c342ba159f` |
| Archive EXE payload | `605afc3d3f97dbbdb8b3226681281cbede4eb89072a266752716c83bb5d6d57b` |
| Archive Sidecar payload | `a8b8ae3d7b58f4ed7edb3f93005f240295f837d6ea7646ee5b093ddb8dd1a993` |

These are retained archive files, **not installed-file hashes**. build.json and
sidecar stamp identify main41f8271. All13ZIP members match the retained kit;
11helpers match the current source byte-for-byte. Paths, duplicates, case
collisions, symlink modes and aggregate size were checked; all four source
version fields equal0.1.0. Actual Authenticode observation: **NotSigned / None**
on this exact NSIS; no control bypass was attempted. Offline WebView2 membership
has prior static NSIS-listing evidence, not a fresh install proof. No installer
or extracted binary is executed. Windows OS ISO and app-test ISO
are separate and neither is a customer asset in this slice.

CI220's existing log/report totals:883Python +159frontend +51Rust +35legacy.NET
=1128 independent framework tests;21packaged-sidecar repeats separate.36existing
PowerShell checks are separate; repeated219/220 runs are not additional unique
tests. The previously authorized host harness exit0/84.137s/residue0 is dated
tool-only evidence, not native app/installation. This docs-only PR adds **0
business tests**, and its own CI cannot qualify installation of another package.

## Readiness disposition and verification

The owner permits preparing a **conditional restricted first-install trial** if
no other device exists. This does not certify compatibility/data retention or
waive unresolved safety faults. Customer must receive the exact package-specific
disclosure **before installation**, affirm the synthetic-only limits, and agree
to proceed. Owner must separately approve the named asset, recipient/device,
distribution method and scope. Refusal, missing evidence, unsupported device or
unisolatable business data means **do not install**. No customer reply or approval
has been fabricated, and no existing platform refusal is bypassed.

| This slice's verification | Result |
| --- | --- |
| Latest main / working tree protection / current Issue and CI evidence | PASS, source/evidence inspection only |
| Retained main ZIP/NSIS/EXE/sidecar hashes and build identity | PASS, read-only files; no installer launch |
| UTF8, Markdown links/anchors/fences | PASS,263local link/anchor targets across the11documents including the design; no replacement characters or broken targets |
| Whitespace and staged privacy | PASS, git staged diff check and actual Windows PowerShell5.1 privacy script exit0 /575tracked-index paths; no runtime/script/test diff |
| New local native GUI / SQLite data change / installation | NOT RUN; docs-only; no business database accessed |
| New local full product regression/build | NOT RUN / not applicable to Markdown-only changes; PR CI separate |
| Qualified installation/offline/upgrade/OS reboot | BLOCKED; no qualified device established |
| Restricted-trial customer agreement / first installation | NOT RUN; agreement is a prerequisite, not presumed |
| Release / production / final UAT | NOT APPROVED / NOT RUN |

Raw package/VM/log/image/database material stays local. Preserve the earlier
[143 audit](2026-11-28-issue-143-preview-audit.md),
[tour qualification](2026-11-29-issue-143-tour-qualification.md),
[153 layer matrix](2026-11-29-issue-153-native-faults.md) and
[35 historical install preflight](2026-12-01-issue-35-main-offline.md) as dated
evidence. This current audit supersedes their missing-feature summaries only
where the matrix above identifies later merged implementations.

Local-only evidence index: `issue-143-preview-readiness-evidence/verification.local.json`
and its read-only validation script; source inventory includes exact last-changing
commits, checked content hashes and checkout UTCmtimes. Local signatures/package
paths are not uploaded. The eleven-document audit adds zero runtime files or
tests; the staged diff must remain documentation-only before commit.
