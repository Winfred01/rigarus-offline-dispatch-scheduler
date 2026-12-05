# Closed-Store Maintenance — architecture proposal only

## Design Compliance Checklist

Baseline main `5bb822b7d54a7eeaa26f464458aa26c260632a91`; PR185 and186 are
human-merged. [Owner decision7434593456](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7434593456)
formally accepts T1–T4 and permits **only** upstream-draft preparation and
architecture review. Older Proposed wording in186 is historical, not a reason
to request T1–T4 approval again. A04 FAIL/full C2-A NOT READY remain binding.

Independent branch codex/issue-169-closed-store-design preserves the dirty root
and earlier worktrees. Repository is public. Only sanitized Markdown and planning
references may be submitted. No application/probe/source/test/lock/build/CI change.

Read affected sections of AGENTS880c79b/checklistd3b9bea; plan/decisions9d10baf,
playbook/demo73f5813, architecturec98e6df, datab20bd30; current C0/C1/C2 and
disposition/diagnostic records. Current Rust bootstrap/sidecar/journal, day-editor
state, roster stores and C0/C1 connection/admission code were inspected. Required
sources are readable; revision/checkout/read metadata will remain in local review
evidence. Checkout mtimes are not authority. UI/DOCX figures N/A: no UI design or
implementation in this slice; a future maintenance UI needs its own review.

| Requirement | Existing evidence / design gap | Deliverable |
| --- | --- | --- |
| Upstream clarification | Raw callback boundary and two non-null free controls already measured; root cause unknown | English DRAFT/NOT SENT, no new execution or attachments |
| Closed Store versus pending work | C2-A lifecycle is partial; C1 cannot prove complete physical/window/request coverage | Explicit conjunctive gates, no promotion of absence to safety |
| Maintenance continuity | C0 has bounded live reservations and standalone capture; no complete native freeze/authority | Session/lock/handoff design and fail-closed conditions |
| Minimal local architecture | One operator still has native/renderer/sidecar processes | Reuse existing supervisor and worker; no distributed coordination service |
| Owner choices | T1–T4 accepted; C2-B/migration/PR A/175 blocked | New decisions remain Proposed and separate |
| Future qualification | No current authorization for execution | Matrix with every new product/native case NOT RUN |

## Implementation Plan — documentation only

1. Verify latest GitHub state and exact owner decision; retain all old results.
2. Review primary WebView2 lifecycle/ownership/security and SQLite backup/locking
   references, plus actual local code. No probe, Store, database or Runtime opened.
3. Prepare the English sanitized source-based repro recipe/questions, explicitly
   unsent; no upstream issue, email, PR, attachment or vendor contact.
4. Define a minimal local Closed-Store state machine, trust/coverage boundaries,
   durable-original-request requirements, continuous held maintenance scope and
   Unknown/restart rejection. Identify prerequisites that are not implemented.
5. Compare A–D, separate essential/deferred/production-only work, and propose a
   small **future** slice contingent on explicit T4 rescoping, never implied here.
6. Prepare owner decision sheet and NOT RUN acceptance matrix. Update only
   planning/decision pointers; UTF-8/link/privacy/diff checks; Docs-only Draft PR
   and169 progress. Existing automatic CI is tracked, not manually rebuilt.

All code, native tests/builds, databases, migrations, Runtime installation,
production gates, unknown state cleanup, protected130D10,153 protocols, host
settings/reboot, automation, merge, Release and external sending are excluded.
`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
