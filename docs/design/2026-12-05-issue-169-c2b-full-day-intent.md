# C2-B single-operation intent prototype — design only

## Design Compliance Checklist

Reviewed main `bfd4349713872d2d9df0f9a53f6db7e5e697bc9f`, the human merge
of PR #187. PR #182–#187 are merged; their partial implementation/native evidence
and design-only boundaries remain separate. #169 is Open. The latest explicit
[T1–T4 owner record](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7434593456)
does **not** release C2-B. The current task authorizes this design and approval
sheet only; PR merge is not implementation authorization. PR #187 has no additional
review comment granting that release at inspection. Do not infer approval from
the shared repository account or an engineering progress comment.

Branch `codex/issue-169-c2b-full-day-intent-design` uses a separate worktree;
dirty root README/untracked documents and all earlier evidence are preserved.
Only Markdown and minimal planning references may change. No application,
probe, lockfile, build/workflow, database, Store or host configuration change.

Read current AGENTS, Design-First checklist, plan/playbook/decisions, affected
architecture/data-model/acceptance sections; C0/C1/C2 source/evidence; #187's
Closed-Store/next-decisions/alternatives; actual day-editor React/Rust/Python
request, receipt and transaction paths. Source revision/checkout-mtime/read-UTC
metadata is retained locally; affected-section review, not a full security audit.
UI original figures N/A: no layout or implemented UI change in this slice.

| Requirement | Authority / actual state | Design deliverable |
| --- | --- | --- |
| One FullDayCreate, original ID/payload before dispatch | Confirmed target; not implemented natively on this path | Exact operation/file/dispatch contract |
| One fresh synthetic Profile / paired test instance | Confirmed scope; physical Store attestation incomplete | Native scope binding, no Store-proof substitution |
| Freeze and Unknown preservation | Confirmed requirement; current sidecar serialization is not this protocol | Separate session/operation states and linearization |
| Receipt authority | Existing transactional receipts; GET omits stored payload hash | Bounded read-only proof proposal requiring explicit approval |
| T4 / A04 / C0 boundaries | Confirmed restrictions | No C2-B implementation, migration or positive quiescence claim |

## Implementation Plan — this documentation slice

1. Fetch current main; inspect #169 authority and #182–#187 state; stop before
   any product work unless a separately explicit bounded release exists.
2. Trace current renderer journal, native dispatch, authenticated local API,
   canonical payload hashing, SQL transaction/receipt and reopen behavior.
3. Specify one-operation native intent files, request/receipt matching, queue/
   freeze ordering, restart and refusal rules; list exact future code touchpoints.
4. Publish a future NOT RUN fault matrix and explicit implementation approval
   sheet. Leave uncertain Store/API requirements visible, not silently relaxed.
5. Check UTF-8/local links/diff/privacy, commit/push Docs-only Draft PR and update
   #169. No native/product tests/builds are requested by this design slice.

Preserve `migration_allowed=false`, `preparation_allowed=false`,
`Verified Quiescent=false`. No C2-A rerun, vendor contact, Runtime changes,
production gates, C2-B implementation, three-table migration, PR A, #175,
#130 D10 access, #153 changes, unknown-state cleanup, merge or Release.
