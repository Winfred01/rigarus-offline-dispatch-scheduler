# Issue168 — engineering evidence and remaining gaps

This is the stage-one review report for [Draft PR170](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/170).
It does not accept stage one, qualify stage169 or authorize distribution.
The [25-item matrix](2026-12-02-issue-168-ui-parity.md) records every L01–L25
difference, disabled writer and unexecuted native subcase.

## Source and binary provenance

Original November24 L figures and December2 addendum A–F were inspected in the
supplied December2 Employee Skills Fixed DOCX; the source hash, revisions and
Design-First plan are in the [design record](../design/2026-12-02-issue-168-ui-parity.md).
Supplied November28 plan/playbook v2.2 are reference requirements, not permission
to execute their release/production procedures. Original documents, figures,
database files, raw diagnostics and backups remain local.

Native captures were made December2–3,2026 in the real Tauri EXE and real
bundled Python FastAPI/SQLite sidecar, using its ordinary loopback API.
All published images were individually inspected and contain synthetic data.
They are the original capture bytes (JPEG), with no reconstruction, cropping,
redaction or prototype rendering. All are1442×992 window captures.
The exact-path/exact-Git-blob privacy allowlist permits only these reviewed bytes;
an arbitrary or altered image is rejected.

| Native build | Source commit | EXE SHA256 |
| --- | --- | --- |
| Before | b0679788d26756be5c2f277f37fb92b06ba955b6 | 026FB26CAF4C3DBDBAAFA72018703BD6A5F05A7D665230DA268486264A2D4ECF |
| After | 2cda6f879ad4793f247cf42070fe0ae8286be2a6 | B654609F25D118818659B2DC1BDE73F7526FE921E19C420BA23A7AFCBFD34800 |

After sidecar EXE SHA256:
`022A593E73823F668635E91D9220A91405DA994437497874F0B7AD861A0C57FB`.
Before sidecar:
`73EDAF6C3A3A2E7C7F60D4E72ED59091DE298052A39BF0D73CC0149DD3A5219E`.
The onedir build stamp was checked separately for its exact source commit;
a sidecar executable hash alone does not identify the external stamp.
Later evidence/privacy-only commits do not retroactively change these native
identities or claim a newly built EXE.

Development-host registry observation: ProductName **Windows10 Home**,
DisplayVersion **26H2**, CurrentBuild **26300**, UBR **9974**. These are raw
observed values, not an assertion of a qualified Windows VM edition/license.
The host remained network connected; application interaction used local
loopback. No network disconnection, fresh installation, upgrade, OS reboot or
qualified offline VM UAT was executed. No VM creation/Hyper-V change attempted.

## Synthetic data preservation

Two independent copies of a newly created schema21 fixture:26 synthetic
projects,3 Crews,4 employees and explicitly selected saved workers/actual Rig.
Fixture includes FullDayDraft1 and LegacyHalfDay1 in separate namespaces,
cross-year records, a known daily Unavailable date and otherwise Unknown cells.
Neither profile was a customer or protected130 D10 profile. All production
and synthetic-write test gates were closed during the read-only captures.

Before/after/reopen all-table logical digest:
`45ce456eb3a77c4e679d7eda987d5bc933bccb2fc55b1d06944762288671bbad`.
Final read-only checks on both databases: unchanged logical digest,
`PRAGMA integrity_check=ok`, zero foreign-key violations.
The app was closed normally; no owned desktop/sidecar process remained in the
subsequent process listing. This establishes fixture read preservation, not a
customer backup/restore or migration UAT. No migration is introduced in168.

## Regression checks

