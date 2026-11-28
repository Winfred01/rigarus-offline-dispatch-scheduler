# Issue19 — coherent SQLite source/freshness verification, November28

## Baseline and actual source review

Main `60b8cec64bfd19193f2283e6484ae0387d10f19c`,140 human-merged. Main
CI46188007767 all3 jobs completed successfully after the initially recorded
in-progress state. Issue19 remains Open/M3 Demo C; direct pulls API returned no
open PR before this slice. Repository PUBLIC. Separate branch
`codex/issue-19-replanning-source`, pre-code checklist7532fa9 and refinement
f3d74d5; product `fea97317d5c69ef3999b04e265426ba6c09f9a7d`.
The root's unrelated README/language/design files remain untouched.

Reread current scope/delivery/architecture/model/acceptance/decision sections in
AGENTS880c79b,checklist d3b9bea,00 dc790cb,09/02/03/05 last1bf8341,
10 last93ed7c0 before the source decision edit;19 staged plan/gate dc790cb,
core56e1bca and acceptance dc790cb. Exact Git/SHA256/UTCmtime/read inventory stays
local. Code inspected: merged core, day reader/ReadBudget, current schema/identity,
daily raw conversions, single-item impact and existing source/freshness tests.
No fresh original UI figure inspection is claimed because no UI is changed;
refresh applicable originals before the later separate desktop comparison PR.

The owner's continuation advances the already named read-only source step. It
does not approve new business defaults. Edges, independent locks and positive
new/optional Before remaining confirmations remain explicit synthetic review
inputs under `rigarus-synthetic-fs-calendar-days-v1`. They are not read from an
invented dependency/lock table. Production policies/authority/Project allocation/
completion remain Proposed or excluded. See [pre-code plan](../design/2026-11-28-issue-19-source.md)
and [current decisions](../10-CLIENT-DECISIONS.md).

## Actual implementation

New `replanning_snapshot.py` exposes internal frozen CrewChoice,NodeInput,
ReplanningQuery,WorkInfo,ReplanningSnapshot and:

- `build_replanning_snapshot(Path, ReplanningQuery)` pins one query-only
  schema21 view and expected canonical profile UUID; every WorkItem shares that
  connection/read budget. Existing daily reader/converters supply current
  Crew/Project/Employee calendars, actual saved staffing, driver/Level/separate
  qualifications, actual Rig/conditions and exact-roster consent. Global nominees
  are observations only. Overlapping sources must agree.
- The snapshot binds raw day/legacy identities, notes (legacy notes queried
  explicitly), current revisions, selected Project labels/target index and native
  observations to a logical SHA and opaque source-path scope. Old AM/PM is never
  merged/converted/released. Actual saved Rig, cancelled notes and unrelated
  rows/history are retained. No data/schema/receipt/version/production write.
- `replan_from_snapshot(snapshot)` delegates to the unchanged pure kernel. All
  candidates stay Pending/Apply=false/Publish=false; its freshness remains Not
  checked. The adapter adds no scheduling policy or second safety algorithm.
- `check_replanning_freshness(path,snapshot,query=current_query)` refuses changed
  reviewed graph/locks/days/scope/sort/limit as Stale before I/O, otherwise rereads
  the retained exact query. Equal observations mean Current **at this read**;
  missing/moved/identity/context changes mean Stale. Omitted query explicitly
  means the retained review, not observation of external graph/lock truth.
  Busy/corrupt/unsupported/missing-file/deadline/limit/unknown failures propagate
  without Current or a partial success. This is no reservation/dispatch approval.

The current core cannot express every stale Rig observation whose current date
is outside the horizon but recorded occupancy remains inside. This adapter
explicitly refuses `OUTSIDE_HORIZON_RIG_CLAIM_UNSUPPORTED` instead of dropping
that safety claim. Active target FullDay dates outside the selected horizon also
refuse (`TARGET_FULL_DAY_SCOPE_OUTSIDE_HORIZON`) rather than truncating Before.
These are documented scope limits, not product completion or permissive fallbacks.

