# #168 — native employee month evidence

This bounded follow-up fills specific L17/L18 native read-only subcases. It does
not accept168, implement169, qualify an installer or relabel earlier screenshots.
[Pre-execution Design Compliance Checklist and plan](../design/2026-12-03-issue-168-month-acceptance.md)
was committed first as `9d352c6`. Baseline main is
`7aa3c2ca0e42c3e1386808fe10c1532bbb54f523` (human merge176).
No application, parser, schema, test assertion or production gate was changed.

## Exact native conditions and identity

Actual Windows desktop interaction: December3,2026,22:22–22:31 UTC,45 retained
UI observations. Windows11 Pro,25H2,build26200.9974; WebView2
158.0.4370.45. CIM reports Windows11 Pro; the legacy registry ProductName still
says Windows10 Pro. Do not reuse the earlier host/build descriptions as current.
One physical adapter was Up; this is a **connected development-host** test.
Window1442×992, ordinary100% renderer scale; no DPI/security/network changes.
Computer Use selected only the separately launched, owned test window. The
pre-existing review instance remained untouched and running.

Retained actual packaged runtime build stamp: `d1ba42951ffcdce613b9976d586d4a1bb2cd0a23`
(PR174 CI merge; kit records product head09094fd). Its entire src Git tree
`039d0aff30637b35a72cd1c8c497a327d8cc4f11` equals this main's src tree.
This proves source equality; it does not claim a newly compiled main installer.

| Retained artifact | Independently observed SHA256 |
| --- | --- |
| Rigarus EXE | e81600302e0e9a34e09fdda7d9fcb40d82a0ce6c037623304a06a67d7c1c0cf9 |
| Sidecar EXE | 844fe5423387e9d70b80c5f1539871c28ec3d3d84924b4d9862af1123444efc3 |
| NSIS member,316331957 bytes | c0f3bc2ab875f03398d7b7b843095fdf44d20ae630a0e84f084cca1f34ca5994 |

The NSIS member was hashed from the retained CI archive; it was **not installed
or executed**. Native tests ran the existing Release runtime and matching sidecar.
Only child-process smoke root/WebView preferences were supplied; all inherited
RIGARUS/WEBVIEW2 overrides were removed first. No write-test flag was enabled.

New synthetic profile UUID: `dbe20275-a20c-450d-ab3b-da9507a07c76`.
Official test Stores created two employees, four Crews, one Project/two WorkItems,
FullDayDraft1 and LegacyHalfDay1, daily histories and raw availability. A has
explicit December3 Unavailable, February29,2028 Unavailable, and December4 raw
AM/PM Available with no daily assertion. B has December3 daily Available. The
later legacy edit intentionally makes A's earlier daily assertion Stale; its
negative is still retained. All fixture preparation preceded the before snapshot.
These are synthetic seeds, not UI writes or an actual fault during navigation.

## Actual native cases

| Case | Executed steps / actual result | Status |
| --- | --- | --- |
| M01 month and year navigation | Select A in People/Employees. December2026→Previous→November1–30; jump January12,2027→January1–31; Previous→December1–31; Next→January1–31. Exact ranges/cells observed. | PASS |
| M02 leap and invalid date | Jump February29,2028; exactly29 enabled dated cells and A's February29 Unavailable. Enter2027-02-29: Go disabled, explicit YYYY-MM-DD error, prior2028month retained. Today resets date/error safely. This is input rejection, not a native source-failure test. | PASS |
| M03 employee isolation | A December3 Unavailable/Stale→B December3 Available/Current→A Unavailable/Stale. Header, loaded employee ID and states agree. This serial switch is not a controlled late-response race test. | PASS |
| M04 independent half-day detail | A December4 resolves Unknown/Needs Review/NoDailyEvidence; AM and PM independently Available, change1/revision1. Detail echoes exact UUID, no daily change/revision, and no-save warning. Escape closes it. | PASS |
| M05 bounded keyboard flow | Observed visible focus ring: date input→Tab Go→Shift+Tab input→Tab Go→Tab Reload→Tab December1. Space opens December1 detail, Escape returns focus to that date, Enter reopens that same detail, Escape closes. No Save. | PASS |
| M06 normal reopen and preservation | Skip new-profile tour via UI; run reads; Alt+F4 own instance; reopen same smoke root/WebView; no repeated tour; People/select A again shows saved negative/raw-half states. Before/during/closed/reopened/final coherent snapshots equal; final owned app/sidecar/WebView processes0. Original review process1 retained. | PASS |