| Check | Actual result and scope |
| --- | --- |
| Windows CI for runtime2cda6f8 | **PASS**, all3 jobs, [run227](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47025116036). windows-2025, locked restores, privacy, .NET10 build/tests, Python, Tauri build/readiness and CI acceptance-kit assembly. CI artifact creation is not a Release. |
| Backend full suite | **886 PASS** in936.192s in that CI run; Ruff check/format PASS. Earlier local885 PASS preceded the additional employee search case and is not substituted for886. |
| Packaged sidecar | **21 PASS** in47.406s on loopback in runtime CI. Includes restart/authentication/default-closed gates. |
| Frontend full suite | **163 PASS**,0 fail,0 skipped at runtime2cda6f8; final local rerun in8.026s. Includes real Python recovery/backup contracts, range/date/filter and Locate identity checks. |
| Rust unit/contracts | **51 PASS** locally at9f81c2e; Rust files unchanged through2cda6f8. Includes actual Python projection/identity checks. Rust format and locked native build PASS. |
| Frontend production | TypeScript no-emit and Vite production build **PASS**; Prettier **PASS** in CI. Existing approximately506KiB bundle warning remains. |
| Native build | Before/after EXEs built from stated sources with no bundle; exact hash/stamp verified at launch. No new host software or system PATH change. |
| Native visual/interaction | Executed with partial/disabled results and NOT RUN subcases in the matrix; not a blanket UI/UAT PASS. |
| Qualified disconnected VM UAT | **NOT RUN**; installation/upgrade/restart qualification remains outstanding. |
| Evidence privacy | **PASS**,604 staged paths. A disposable index also rejected an unknown image path and changed bytes at an approved path; the real index was preserved. |
| Customer/owner acceptance | **PENDING**, separate from engineering checks. |

An attempted sandbox frontend rerun had recovery/backup bridge failures; the
authorized host rerun with the isolated Python environment passed all163.
No safety assertion was removed to obtain PASS. Raw output remains local.

## File changes

- Backend: `schedule_workbench.py` adds a separate bounded up-to364-date read
  window while retaining the7-date week/typed Locate contract and one pinned
  query-only snapshot; `daily_calendar_api.py`/`daily_evidence.py` add the
  employee-only same-month reader, at most31 dates; `roster_store.py` adds literal
  employee name/ID/HomeCrew lookup. Three corresponding backend test modules.
- Rust: `daily_evidence.rs`, `main.rs`, `sidecar.rs` retain fixed routes, strict
  complete response/profile/range validation and bounded native transport.
- React: `schedule-window.ts` plus its tests, `day-workbench.tsx`,
  `schedule.tsx` implement range/resource views, exact drill-down and week-scoped
  review. `daily-evidence-fields.ts`, `daily-evidence.tsx`, `employees.tsx`
  implement the real monthly employee reader/layout. `projects.tsx` adds
  pagination/current-page selection and the responsive directory/detail grid.
  `main.tsx` exposes real or explicitly unavailable entries; `desktop.css`
  provides the layouts, selected controls and evidence colors.
- Review evidence: design plan, this report,25-row matrix and24 reviewed native
  images. `Test-RepositoryPrivacy.ps1` pins their exact staged blob identities.
- No SQLite schema change, data conversion, production gate opening, merge,
  Issue closure, GitHub Release or Portable ZIP distribution.

## Remaining differences and next gate

Unsupported backend workflows remain explicitly unavailable: production Publish,
immutable Published history/formal export, recurrence and FullDay exception
writers, durable exception resolution, weekend consent editing, maintenance
editing, general atomic batch Apply/Undo and availability import.
These are not reported as implemented merely because an entry is visible.

Remaining UI differences include the older Employee Week subnavigation, lexical
identifier order (natural identifier order remains proposed in Issue45),
the backlog heading on an all-project directory, legacy Assign routing and
cramped empty weekend headers. Recommendation/Gantt display saved/date proposals
rather than fabricating resources or continuous project execution.

Owner review of this concrete stage-one result and the outstanding offline UAT
must be recorded before accepting168. Per the owner's sequence,169 is not
started: nullable HomeCrew, skill catalogs/presets, per-skill distinct-person
minimums and their additive migrations/test/UAT remain subsequent work.
No qualified replacement VM is assumed; creating one is not a prerequisite for
the first Preview and no host feature change is authorized by this report.

## Native before/after gallery

Schedule before:
![Real baseline schedule](native-168/before-1w.jpg)

Schedule after:
![Real current schedule](native-168/final-schedule.jpg)

Projects before:
![Real baseline stacked projects](native-168/before-projects.jpg)

Projects after:
![Real current project columns and selection](native-168/final-projects.jpg)

People before:
![Real baseline roster](native-168/before-people.jpg)

People after:
![Real current employee month](native-168/final-people.jpg)

## Capture manifest

Each before-* file belongs to baselineb0679788; every final-* file belongs to
runtime2cda6f8. The matrix links the corresponding interaction and its limits.

