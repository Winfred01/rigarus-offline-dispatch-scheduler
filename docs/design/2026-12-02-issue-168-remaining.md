# #168 remaining parity continuation — Design Compliance Checklist

This is a fresh resumed-session inspection, not reuse of the previous checklist.
Baseline main: `2699990dab4676966184e762d481738b44efb6d3`, human merge of #172.
Repository visibility was rechecked: public. #168 is open, without a milestone;
#172 is merged and cannot accept more commits. Use isolated worktree/branch
`codex/168-remaining`, a new linked Draft PR, and report back to #172.

## Sources actually read again

Tracked file revisions below are last-changing commits, distinct from checkout
mtime. All required sources exist and were read at their relevant sections.
Root-checkout mtimes on this inspection remain December2 10:14:11 UTC; they are
checkout metadata, not authority. Exact per-file metadata stays in local evidence.

| Source | Revision | Sections read / applicability |
| --- | --- | --- |
| AGENTS.md | `880c79b` | Complete current instructions, including every resumed session, figures, isolated worktree, authority and traceable delivery; fetched main has identical content |
| DEV-DESIGN-CHECKLIST.md | `d3b9bea` | Baseline, source identity, requirements, conflicts, plan, results and delivery |
| 00-PROJECT-PLAN.md | `73f5813` | December1 Preview gate, November28 priority, November24 full local days, scope and M0–M8 / dependency table |
| 09-DELIVERY-PLAYBOOK.md | `73f5813` | Qualification versus restricted trial, pre-export gate, day-based gates and separate engineering/Demo/production gates |
| 02-ARCHITECTURE.md | `c98e6df` | Typed search, daily evidence, mixed Employee Week, weekly workbench, recommendation preview, exact saved-visit Locate |
| 03-DATA-MODEL.md | `b20bd30` | Current schema21 read-only evidence and schema13 additive Full Day compatibility, separate IDs, history, backup and cross-model occupancy |
| 05-DEMO-ACCEPTANCE.md | `73f5813` | December1 qualification, safe backup, nine-step guide, daily evidence and mixed Employee Week checks |
| 10-CLIENT-DECISIONS.md | `73f5813` | December1 trial boundary, November29 typed search/daily read-only decisions, November27 A/B/C authorization |
| #168 / #172 / current parity and native UIA reports | Current GitHub / baseline above | Open UI scope, explicit disabled unsupported controls, merged history, exact earlier evidence and remaining NOT RUN items |

The owner-supplied December2 Employee Skills Fixed DOCX remains local. Rechecked
SHA256: `1470b18ddc88b7b392953cd38be5c44441e40a8ce4531badf477b783058efa4c`,
14772003 bytes, source mtime December2 10:07:23 UTC. Filename/core metadata does
not authorize #169. The original L01–L25 relationship IDs rId62–rId86 were freshly
read from OOXML and their bytes matched all 25 cached originals. Figures were
visually reinspected in five labelled contact sheets; L04/L05/L08/L09/L17/L20/L21
were also inspected individually with adjacent explanatory text. These are HTML
concept reference screenshots, not implemented EXE screenshots. Pagination was
not verified; use L figure IDs, not invented page numbers. No original is uploaded.

## Requirement mapping and decisions

