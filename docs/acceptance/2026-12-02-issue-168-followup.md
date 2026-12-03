# Issue168 follow-up native regression

Latest code/native verification is recorded in the
[final navigation remount regression](#final-navigation-remount-regression).
Earlier results below retain their original8a74fd5 provenance.

Continuation of human-merged [PR170](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/170)
in [Draft PR171](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/171).
The owner requested further UI corrections on December2,2026 (America/Edmonton).
Merge170 is not stage-one acceptance. Stage169 remains **NOT STARTED**.

## Source and scope

The [fresh Design Compliance Checklist/plan](../design/2026-12-02-issue-168-followup.md)
records the required repository revisions, rechecked DOCX hash and original
L01/L06/L15/L16 figures/text. Reference images are concepts, never native evidence.
Source documents provide requirements, not authorization for release/production
procedures. The DOCX and original embedded figures remain local.

Code changes: shared `schedule-navigation.tsx`; auxiliary/compatibility routing
in `schedule.tsx`; validated one-shot Assign in `project-assignment.ts` and
`day-workbench.tsx`; initial WorkItem only in `day-editor.tsx`; request consumption
in `main.tsx`; neutral heading/table label and explicit Full Day tooltip in
`projects.tsx`; validation-table spacing in `desktop.css`; three focused handoff
tests. No backend/Rust/API/schema migration, Crew/skill changes or production gate.

The Project Assign handoff waits for the coherent real read and validates both
Project and WorkItem. It cannot silently use another/first item. Opening does
not infer Crew/workers, Save or replay a request. Existing recovery-journal
reconciliation takes precedence. Cancel consumes the handoff and focuses a
connected Full Day toolbar control. Legacy AM/PM is explicitly reachable.

## Exact native provenance

- Runtime source: `8a74fd5ba17489b7436f82d23b1da02799148cd8`, based on main
  `b3b7cb5d1834c89e6ca98e271017d8ac371d81d6`. Remote/local source trees verified
  equal: `da4251b64f0b654b644bebe428f91b450ae4c13f`.
- Real Tauri EXE SHA256:
  `FBF4478D0B4CB56326F715DC2C7D4B4227FA03E55A5FAEDEF594C95938891950`.
- Bundled sidecar EXE SHA256:
  `022A593E73823F668635E91D9220A91405DA994437497874F0B7AD861A0C57FB`.
  External onedir build stamp independently verified as runtime8a74fd5.
- Local native build used existing project-local toolchains, no bundle/release
  packaging. Each launch checked binary hashes, source stamp and synthetic marker.
- Native captures: December2 local evening (December3 approximately04:17–04:22 UTC).
  Development-host registry values: Windows10 Home,26H2,build26300,UBR9974.
  These raw values do not qualify a Windows VM license/edition.
- Host network connected; actual app used ordinary bundled local loopback
  FastAPI/SQLite. No browser prototype, injected DOM or simulated backend.
- Eight original1442×992 JPEG window captures, individually visually reviewed.
  Only synthetic SYN projects/people/profile; no unrelated overlay. No image
  reconstruction or editing. Exact paths/blobs added to the privacy allowlist.

## Actual regression cases

| Case | Expected | Actual |
| --- | --- | --- |
| N01 L01/L06 shared navigation | Employee Week has Job/Crew/Rig/attention/weekend/staffing/calendars; Published unavailable; explicit compatibility | **PASS**. [Employee Week](native-168/followup-employee-week.jpg). Employee→Rig→Employee preserved Nov29–Dec5 and returned normally. |
| N02 employee switch | Old employee cards replaced using actual selected worker | **PASS**. Employee1 had2 FullDay visits; [Employee2](native-168/followup-employee-switched.jpg) had1 exact LegacyHalfDay1 PM visit, WorkItem2,revision2. No HomeCrew attendance inference. Borrow-save not executed. |
| N03 calendar modes | Shared modern navigation survives independent legacy mode | **PASS**, [Working calendars](native-168/followup-calendars.jpg). Entered daily evidence then explicit Legacy AM/PM Existing Records without saving. |
| N04 L15 directory | Neutral heading, original Site text and detail selection | **PASS**, [Project directory](native-168/followup-project-directory.jpg).26 projects,selected non-first SYN-10,Site0010; no false Unscheduled heading. |
| N05 exact Full Day Assign | Correct non-first item, no default Crew/workers, gates retained | **PASS**, [Full Day editor](native-168/followup-assign-full-day.jpg):SYN-10/WorkItem10,Dec2,Select a Crew,Unknown staffing,Save disabled; no AM/PM selector. |
| N06 cancel/focus/consumption | Escape writes nothing, focus returns, revisit does not reopen | **PASS**, [Cancel focus](native-168/followup-assign-cancel.jpg). Focus on New/Recover Full Day Draft. Left through compatibility/Employee Week and returned Job Schedule; editor did not reopen. |
| N07 old-granularity access | Explicit compatibility retains old saved PM | **PASS**, [Legacy](native-168/followup-legacy.jpg). Banner and selected compatibility entry; retained SYN-2 PM/Employee2; modern Employee Week exits compatibility. No legacy write. |
| N08 empty table | Separated headers across real table width | **PASS**, [Weekend spacing](native-168/followup-weekend-spacing.jpg). No matching visits; approval still unavailable. |
| N09 close/reopen | Normal app reopen, no Assign replay or forced tour, retained data | **PASS**. Reopened exact same EXE/profile; Job Schedule loaded normally, no editor/tour forced. Closed normally again; no owned EXE/sidecar remained. |
| N10 stale/malformed target | Missing/reassigned/unsafe IDs fail, no first-item fallback | **PASS automated**,3 new handoff tests. Native injected read failure/missing target and pending-journal subcases **NOT RUN**; no journal manipulation. |

Native select-popup automation reported an occlusion error and then an uncertain
refresh. Fresh window inspection confirmed the actual Employee2 selection; no
blind repeated write or alternate UI automation was used. This was a tooling
observation, not a product PASS inferred from an error.

## Tests and preservation

- Full frontend **166 PASS**,0 failed/skipped,5.915s; includes the3 new exact
  Project/WorkItem tests and existing Python-backed backup/recovery contracts.
- Prettier,TypeScript no-emit,Vite production build **PASS**. Existing minified
  bundle warning approximately507KiB remains; no extra dependency introduced.
- Privacy **PASS**,617 staged paths; disposable-index negative cases rejected
  an unknown image path and changed bytes at an approved image path. The local
  negative-test helper's exit propagation was corrected after its successful
  rejection checks; no repository safety assertion was removed.
- Real bundled sidecar/native release-profile build **PASS**. CI is recorded per
  exact head in171, including [runtime run230](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47033953808).
  The final PR comment/checks record completed results for the later evidence
  head separately; earlier170 CI is not substituted for current checks.
- New independent schema21 fixture copy checked before/after/reopen. Full-table
  logical digest remained
  `45ce456eb3a77c4e679d7eda987d5bc933bccb2fc55b1d06944762288671bbad`;
  integrity=ok,foreign-key violations0. No business-data writes were performed.
- All production and synthetic test-write gates stayed closed. No customer data,
  protected130 D10 state, backup/history deletion or unresolved journal touched.

## Disconnected VM UAT — separate limitation

**NOT RUN**: qualified disconnected Windows VM installation,upgrade/reinstall,
WebView2 qualification and OS-restart retention. Development-host loopback,
normal app reopen, CI and screenshots do not establish these results.
No VM creation,Hyper-V/network/security/license change or physical-host reboot
was attempted. Existing expired Evaluation VM evidence is historical, not a
qualified replacement. The owner does not require creating a VM for the first
Preview; that does not turn missing UAT into PASS or authorize distribution.

## Remaining gaps and acceptance

The three named UI differences and empty-table spacing are corrected. General
unsupported writers remain explicitly unavailable: production Publish,Published
history/formal exports,recurrence/FullDay exceptions,durable attention resolution,
weekend/maintenance editing,general atomic batch/Undo and availability import.
Identifier natural-number ordering remains the existing open Issue45 proposal;
this slice preserves lexical identifier display/sort and numerical quantities.
Other native error/accessibility/resize subcases not listed as executed remain
NOT RUN. No blanket L01–L25 parity/customer/UAT acceptance is claimed.

Owner stage-one acceptance **PENDING**;169 **NOT STARTED**. No agent merge,
Issue closure,Release or installer/Portable ZIP publication. Original170 evidence
is retained as historical before/current evidence, not relabelled for this EXE.

## Native captures and hashes

Employee Week:
![Shared Employee Week navigation](native-168/followup-employee-week.jpg)

Exact Assign:
![Correct Full Day WorkItem handoff](native-168/followup-assign-full-day.jpg)

| Capture | Bytes | SHA256 |
| --- | ---: | --- |
| [followup-employee-week.jpg](native-168/followup-employee-week.jpg) | 147675 | 35d8e609345df00ea2963ed72c33f451460a03fd979e4aae2a8857bab06ea314 |
| [followup-employee-switched.jpg](native-168/followup-employee-switched.jpg) | 151266 | 4662e43b9755c3d18050546330af0184ed1677196ad194f6d44dd16f8ce9c948 |
| [followup-calendars.jpg](native-168/followup-calendars.jpg) | 115366 | b4f27b27d6a90b3266da5c40bddcebb3b51a49ed2f0bd6fd760170145382be31 |
| [followup-project-directory.jpg](native-168/followup-project-directory.jpg) | 111109 | f788f7696c2fa5c0dd6006a0bf0fbe07f82f566162cd69e4ae07af845e477b49 |
| [followup-assign-full-day.jpg](native-168/followup-assign-full-day.jpg) | 116397 | c6feedb3a8ffa195db9de1931401550263066820b0ec1b6e88caf949dd5ab742 |
| [followup-assign-cancel.jpg](native-168/followup-assign-cancel.jpg) | 158183 | 1f3609edf4aa75b3fb13127c88c376f406c4b89b1854750593c1a17abdd1eb3c |
| [followup-legacy.jpg](native-168/followup-legacy.jpg) | 125926 | 9619678bd99185c6717dd9ed91099d29ed3b960d8b33907c64f8b2e1fcf12fea |
| [followup-weekend-spacing.jpg](native-168/followup-weekend-spacing.jpg) | 153472 | 064eb520914dc3a3b24f4748ba94276ce3f87aec7fd16fcf2ff9365ea4c3925b |

## Final navigation remount regression

Latest runtime: `89b93e4a98d8c839a0365006a385e8a1d5049a15`, source tree
`4c3bd0cf8590c7731dec417fb99fa6fb33be2060`. This adds explicit Legacy view routing
while retaining Main's separate calendar component key/cleanup. A local-only
boolean would be lost on that remount; the route now survives it. No schema,
API, writer, data conversion or production gate changes.

Final EXE SHA256:
`05DA3322441A2EA89D21497D2545143804E66813E51F4B4DF2A970414BB24E56`.
Sidecar EXE hash unchanged; its external build stamp independently verified as
89b93e4. Actual build PASS; frontend166/166 PASS again in8.225s after this change,
TypeScript and Vite PASS. [Runtime CI232](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47035502611)
and the later evidence-head CI are separate; final results are in171 checks/comment.
The eight earlier followup-* captures remain8a74fd5 evidence. The five final171-*
captures below are original1442×992 JPEGs from89b93e4, individually inspected;
no older screenshot is relabelled for this runtime.

| Case | Actual final EXE result |
| --- | --- |
| N11 calendar remount→Legacy | **PASS**: entered Working calendars, loaded real daily evidence, clicked its global Legacy AM/PM compatibility entry. [Legacy banner/PM record](native-168/final171-calendar-legacy.jpg) correctly appeared despite remount. |
| N12 Legacy→Employee Week | **PASS**: [modern Employee Week](native-168/final171-employee-week.jpg) restored the shared navigation, selected Nov29–Dec5 and actual Employee1 FullDay visits. |
| N13 current Projects/Assign | **PASS**: [Project directory](native-168/final171-project-directory.jpg),SYN-10/Site0010; [Assign](native-168/final171-assign.jpg) opened WorkItem10 Full Day, no inferred Crew/workers, Save disabled. |
| N14 close/keyboard | **PASS**: Close without saving; Tab moved to the next period control and Shift+Tab returned to [Full Day entry](native-168/final171-cancel.jpg), confirming the connected focus fallback. No Save. |
| N15 preservation/exit | **PASS**: after this runtime, same full-table digest45ce456e…71bbad,integrity=ok,FK0; normal close, no owned EXE/sidecar remaining. No OS reboot/offline qualification implied. |

Captured December2 local evening (December3 approximately04:30–04:32 UTC), same
marked synthetic profile/host/network conditions above. Privacy622 staged paths
and unknown-path/altered-blob negative cases must pass before evidence delivery.
The independent disconnected VM UAT section and all stage169/release exclusions
remain unchanged.

| Final capture | Bytes | SHA256 |
| --- | ---: | --- |
| [final171-employee-week.jpg](native-168/final171-employee-week.jpg) | 147581 | ebc9a2a3994d64b611ee6ec05c0e5ec989466990b0c8c1c79a41da525a862352 |
| [final171-project-directory.jpg](native-168/final171-project-directory.jpg) | 111257 | dca68def6be2df90dadc9da7e08d87503fe71feb730449e1b2be36f91aafa2d9 |
| [final171-assign.jpg](native-168/final171-assign.jpg) | 116311 | d549eac5ab3ec9c495d44f4fce7f455910680b1e1e045880443f6ab6afe9a93e |
| [final171-cancel.jpg](native-168/final171-cancel.jpg) | 158027 | e5c66cb578a6929b6515d64a61358ca73ca1c348b02809685ac06f6c8a6c5df5 |
| [final171-calendar-legacy.jpg](native-168/final171-calendar-legacy.jpg) | 125554 | 1c8eb67c4eb4cbf6b22fcf69464166246cbb6ff5faae8af83fdc98aa0bea4b3e |
