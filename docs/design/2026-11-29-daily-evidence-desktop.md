# Daily calendar/availability desktop read-only compatibility

## Baseline and refreshed sources

Issue101 input/UI follow-up, related26/77/143; M5 inputs and pre-export pilot.
Public repository, fetched main `28611ccafd37380db2f6c0a50a6705c62d668eb1`.
146 and147 human-merged, no open duplicate PR. Main CI46219891767 running at
inspection, previous main CI46215396373 PASS. Independent branch
`codex/issue-101-daily-evidence-desktop`; preserve root README/design changes,
other worktrees and130 D10. The current owner instruction authorizes this
read-only UI/bridge, not new production writes or changed resolution rules.

Reread relevant current sections and checked existence/Git revision/UTCmtime/SHA:
AGENTS880c79b, checklistd3b9bea; plan00/model03a34e315; delivery095fc4122;
architecture02/acceptance05b542911; decisions10cfd7982;143 audit and71 follow-up
e7beb6f. Exact source identity inventory stays local. Sections cover current pilot
priority/human/data gates, daily14 receipts and legacy semantics, schema21, actual
workers and mixed-ID history, daily input migration/engineering gates and71's
remaining calendar/availability gap. Historical schema/UI statements are not new
business defaults. Checkout mtime is not policy authority.

Freshly extracted November24 original DOCX text and actually viewed L06/image58,
L15/image67, L17/image69 and L18/image70, with XML body35–38/80–83/89–98 as
locators (not rendered page numbers). Source SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
Original/images remain local. Prototype all-green Normal/monthly recurrence/leave
approval/print are concepts, not approved defaults. The owner explicitly selects
weekly read-only compatibility here; preserve current weekly shell/styles, unknown
blanks and independent daily evidence. No dedicated new daily UI original figure
is claimed; current components plus this explicit request specify the extension.

## Design Compliance Checklist

| Requirement / authority | Current implementation / change | Acceptance |
| --- | --- | --- |
| Current owner Full Day vs Legacy views;26/77/101 | Legacy editors exist; daily Store/API resolves independent evidence, no desktop read bridge | Separate labelled modes, default Full Day read-only; no write/control that implies approval |
| Daily14 confirmed no conversion, decisions99 | Reuse snapshot/resolve_daily; two legacy positives remain Unknown/Needs Review | Crew/Project/Employee positive/negative/missing/Unknown tombstone/stale preserved |
| WorkItem Project inheritance | Existing daily assessment resolves stored ProjectId | Project scope only, no WorkItem override; Crew and Project remain independent |
| Exact profile/provenance | Raw daily API lacks desktop profile identity/per-date revision | Minimal fixed read-only desktop projection from one mode=ro transaction, bounded7days and128KiB; no write token/path/SQL export |
| Rust fail-closed contract | Existing loopback token/Host transport, bounded request patterns | Validate UUID/context/version/dense dates/IDs/revisions/enums/flags/provenance/size before React; timeout/error never positive |
| L17/18 search/navigation and existing weekly UI | Retain existing Legacy editors/history; new shared daily panel | Search selected entity, prev/next/today/jump, reload, seven dates, detailed source/notes/legacy comparison; load/error/empty/inactive/narrow/keyboard |
| Source changes | Current resolver makes changed legacy receipts Stale | Manual reload and focus return reread; annotate last-loaded observation, no lock/live Current guarantee |
| Legacy paired Full day | Old FullDay input saves two slots | Clearly label Legacy AM+PM; preserve IDs, enums, saves/history and optimistic checks |
|143/D10 boundaries | Existing preauthorization and production gates | No Daily/Restore/Apply/Publish flags, export, search expansion, tour, migration or D10 action |

## Implementation Plan (before product code)

1. Add an internal desktop read projection beside the daily API: fixed profile
   identity read plus scope/id/ordered at-most7dates read. Use existing snapshot
   under one pinned query-only connection, bounded SQL/read time, include exact
   day event revision and raw half-day change provenance. Whitelist only needed
   fields; omit write review tokens, fingerprints and database paths. No Store
   resolution or schema/write-gate changes.
2. Add a fixed Tauri command/Rust module, no arbitrary route/action/path/SQL.
   Authenticate as usual, compare profile from status with response, bound bytes
   before JSON parse; strict shape/field/context/date/status/false flag checks.
   Distinguish timeout/storage/invalid response errors, never return partial data.
3. Shared React DailyEvidence panel with Crew/Project or Employee picker, search,
   week/date navigation and labelled Full Day/Legacy AM/PM/status/source columns.
   Reuse weekday/background/style variables, readonly details/notes and scroll
   regions. Distinguish Loading/Source Error/missing/Needs Review/Stale. Request
   identity/effect cancellation prevent older selection/reload replies; no previous
   owner's errors/details. Duplicate Reload disabled while pending. Focus/visibility
   return rereads current sources; per-entry Current means receipt at last read.
4. Wrap existing calendars in mode controls without changing Legacy algorithms,
   edit/save/history paths. Native modal prevents mode switch during an editor.
   Explicit Legacy wording for paired slots; adapt old harness entry to select
   Legacy before exercising its unchanged assertions. No new daily save controls.
5. Add real SQLite/API tests for all scopes, raw half-day positives vs no daily,
   negatives, explicit Unknown, source changes/Stale, per-cell and global revisions,
   identity, bounds/Busy/missing/corrupt/history consistency/no writes. Add strict
   Rust and frontend contracts plus dated cross-year/leap/switching scenarios.
6. Run locked restore, full Python/frontend/Rust/.NET and packaged sidecar,
   Ruff/Prettier/rustfmt, Windows Release/NSIS, privacy/docs and exact-head CI.
   Native isolated synthetic A–F: positive Crew, only-legacy employee, negative,
   official Store source edit and reread, selection switching, keyboard/narrow,
   normal reopen and supported old-workflow navigation. Logical digest/integrity/
   FK/journals before/after; intentional Store edit has separate baseline/delta.

## Limits and outstanding evidence

Native first-open inspection found the outer Schedule compatibility banner still
labelled the whole Working calendars page Legacy even while its new Full Day
mode was selected. Plan follow-up before correcting it: let the calendar's own
mode controls describe its source, retaining the legacy banner only for actual
legacy schedule views. Also distinguish a briefly unselected owner with loaded
options from a truly empty directory. No source/write behavior changes.
The first native screenshot also exposed that the mode strip used a nonexistent
style class. Reuse the existing view-tabs/current style so the active source is
visible rather than presenting two identical filled buttons; no global redesign.

No customer-policy ambiguity is resolved by inventing defaults. Full Day evidence
is not attendance/leave/driver/Rig/weekend/dispatch clearance. Source/profile errors
fail closed. Existing Legacy writes remain available only through labelled old
controls, not globally disabled. Full-day production writes remain closed.
Native fault/Narrator/DPI cases are NOT RUN until actually executed; qualified
offline install/upgrade/WebView2/OS restart BLOCKED without legal usable VM.
No automatic merge, Issue closure, Release, real data or130 D10 access.
