# #169 PowerShell 7.7 / .NET 11 HTTP-only compatibility

## Baseline and authorization

- Inspection time: 2026-12-14 UTC.
- Repository: `Winfred01/rigarus-offline-dispatch-scheduler`, public.
- Current `main`: `24d4aafd28a582233f70a6f3bb7553cd9f535b5c`; independent compatibility checkout starts clean from that commit.
- Issue #169: OPEN. Latest fetched receipt is the terminal result for consumed Grant `7648776559`; the full 72-comment thread contains no later HTTP-only Grant. The consumed Grant is not reusable.
- PR #225 and #226 are merged. No open PR was found by repository pulls listing. #226 merged as `24d4aafd…`.
- Latest main Windows CI run `48819293129`: all jobs completed successfully (Tauri desktop, Python backend, restore/build/test). This is baseline evidence only, not this branch's result.
- User's 2026-12-14 request authorizes one compatibility engineering slice, isolated pure mocks, static checks, commit/push, Draft PR, and Issue progress update. It does not authorize any live HTTP, Operator execution, product build, grant creation, migration, or release.
- Source/handoff to preserve: old executable source `87455eaf…`, old handoff `b9edb225…`, old root and evidence/Grant. No edits to those artifacts.

## Sources reviewed

- `AGENTS.md`: Design-First checklist, one short-lived branch/PR, isolated worktree, synthetic-only source/tests, no automatic merge/release, traceable acceptance results.
- `docs/DEV-DESIGN-CHECKLIST.md`: requires source/decision/baseline review, a requirements-to-code-to-acceptance map before implementation, and explicit NOT RUN states.
- `docs/00-PROJECT-PLAN.md`: current recorded #169 employee persistence sequence and earlier C0/C1/C2 gates. This PR is only the separately authorized compatibility slice and does not alter employee workflow or release migration authority.
- `docs/09-DELIVERY-PLAYBOOK.md`: delivery gates and separation of engineering verification, acceptance, and release.
- `docs/10-CLIENT-DECISIONS.md`: prior #169 decisions retain `migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`; this engineering request changes no product/data authority.
- Issue #169 latest body and all 72 comments, including the consumed grant and its later terminal receipt.
- Acceptance `docs/acceptance/2026-12-11-issue-169-http-only-incident-review.md`, plus merged PR #225/#226 metadata/diffs and latest main CI jobs.
- Current source on `main`: `scripts/ApprovalHttpOnlyProcedure.ps1`, `scripts/ApprovalHttpOnlyEvidence.ps1`, `scripts/Collect-CimEvidenceOnce.ps1`, `scripts/SafeEvidence.ps1`, `scripts/HttpOnlyPureTestHarness.ps1`, `scripts/Test-ApprovalHttpOnlyReadiness.ps1`, `scripts/Test-HttpOnlyPureIsolation.ps1`.

## Measured runtime identity

Measured in the current PowerShell process on 2026-12-14; prior observations were not substituted:

| Identity field | Measured value |
| --- | --- |
| OS / build / architecture | Windows 11 / 26200 / x64 |
| PowerShell | 7.7.0, Core, FullLanguage |
| .NET FrameworkDescription | `.NET 11.0.0` |
| Administrator | false |
| Utility assembly | 7.7.0.500; SHA-256 `3bafe535f394213a451abbc37499d80fdf0530c762cae50147eafe114f9ef569` |
| Automation assembly | 7.7.0.500; SHA-256 `59dff4693dda77f09166bf2bf1dd982f8c6c826fa1e7379990ce985e9e8d2e4d` |
| Tool context | Current workspace shell; `CODEX_PERMISSION_PROFILE` is absent, so the existing `:workspace` process-marker check does not match in this shell |

The four requested proxy-variable groups were absent in the current process at measurement time. This does not measure effective system proxy routing. Existing environment rejection behavior remains unchanged.

The current PowerShell process does not expose CODEX_PERMISSION_PROFILE; the current platform context is a workspace shell, but PowerShell cannot independently attest the host permission label. This PR will keep the existing :workspace marker requirement fail-closed rather than inventing or injecting a marker. Therefore this shell's full local eligibility is not established and remains blocked/unknown even after version compatibility changes.

## Requirements → implementation → acceptance

