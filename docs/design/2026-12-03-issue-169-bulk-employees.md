# #169 — Bulk Add Employees dependent design

Status: **design review only; product BLOCKED** by168stage acceptance and the
human-merged, qualified [employee/skill foundation](2026-12-03-issue-169-employees.md).
This is planned PR B, not a second product branch based on unmerged PR A.
The current owner explicitly added bulk employees to169 on December3,2026.
WorkItem skill minima/scheduling changes remain a subsequent independent slice.

Implementation tracking: [Bulk Employee Import child #175](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/175).

## Design compliance and reuse

Same live main42d217b, required source revisions, original L17/L20 image/text
inspection and authority evidence as the linked checklist. L17's availability
upload is not employee creation. The employee directory is the entry location;
L20's actual dated staff remain independent. No new page/module is needed.

Reuse bounded file reading and the interaction pattern from `bulk-projects.tsx`,
row diagnostics/column coordinates from `import_preview.py`, and transaction-time
revalidation from `bulk_project_store.py`. Those are **patterns**, not a complete
employee import engine: the current project store has no employee receipt,
name-policy, selected-row/tag/preset contract or durable unknown-result protocol.
Do not copy its project Update outcome or tell an employee user that any503
proves no commit. Keep existing project import unchanged.

Current uv.lock pins openpyxl3.1.5 and defusedxml0.7.1; installed distribution
metadata says MIT and PSFL respectively. No new JS spreadsheet dependency or
Office/Excel automation is proposed. The existing bundled project import already
uses openpyxl. Upstream [license and XML security guidance](https://openpyxl.readthedocs.io/en/stable/)
confirms these are separate concerns. Retain notices and prove the hardened
parser/template path in the packaged sidecar; a dependency's presence is not
XLSX employee support or blanket security qualification. No online service needed.

## Compact operator flow

People → Employees retains **New Employee** and gains **Bulk Add Employees**
when B is implemented. One existing-style Dialog with Input / Review / Confirm,
step count, Back, Cancel/Close and keyboard focus return. Scroll inside the
preview; no technical DB/schema/HTTP/JSON terms in normal instructions.

1. **Input:** paste Excel cells including headers; upload CSV/TSV/XLSX; download
   blank English or Chinese template. File input is local and read-only. Keep
   source name/sheet/line coordinates; file names are not durable machine paths.
   Select a sheet explicitly if several contain data; do not silently import all.
   Foldable mapping lets the operator resolve unknown/ambiguous columns.
2. **Review:** every parsed row visible/pageable with source row, resolved Crew,
   Level, explicit tags/preset revision, Active/eligibility, status and field-level
   correction. Create / Duplicate–Needs Review / Invalid / Skip are distinct.
   No invalid/unresolved row is preselected. Apply an existing preset to selected
   **new preview rows** or a common confirmed Level to blank rows explicitly;
   show origin of each filled value and invalidate the previous review.
3. **Confirm:** exact selected employee count, skipped/error/unselected counts,
   approved new tag count, unresolved Crew/duplicate warnings and Create Only
   summary. “Create N employees” sends one request. Unknown Crew never becomes
   Unassigned unless the user explicitly corrects that cell and previews again.

Success lists exact new business numbers/names and internal reference IDs;
Open newly created employees uses returned IDs, not approximate search. Allow
subsequent existing single-employee Crew/skill editing and Availability navigation.
Do not bulk overwrite old employees. General mass preset/Crew updates to existing
people need a separate reviewed operation; applying a preset to new input rows
already satisfies the requested quick-fill workflow without violating Create Only.

Input/file/mapping/row selection/default/preset edits invalidate old confirmation;
late responses cannot repopulate another source. Duplicate Preview/Confirm are
guarded. Before dispatch, Cancel/Escape writes nothing; after dispatch, Close
does not imply cancellation. Preserve the original pending request after Timeout.
Storage/receipt read failure never shows success or an empty import. Keyboard
Tab/Shift+Tab/Space/Enter/Escape, named scroll regions, live counts/errors and
Narrator need actual native verification. No giant buttons or nested modals.

## Template and strict value mapping

| Canonical English header | Chinese alias | Resolution |
| --- | --- | --- |
| Employee Name | 员工姓名 | Required text, existing100-character/NUL rules |
| Employee Number | 员工编号 | Optional business string; preserve leading zeroes; never internal Id |
| Home Crew | 所属班组 | Blank → Unassigned; exact unique Crew match, otherwise review/error |
| Skill Level | 技能等级 | Existing explicit integer1/2/3; blank invalid unless operator explicitly fills a common Level |
| Skill Tags | 技能标签 | Explicit pipe-separated names; normalized lookup, unknowns need named creation acknowledgement |
| Skill Preset | 技能组合 | Optional exact unique preset, resolve/pin revision then copy explicit IDs |
| Foreman Eligible | 领班资格 | Optional; blank uses existing false, never certification/appointment |
| Active Status | 启用状态 | Blank uses existing true, displayed in Review; explicit Active/Inactive or 启用/停用 |

Proposed booleans: explicit true/false, yes/no, 是/否 only for Foreman field;
no loose truthiness. Active has its own mapping. Preserve existing defaults as
observed behavior, not invented approvals. No Driver Approval/qualification
import column; independent Unverified state is retained. Tag named Driver does
not change it. IDs/number-looking text in XLSX must be text; reject numeric
business-number cells rather than guess lost zeroes. Generic “ID”, duplicate
canonical aliases, one column mapped twice or conflicting mappings require
correction. Unknown columns require explicit Ignore or supported mapping.

Proposed tag token contract: pipe separates names, outside whitespace trimmed,
duplicate resolved IDs collapse to one. Reserve pipe within new importable tag
names only if this rule is approved in foundation design; do not silently split
a pre-existing literal name containing that character. Do not reuse label strings
as trusted IDs, certify skill proficiency or invent groups from Crew names.

## Parsing, file and computation budgets — proposed engineering bounds

- At most5MiB raw file/paste UTF8,7MB encoded request,250 nonempty data rows,
  20columns,10worksheets inspected and one selected data sheet. This meets the
  requested100–250XLSX rows; existing project2000-row limit is not copied silently.
  Show the exact limit and reject the whole oversized input, never truncate it
  into a successful preview. At most2000characters per source cell and50tags per
  employee; recheck catalogue/per-request bounds before implementation.
- CSV/TSV: strict quoted reader, UTF8/UTF8-BOM; CRLF/LF and quoted multiline
  values retain physical line ranges. Unsupported encoding shows a conversion
  instruction; no silent character loss. A pasted tab field is not a comma list.
- XLSX: magic/ZIP/member validation before openpyxl; at most1000members and25MiB
  expanded content; reject duplicate/case-colliding/unsafe paths, encryption,
  macros, external relationships, malformed XML and impossible worksheet bounds.
  Read-only, data_only=false, keep_links=false, explicit defusedxml availability.
  Formulas/error cells are Invalid even if cached values exist; no evaluation,
  Office launch, link following or shell execution. Reject xls/xlsm/unknown formats.
- Typed CSV fields are never evaluated. Formula-like prefixes cannot execute;
  templates generated as text cells and any diagnostic/download spreadsheet must
  guard formula injection. Do not mutate legitimate source names just to hide
  errors. Templates contain headers/instructions and optional labelled synthetic
  examples; downloading does not create employees or tags.
- Bound parser memory/time in an owned cancellable worker, proposed15s/128MiB
  and2MiB complete preview output. Process-level enforcement must be demonstrated
  in the packaged sidecar; a thread timeout alone does not terminate a malicious
  parser. Failure to enforce a bound blocks that input path, not a false PASS.

## Matching and whole-batch transaction

1. Preview has a versioned format, canonical source hash, profile UUID, selected
   source rows, mapping/default provenance, employee/catalogue/preset/Crew
   observations and preview fingerprint. Resolve existing IDs/revisions server-side
   in one coherent read. UI field checks are assistance only.
2. Nonblank business-number key collisions in DB or file are not Create rows;
   no update/merge. Exact normalized names and suspicious near names are Needs
   Review, not an identity match. The owner must review the no-number and
   similarity policy before implementation; do not invent a fuzzy-match score.
   Name-only unresolved rows cannot silently confirm. An explicitly reviewed
   “different person” choice must bind the shown candidates/source and be audited.
3. Same original file/canonical input and selected rows require previous-batch
   lookup even under a new request UUID. A completed import returns its result/
   review, not another silent creation. Retained row/batch signatures supplement
   unique numbers; they do not make names globally unique. Subset/reordered or
   changed files still recheck numbers, names and previous row outcomes.
4. Before dispatch persist the complete canonical selected-row request, retained
   review and exact version/profile/request UUID/payload hash
   in a separate employee-import namespace, using reviewed native storage/flush
   helpers. Never reuse or inspect130D10 or retire Draft pending. If another
   unresolved supported operation prevents safe coordination, refuse new import;
   do not erase its state. Recovery paths accept no arbitrary DB path or SQL.
   The bounded request carries typed selected values and source hashes, not an
   unbounded original workbook plus another copy of every preview row. Expired
   review/source evidence fails closed; receipt lookup remains possible and
   does not require re-importing the file or inventing a new key.
5. In BEGIN IMMEDIATE check profile/schema/maintenance, original idempotency key,
   payload identity, current selected rows, every duplicate decision, Crew/tag/
   preset revision and approved new-tag set. Stale → no employees; re-preview.
   Insert each selected employee, explicit skills, scalar/skill history, batch
   audit and immutable terminal receipt in this **same connection/transaction**.
   Count creation/skip/error by source row; do not call independently committed
   EmployeeStore.save in a loop. Concurrent unique-key conflict rolls everything
   back. Audit/receipt failure also rolls back. Existing people remain untouched.
6. Identical UUID/payload retries return the original full receipt; different
   content with that UUID is rejected. Timeout/close is Unknown, never “none
   saved”; query with the original key, and NotFound remains uncertain. Replay
   only exact retained content/key under the reviewed contract, not a new key.
   Validate complete outcome/profile/source/IDs/counts/payload before retiring
   an exact pending request. Keep local history/receipt after retirement.
7. Committed plus employee-list refresh failure stays Committed; Retry Reload
   is read-only. No repeat Create. Reopen shows the original result or unresolved
   request. Cancelling a preview has no audit/business write; definite rejected
   attempts may retain a sealed rejection receipt with no partial employees.

## Implementation Plan and dependency order

After168acceptance and **human merge of qualified PR A into then-latest main**,
create a new short branch for the bulk child Issue. Reuse existing layout and
extract only safe shared import/transaction helpers without changing project
import behavior. Proposed new Python modules: employee import parser, contracts,
store and API; frontend bulk-employees/state; one fixed Rust employee-import
bridge and separate native request storage. Exact names follow code review.

Strict loopback authentication/profile binding, UUID/ID/count/revision validation,
bounded bytes and whitelisted Preview/Template/Confirm/Receipt operations. React
never receives file-system DB paths or SQL. Any receipt/audit tables use their
own separately reviewed additive migration **after foundation**, not a guessed
reserved schema number. No source uploads beyond authenticated local loopback.

Run independent unit/parser, API/store/atomicity, Rust full-wire/journal,
frontend timing/focus and packaged tests. Then true synthetic Windows GUI for
paste/file/template, review/cancel/one confirm/reopen and logical SQLite deltas.
Test byte-identical old history/receipts plus expected new employee/tag/batch
tables separately; integrity=ok/FK0. Offline installer/VM qualification cannot
be substituted by CI or host reopen. No real customer migration/data test.

## Acceptance catalogue

All new feature cases are **NOT RUN**: no product implementation is authorized
past the unresolved predecessor. This is a test specification, not test evidence.

| Case | Slice / planned evidence | Expected result | Current status |
| --- | --- | --- | --- |
| E01 | A API+native, zero Crews | First employee saved without Home Crew | NOT RUN |
| E02 | A store+native reopen | Null Home Crew and stable employee ID retained | NOT RUN |
| E03 | A history+native | Link/unlink later; calendars/skills/history retained | NOT RUN |
| E04 | A API+native | Existing tags reused by ID, multiple memberships | NOT RUN |
| E05 | A revisions+native | Preset copies tags; later preset edit does not change employees | NOT RUN |
| E06 | A concurrency+native | Normalized duplicate tag rejected/reused without duplication | NOT RUN |
| E07 | B native paste |10new synthetic employees previewed and atomically created | NOT RUN |
| E08 | B native CSV/TSV |50rows, quoting and mapping accurate | NOT RUN |
| E09 | B native packaged XLSX |100and250rows; supported parser, bounds and template | NOT RUN |
| E10 | B API+native reopen | Same file/original-key retry has no duplicate employees | NOT RUN |
| E11 | B transaction/concurrency | Repeated business number prevents Create, no existing updates | NOT RUN |
| E12 | B parser+native | In-file duplicate rows each explained, not silently imported | NOT RUN |
| E13 | B API+native | Unknown/ambiguous Crew rejected; blank is legitimate Unassigned | NOT RUN |
| E14 | B transaction+native | Unknown tag requires exact creation confirmation; atomic on failure | NOT RUN |
| E15 | A+B parser/store/native | Chinese/English, special characters, text numbers/zeroes preserved | NOT RUN |
| E16 | B fault tests | Mid-employee/skill/audit/receipt failure rolls back whole selected batch | NOT RUN |
| E17 | B frontend/native | Back/Cancel/Escape before dispatch changes no business data | NOT RUN |
| E18 | A+B native | Reopen retains employees/skills and same-key Committed/Unknown state | NOT RUN |
| E19 | A+B SQLite | Integrity=ok, FK0, exact expected logical differences | NOT RUN |
| E20 | A+B migration/old binary/native | Existing employee/staffing/FullDay/Legacy/history/version/receipt preserved | NOT RUN |

Additional cases: malformed/encrypted/zip-bomb/formula workbook, duplicate aliases,
missing Level, inactive references, payload/receipt/profile mismatch, sidecar
failure, corrupt/unwritable pending, SQL Busy, late replies, duplicate click,
Committed-but-refresh-failed, preset/tag edit after review and two concurrent
imports. No new assertions may reduce current30s choice/12s exit budgets or
weaken Project Unicode/Foreman exact-selection and single-Save protocols.