| Capture | Bytes | SHA256 |
| --- | ---: | --- |
| [before-1w.jpg](native-168/before-1w.jpg) | 142318 | e844c6565529f438f0651a5218f6e5f414fa0e02b97fd8a21f64c9e4ce0772d3 |
| [before-projects.jpg](native-168/before-projects.jpg) | 115925 | d3e5e983481f502665e8d18684397248d135aa8bdea2210386d79a8194dd08fa |
| [before-people.jpg](native-168/before-people.jpg) | 97492 | 6d5f48477ab32747569985eda8027c22e7b8c34bc1cb2b5775831df6fdeb1597 |
| [final-schedule.jpg](native-168/final-schedule.jpg) | 155854 | 32e87a3f352feb46fbb490b5b262db3a18cf43677682b233177a4aca9fc4d9c1 |
| [final-4weeks.jpg](native-168/final-4weeks.jpg) | 158019 | bf96b1258533143a890d52c03a75d8978cfc40b231ee2c3d93abbefd2821e8f0 |
| [final-gantt.jpg](native-168/final-gantt.jpg) | 171067 | fadff9bec2dca3ee6a2d0227d44eb8038e14b5327fdf28a13ffd2e67442335ea |
| [final-gantt-52-end.jpg](native-168/final-gantt-52-end.jpg) | 163066 | bdfbdb8704a8960c605cdacf6e75834bc90808f69aadba372a470f878fb6e09d |
| [final-locate-cue.jpg](native-168/final-locate-cue.jpg) | 157186 | fd04581d1b27d22f5a70cdc271cf960fd799ff49c773d340bd693d521589756b |
| [final-locate-cleared.jpg](native-168/final-locate-cleared.jpg) | 156014 | a8c29ffd752b0a2fb79f0a012312c2df068cba8fab1e71a928f38263a11e7294 |
| [final-detail.jpg](native-168/final-detail.jpg) | 156847 | 4ef5828722861627d0ecc43bb8af229f50b7bc31f5c2b0d1626986c5a3737506 |
| [final-review.jpg](native-168/final-review.jpg) | 194758 | 715140abb13d8b8ce1be1052ac60b4c74c5a099adfb18d0f8ecd8e27cb417e61 |
| [final-rig.jpg](native-168/final-rig.jpg) | 159368 | 3c54c746bd2e668560c32f74094e0a78ce4a25ad33e19ccd3a3bc392898d0d1b |
| [final-crew.jpg](native-168/final-crew.jpg) | 158117 | b3f18134431312a447819908ae0bacbad38b75a22a99b5ee5a4cd9e652bfb663 |
| [final-attention.jpg](native-168/final-attention.jpg) | 175692 | 82f2a108bc46141fd51dbd9848f266c0fd3ed5be062e3129e142707110cc02a4 |
| [final-weekend.jpg](native-168/final-weekend.jpg) | 147437 | 464879fb7d74f01d64f3ad76283ba12253e8a377af8b4e1acc5a724aff0e088c |
| [final-employee-week.jpg](native-168/final-employee-week.jpg) | 158692 | 46b0f3faf9ba3da1ea3c4934a92933f693ea55f37829f4b14a9c7e714c87ff36 |
| [final-export-preview.jpg](native-168/final-export-preview.jpg) | 145773 | acedfa3f6110e671d139072d5e36edb3cdb25956dcaa1f520768185b62cc13fa |
| [final-projects.jpg](native-168/final-projects.jpg) | 111805 | 218312b7c18a7cdc1e570453f6105f4b6c30433aefb78fe7ca4e6e345054f022 |
| [final-projects-page2.jpg](native-168/final-projects-page2.jpg) | 111227 | 4759efda17c8644982b91bdec95ffdcbe16610dcc12073dc7d3ad80513a06335 |
| [final-people.jpg](native-168/final-people.jpg) | 159654 | 5c74f73140110ca0002f373afaf0b674cdc678a7a134d73a93562cad8eea3d64 |
| [final-month-limits.jpg](native-168/final-month-limits.jpg) | 164939 | b5f5d4dc8dad165ee9af7ccf8e12c8bab883d7822d462b3444b212ef5bd57488 |
| [final-data.jpg](native-168/final-data.jpg) | 92002 | 0c1cc3ff3268e12d54452016f499a7b59c80843fdced06c74f2b4cd53a8ea015 |
| [final-backups.jpg](native-168/final-backups.jpg) | 122517 | e2a933d3d79f3691c97732d8b96a21adc8439e35a16948ca62b7edfbcd622dd6 |
| [final-reports.jpg](native-168/final-reports.jpg) | 92342 | 74e619c598cd03afd9ea06527da254da64e45f6355a5cc14e566fbbee8cf8d2b |