Technical bounds:64 nodes/100 global observed Crews,8192 supplied dated review/
member/Rig units **before canonicalization/open**, shared100k source units/8MB
materialization,30s SQL/end deadline and existing5s busy cap; existing core graph/
evidence/horizon/work/output bounds remain unchanged. A red regression first
showed oversized nested rosters could reach connect; the pre-open review bound
then fixed it. No wall-clock hard preemption of synchronous OS or pure work is
claimed. No DB/WAL physical hash, checkpoint, initialization or migration occurs
in the reader. The isolated test checkpoint only verifies logical equality.

## Real synthetic execution

The fixture creates temporary current schema21 with A/B/C, unrelated Project D,
staffed saved day Drafts and a legacy AM record with the same integer ID as the
first FullDayDraft. Explicit daily weekdays Working/weekends NotWorking,
employee availability, company-driver/Level2/SYN-Q policy and dated Rig choices
are recorded for this fixture only; none becomes a production default. Original
independent efforts A5/B2/C2, saved A Nov23–27/B Nov30–Dec1/C Dec2–3.

| Confirmed input | A proposed | B proposed | C proposed | Actual result |
| --- | --- | --- | --- | --- |
| A5→8 | Nov23–Dec2,8 dates | Dec3–4 | Dec7–8 | Pending/false flags; re-read Current; all-table logical digest unchanged |
| A5→2 | Nov23–24 | Nov25–26 | Nov27/30 | Pending/false flags; re-read Current; all-table logical digest unchanged |

Same inputs/order reproduce the same snapshot/result. A WAL writer makes an
official note/revision edit **between node reads**; the snapshot remains entirely
the old pinned view, then re-read detects Stale. Authorizer instrumentation proves
one read-only connection and no business/history writes. Logical equality,
integrity_check=ok and no FK errors were verified. Reopen/checkpoint is Current;
copying to another source path is Stale even with the same UUID. Adding an
unobserved employee does not create global Stale, while the observed employee's
outside-horizon native revision does conservatively stale the proof.

Known suspended driver excludes complete candidates. Missing availability stays
Pending; missing members/Rig choices never inherit saved actual evidence. Unknown
locks/incomplete graph coverage cannot produce a complete-looking plan. Site/
person labels, raw legacy notes, saved note/revision, daily calendars/availability,
driver, policy/qualification, Rig maintenance and consent edits all invalidate.
No customer database, protected130 request or native Restore action was used.

## Commands and measured verification

| Layer / actual command | Outcome |
| --- | --- |
| `uv sync --locked --group bundle` | PASS,Python3.13.7,27 packages |
| `ruff check .`; `ruff format --check .` | PASS,147 files |
| Targeted `unittest ... -p test_replanning_snapshot.py -v` | PASS,27 cases57.260s, then the final additional scope/native-revision case PASS0.872s; final full run covers all28 |
| `python -m unittest discover -s tests -v` | PASS,771 tests/369.202s process,900s cap; includes all28 new source cases |
| `npm ci`; `npm run format`; `npm run build` | PASS; npm audit reports0 vulnerabilities |
| `npm test` | PASS,103 tests,4.717s |
| Cargo1.95.0 `fetch --locked`, `fmt --check`, locked custom-protocol Release build/test | PASS,27 Rust tests2.68s |
| .NET locked restore, whitespace verification, Release build/test | PASS,35 tests (2+16+17),zero warnings/errors |
| `Build-RigarusSidecar.ps1` | PASS,matching isolated sidecar built |
| Explicit packaged-sidecar `test_sidecar.py` | PASS,18 repeated cases33.012s; not additional independent tests |
| Windows Release / `npm run tauri -- build -- --locked` | PASS,development x64 Release/NSIS built,not installed |
| Windows PowerShell5 `Test-TauriAcceptanceHarness.ps1` | PASS,synthetic harness/protocols,not real GUI/install |
| Staged privacy/UTF8/fences/links/diff | PASS,final staged record checks |
| New exact-head Windows CI | NOT RUN before Draft PR creation; linked PR final status supersedes this earlier timestamp |

