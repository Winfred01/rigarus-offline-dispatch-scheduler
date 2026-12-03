# #168 — native employee month qualification

## Design Compliance Checklist

Baseline: `7aa3c2ca0e42c3e1386808fe10c1532bbb54f523`, merged176.
Branch: `codex/issue-168-month-acceptance`; no open PR existed at inspection.
The repeated owner instruction to continue permits advancing independent168
qualification, not accepting168 or implementing169 past its retained gate.
Root README/untracked owner documents remain untouched. No schema, business
rule, API, production gate or employee-creation change is planned.

Read again: AGENTS880c79b and checklist d3b9bea; project plan/decisions8ec85d2;
playbook/demo73f5813; architecture c98e6df (daily/monthly evidence and typed
identity); data model b20bd30 (schema21 independent daily/raw-half provenance);
168matrix5d4b7a4, follow-up/UIA/engineering reports. Checked-out file mtimes
December3 22:18:06 UTC are checkout metadata, not approval dates.

Current168 remains open without owner acceptance. The25-row matrix specifically
leaves native L17 month navigation/error subcases NOT RUN. Existing U07 Legacy
writes and U09 Employee Week do not qualify the month view. Old screenshots and
PASS counts retain their original runtime attribution.

Canonical Google Drive original was freshly metadata-checked: November24 design,
14,768,876 bytes, modified2026-11-24T23:15:38.711Z, SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
L17/image69 was visually inspected this session with its directory/month-calendar
instructions. It is a concept figure, not a product screenshot; pagination is
not asserted. Original/raw evidence stays local. L17's proposed leave/recurrence
writers remain disabled; its green Normal defaults do not override99's explicit
Full Day evidence/Unknown boundary.

| Requirement | Existing code / invariant | Planned native evidence |
| --- | --- | --- |
| Month navigation and date bounds | daily-evidence.tsx, schedule-window.ts; bounded local dates | M01 previous/next and cross-year; M02 leap/non-leap and invalid date |
| Employee isolation | employees.tsx mounts keyed DailyEvidence per selected employee | M03 distinct saved daily/raw-half states for two employees |
| Date provenance and keyboard | evidenceFor validates exact owner/range; Dialog is read only | M04 evidence detail/Escape and M05 keyboard navigation |
| Read and reopen preservation | SQLite snapshot and independent local smoke root | M06 all-table logical/schema digest, integrity/FK, histories/pending and reopen |
| Error and unavailable are not Unknown success | existing Source Error contract | Only record actually injected native faults; unexecuted cases remain NOT RUN |

## Implementation Plan

1. Use a fresh owned synthetic root and a fixture created through official Stores;
   no customer/profile/D10 discovery. Record its UUID and coherent read-only
   all-table/schema snapshot before launching, including typed records/history.
2. Reuse the retained release EXE whose actual build is d1ba429 (PR174 CI merge).
   Its entire src tree039d0aff30637b35a72cd1c8c497a327d8cc4f11 equals current
   main's src tree. Record hashes/build stamp and runtime identity separately from
   current documentation HEAD; do not relabel old binaries as newly built.
3. Use Computer Use in a separately owned process, retaining the existing review
   window. Navigate People/Employees and exercise only reads, month/day selection,
   search, Reload, detail and Escape. No Save or change to host/security/network.
4. Observe actual loading/empty/error/known-negative/Unknown states; do not replace
   real evidence with a mock or count UIA labels as Narrator. Stop if identity or
   isolation cannot be proved. Do not weaken assertions to obtain a PASS.
5. Reopen the same owned test process/profile; compare coherent snapshots and
   pending inventory. If a defect is proved, update this plan and add a bounded
   regression before the minimum repair. Otherwise deliver acceptance docs only.
6. Update only executed matrix subcases; preserve owner PENDING,169 BLOCKED,
   offline VM BLOCKED and unrelated unexecuted fault/accessibility/recovery cases.
   Run applicable document/privacy checks and exact-head CI; no merge or Release.

M01–M06 start NOT RUN. No native/CI result is prefilled by this design commit.
