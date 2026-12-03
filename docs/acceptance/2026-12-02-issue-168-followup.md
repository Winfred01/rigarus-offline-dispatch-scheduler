# Issue168 follow-up native regression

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