| Requirement | Authority / baseline | Needed change or preserved boundary | Acceptance |
| --- | --- | --- | --- |
| L04/L05 multiweek/Gantt | Confirmed UI scope; current grid has long ISO headers, tall wrapping summaries, tiny unexplained D segments | Compact numbered week headers, readable counts, explicit D/AM/PM legend, preserved full range/typed identity and actual discrete dates | R01 4W forward/back, filters, drill-down; R02 12/52W end scroll and exact typed Locate |
| L08 attention | Concept durable queue missing; current real saved checks exist | Preserve read-only checks; explicitly disable missing Re-scan/Preview Reschedule, never synthesize queue or timestamps | R03 populated real checks, unique typed row actions, disabled unsupported entries |
| L09/L20 saved table | Real typed API records; native nonempty weekend/staffing evidence incomplete | Improve table semantics/row action identity; preserve actual explicit workers and aggregate saved checks without inventing individual consent | R04 nonempty weekend, R05 Actual Staffing Inspect/Locate |
| L14 details | Concept lock/move/delay writers missing | Add explicitly disabled entry points beside existing supported actions; no new writer | R06 typed detail, keyboard/Escape/focus and disabled boundaries |
| L17/L18 month | Existing real daily/legacy reader | Inspect month/person navigation, independent states, real source-failure behavior and recovery | R07 month switch/year boundary, R08 failure distinct from empty, reopen |
| L01–L25 other remaining items | Current matrix retains partial/disabled/NOT RUN boundaries | Reconcile evidence; preserve lexical identifier sort, disabled batch/recurrence/maintenance/formal export/production recovery | Current matrix plus new report; do not assert blanket parity |

Confirmed Full Day rules supersede prototype AM/PM defaults. Prototype sample
counts, “Open capacity”, compliant states, recurrence precedence, queue persistence,
batch Apply and JSON reset are not authorization to invent domain behavior.
Critical business changes remain out of scope; #169 is expressly not started.

## Implementation Plan (before product edits)

- Product files: `day-workbench.tsx` and scoped `desktop.css` only unless native
  inspection demonstrates another small UI defect; update this plan first.
- Keep 1W/4W/12–52W contracts, date bounds, actual saved-date segments, exact
  kind/ID/revision Locate, filters, busy/error/empty distinctions and existing
  recovery/editor buttons. Do not hide/remove supported features.
- Add semantic labels to saved-record tables and exact row action groups. Add
  disabled concept entry points; all disabled controls must remain disabled.
- No API, Tauri IPC, backend/domain, SQLite, data contract or migration change.
  Existing real reads, safety checks and closed production gates are reused.
- Verify TypeScript, format, existing frontend/Rust/backend/Windows CI and staged
  privacy. Use actual built EXE and packaged sidecar, isolated synthetic profiles
  created/copied through official stores/SQLite backup; record UUID/digest/hash.
- Native interactions/screenshots use computer-use APIs. Do not mix direct
  PowerShell UIA automation in this session. Raw diagnostics, original DOCX and
  databases remain local. Only individually reviewed synthetic captures may be
  added with exact path/blob privacy allowlisting.
- Exercise normal, empty, failure/recovery, cross-year, scrolling, keyboard/focus
  and restart conditions. Results remain NOT RUN until executed. Preserve earlier
  evidence provenance; do not relabel #172's binary/CI as this build.
- Disconnected VM UAT is separate NOT RUN (no qualified prepared VM); no Hyper-V,
  host restart/network/security changes or installation. No release/Portable ZIP,
  merge, Issue closure, customer data or protected #130 D10 operation.

Owner/customer stage-one acceptance and production permission remain pending;
engineering evidence and a human merge do not grant either.

### Native comparison amendment before the follow-up CSS/header edit

The first built `6c3ab80` EXE exposed inherited generic section padding/border on
the new multiweek wrapper. It consumed grid height and was not accepted as the
final layout. Remove that inherited panel decoration on this wrapper only and
use two-line headers (Week of + full range in 4W; numbered week/year + date in
Gantt). Rebuild and reinspect before claiming layout PASS; keep the initial
comparison as a recorded defect, not successful final evidence.

### L02/L08/L09/L20 native readability amendment

The `524705a` native review revealed that all checks for all visits were expanded
into a long modal rather than the compact L02 table. The shared saved-check table
uses the same expanded list. Before changing those renderers: present actual
record/blocked counts and typed rows, put each complete check list behind an
explicit disclosure, preserve every reason and Locate action, and retain disabled
Publish. No new persisted version, approval or compliance is inferred. Also keep
legacy AM/PM Gantt labels on one line after native inspection found PM wrapping.
Rebuild and rerun the affected native views; earlier binary evidence stays dated.