| Requirement | Existing implementation | Minimum change | Acceptance case |
| --- | --- | --- | --- |
| Exact new runtime identity | Operator and Evidence Writer pin 7.6.9 / .NET 10.0.14; preflight checks PowerShell, OS, language mode, and the Utility command assembly. | Pin the measured 7.7.0 / .NET 11.0.0 identity. Add one fixed approved Automation SHA constant to Operator and hash the active Automation assembly against that constant. Do not derive approval values from files at execution time. | Old runtime label denied; exact new identity accepted; PowerShell, .NET, Utility or Automation drift rejected. |
| Owner binding stays exactly 25 fields | `Get-HttpOnlyExpectedPacket` constructs 25 exact fields; `Assert-HttpOnlyGrant` requires exact count, types, values, owner/latest/unmodified status, and a bounded UTC window. Utility SHA already has a dedicated field. | Keep all 25 fields and types. Bind the Automation constant through the approved Operator SHA and `source_commit`; no new field and no hash stuffed into `environment`. | Fixture confirms 25 fields, new environment value, approved source/hash bindings; extra/missing/drifted fields deny. |
| Writer/environment consistency | Evidence Writer has an exact fixed `context.json` schema/environment and bounded schemas for eligibility, per-GET, result and manifest. | Change the fixed environment identity to the measured label; preserve all schema names, fields, limits, statuses and privacy constraints. | Grant and Writer use the same exact identity; old value rejects; extra fields reject. |
| Isolation and HTTP contract | Pure harness projects selected functions into Empty InitialSessionState; tests assert explicit Fake, default deny, bounded GET phases, redaction and memory-only evidence behavior. | Add only the identity assertion function to the reviewed pure projection if needed; keep source parsing and capability-denial checks before runspace execution. | Regression-first RED from old-vs-new identity mismatch, then same tests GREEN after minimal implementation; all network/provider/external-process capabilities absent. |
| Product/data invariants | Collector and SafeEvidence are separately pinned; product logic has no runtime dependency on this HTTP-only compatibility request. | Leave Collector, SafeEvidence, workflows, UI, business rules, SQLite and migration code unchanged. | Exact diff/scope and byte/hash comparisons show no unrelated changes. |

## Implementation plan and preserved behavior

1. Update the existing Design-First record first; commit it separately with `[skip ci]`.
2. Add regression cases to the existing isolation harness before source edits. Establish RED and classify the cause; do not alter expected outcomes to force pass.
3. Add the measured runtime label and fixed Automation SHA check to the actual preflight. Keep the existing Utility SHA grant binding and the 25-field shape.
4. Update the Writer's matching fixed environment value and existing fixtures. Do not change Collector, SafeEvidence or product code.
5. Run only the existing isolated 61-case and 11-case gates plus necessary new identity cases; do not use live adapters or broad Collector/SafeEvidence entrypoints.
6. Run AST/strict UTF-8/whitespace/privacy/scope checks and SHA-256/Git-blob checks. Do not run product CI/build; use `[skip ci]` and report branch CI NOT RUN.

Keep unchanged: default deny; missing/null Fake deny; no live adapter in the pure suite; exact Owner/latest/unmodified/window/identity checks; GET allowlist; Initial/Revalidate; max 6 requests per phase, 12 total; pages 1–5 and `per_page=100`; 5-second connection and operation timeouts; 90-second soft budget; zero retry/redirect; 2048-byte UTF-8 diagnostic cap; `Unreadable`/`NotObserved` and fixed safe fallback; separate request/save errors; exclusive directory, `CreateNew`, flush, readback, SHA-256 and manifest; partial failure retention; uncertain cleanup cannot PASS; duplicate attempt refusal; no secrets, response content, exception messages or private paths in evidence.

No UI, business-rule, SQLite, migration, customer-data, ZIP or release changes. This slice does not explain or fix the historical `NameResolutionError`, prove DNS/HTTP/network reachability, or grant CIM/migration eligibility.

## Proposed focused test matrix (all NOT RUN at design commit)

- Previous 7.6.9/.NET 10 identity is denied by the 7.7 candidate.
- Exact measured 7.7.0/.NET 11 and exact Utility/Automation identities are accepted by the pure assertion.
- Individual PowerShell, .NET, Utility SHA, Automation SHA drift is denied.
- Grant environment, Operator preflight and Writer context use the same exact value; packet remains 25 fields.
- Existing default-deny, explicit/missing/null Fake, GET limits, zero retry/redirect, timeout/budget, fallback/redaction, exclusive write/readback/manifest, partial-failure and cleanup cases remain covered.
- Static pre-execution isolation rejects HTTP/CIM/child-process/file-writing capability in projected functions.

## Open evidence / limits

- No old 7.6.9 runtime location was available in the checked locations; no assertion is made that it is uninstalled.
- Current process proxy-variable absence is not proof of effective proxy behavior.
- Runtime startup from a fresh process and all physical network facts remain NOT RUN/Unknown.
- Full product CI/build is intentionally NOT RUN because it can launch prohibited activities.
- Any failure in Collector/SafeEvidence compatibility will be documented separately and will not expand this PR.

## Gates

`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`; `Descriptor NOT GENERATED`; `S3-A NOT RUN`; `ZIP=PAUSED`.