Raw stdout, temporary databases, diagnostics and binaries remain local/ignored.
Distinct automated total **936 =771 Python+103 frontend+27 Rust+35 .NET**.
Targeted27+1 source checks and18 packaged-sidecar tests are repeated subsets,
not added to936. The initial fixture-argument error was corrected before these
passes; the nested-input red regression preceded its pre-open bound fix.
Build and API/loopback regression use the connected development host. The new
source adapter has no HTTP/Tauri/desktop entry point; packaged-sidecar tests
regress existing routes, not a native chain workflow. No installer is launched.
No schema migration is added; existing full regression retains schema21 upgrade/
Restore/history tests. Compilation and kit upload do not pass licensed offline VM
installation/upgrade/WebView2 supplementation/OS reboot or customer acceptance.

Development build version0.1.0 at productfea9731, SHA256 (new task artifacts;
earlier installers are not overwritten or distributed):

| Artifact | SHA256 |
| --- | --- |
| Native EXE | `372c49c1295158cce903c9185c192e1a191e83e3d175e6e085c2ba767c48380b` |
| Matching sidecar | `836966a0b097549cdd8e7c5a53d287d566c6f0c8148be973e55f54c0f8c97c05` |
| NSIS x64 setup | `9283ca65bf258d330a0efff28f39760ec730b85ed3cec7f7730892529ce1f2e0` |

## C01–C18 scope update

| Case | Status within this explicit internal synthetic source slice |
| --- | --- |
| C01 | PASS: actual SQLite A5→8 propagation, unchanged logical data |
| C02 | PASS: actual SQLite A5→2 proposals, no completion inference or stored movement |
| C03 | PASS: inherited kernel lock/combinations regression; source unknown locks refuse |
| C04 | PASS: no inferred dependency, explicit incomplete coverage refuses |
| C05 | PASS: inherited typed graph/cross-Crew/Project regression and actual parent checks |
| C06 | PASS: persisted calendar/gap/consent sources and existing date-boundary regression |
| C07 | PASS: independent positive effort, estimates retained as reference only |
| C08 | PASS: actual raw resource context, known blocker/unknown evidence distinction |
| C09 | PASS: typed IDs/notes/staff/actual Rig/cancelled/unrelated logical history preserved |
| C10 | PASS: deterministic query/snapshot and actual Current/Stale; supplied graph/locks are not stored authority |
| C11 | NOT RUN: no chain desktop Cancel/Escape/late-reply interface |
| C12 | PASS: internal SQL schema/corrupt/missing/busy/unknown/deadline/row/byte/nested-input boundaries; no HTTP transport claim |
| C13 | NOT RUN: chain confirm/write not implemented |
| C14 | NOT RUN: chain atomic SQL/audit/recovery not implemented |
| C15 | NOT RUN: chain idempotency/concurrent writer/commit-refresh not implemented |
| C16 | NOT RUN: chain UI/keyboard/Narrator not implemented |
| C17 | NOT RUN at record commit: local regression/build/privacy PASS; new-head PR CI still must finish |
| C18 | BLOCKED: qualified licensed offline VM/customer/production gates |

Later PR/Issue comments must report the exact final tested head and CI. A failed
or still running gate is never borrowed from merged140 or old main. No merge,
Issue closure, Release, deployment, new production gate or customer UAT occurred.
Next smallest independent slice: refresh original UI L08/L12/L13 and review a
whitelisted read-only multi-WorkItem Before/After desktop contract. No raw source
snapshot exposure, chain Apply or production policy is authorized by this adapter.