UIA text sometimes lagged the real screen immediately after an action. Read-only
reobservation confirmed final state; inputs were not repeated to force success.
The helper's focused_element often named RootWebArea even with a visible focus
ring, so M05 uses actual screenshots plus Space/Enter/Escape behavior, not that
field as sole proof. One reopen input reported missing coordinate geometry;
a fresh screenshot established geometry, then one People action succeeded. This
is a tool setup observation, not evidence of an application defect.

M05 is not a complete accessibility qualification. Narrator,high-contrast,
reduced-motion,480/613px and125/150/200%DPI: **NOT RUN this session**. Native
HTTP Timeout,SQLite Busy,missing owners/source and out-of-order requests remain
**NOT RUN**. No such composite case is promoted by the normal-path results.

## Coherent SQLite and local evidence

All43tables, schema objects and sequence state are covered by the existing
logical_digest on a pinned read-only transaction. Before/during/after/normal
reopen logical SHA256:
`d2ec54c9d35f1ba31d3fc6ade1b9e49a42294f262eea58039037da0bf7e4851c`.
Every observed integrity_check was ok; every foreign_key_check returned0rows.
Employee IDs1/2, Crews1–4, typed equal visit IDs, source histories/revisions and
all table counts remain equal. DraftVersions/RestoreVersions/RestoreReceipts
were0before and0after; this does not qualify nonempty version recovery. No pending
file existed or was created in this owned profile. WAL file size/hash was not
used as the data-preservation assertion. No migration or Restore was executed.

Raw observations, snapshots, fixture script and package inventory remain in the
owned local `issue-168-month-evidence` directory.45-observation JSONL SHA256:
`cd6c9fbf5cb7232e8d3b4dc74844e4622509b75a744073e576622f87bccb80bd`.
Before and final snapshot files are byte-identical, SHA256
`28233c80766ff7dbc2b41d7fef1d6cd241dd372af067b269942a7ace984207a3`.
Screenshots were visually inspected through the Windows tool; no raw screen,
database, log, backup or original DOCX is added to GitHub by this follow-up.

## Engineering checks and limits

- Existing Python daily-evidence suite: **8PASS**,1.883s, current worktree code,
  owned synthetic fixtures, bounded90s host subprocess. Initial sandbox execution
  stalled at its first case and was stopped only after exact test-worker identity
  verification. An intermediate host run lost its result to an incorrect local
  log destination; it is not counted as a PASS. Corrected recorded run above is
  the evidence. Default system Python also lacked openpyxl; fixture preparation
  used the existing restored test environment instead, without global installs.
- Existing frontend schedule-window suite: **4PASS**,0fail/skip, including leap,
  year bounds and equal numeric typed IDs.12independent automated cases passed;
  no new product tests were added. Six native scenarios are separate observations,
  not additional unit tests or Normal/Hidden full-suite qualification.
- Product locked restore/format/new Release/NSIS build and full local runtime
  regression: not applicable to this documentation-only diff; exact-head CI is
  reported in the Draft PR, not inherited from baseline CI245.
- Document checks: PASS,179 docs Markdown files decode as strict UTF8,
  638relative links resolve with0missing; git diff whitespace check PASS.
  Staged privacy PASS for632paths. No unknown screenshot allowlist entry or
  privacy-rule weakening is added.

No reproducible product defect was established, so no business code was changed.
Owner stage-one acceptance remains **PENDING**,169 product/migration **BLOCKED**.
Qualified disconnected installation/upgrade/OS restart remains **BLOCKED**.
No host reboot,customer data,130D10 access,153R13/R14/R19 requalification,merge,
Issue closure,Release or production Daily/Apply/Restore/Publish activation.
