# A-M1-HTTP-Only-Incident-Review — Design-First

## Current baseline and authority

Freshly fetched main: `92b9593b38a7744b7f897e2d3500fd4d6f1ea52c`.
PR221–225 are merged. Windows CI375/run48712538123 is CANCELLED:
.NET and Tauri jobs succeeded; Python was cancelled. This is not a green baseline.
All69 Issue169 comments were retrieved; latest7609622161 preserves the incident
and INCOMPLETE decision. No newer same-scope grant, result or open PR was found.
The current Owner task authorizes only incident review, bounded isolation fixes,
pure mocks and documentation. It explicitly prohibits live transport and builds.

Reviewed current AGENTS/checklist, project plan, delivery playbook, architecture,
data model, demo acceptance, decisions, merged225 design/acceptance/request and
actual operator/writer/Collector/test sources. Relevant authority is this task,
not earlier build/CIM/Construct grants. No UI/domain/data change; original UI
figures and native business acceptance are not applicable. Source revisions,
actual hashes and checkout mtimes are retained in the local source inventory.
Unrelated root AGENTS/README/untracked documents and old worktrees stay intact.

## Design Compliance Checklist

| Requirement | Source-verified condition before changes | Planned evidence |
| --- | --- | --- |
| Preserve both incidents | Original gap/guarded RED logs and corrective record exist | Hash original bytes; separate incident chains and limits |
| Explicit Fake, missing Fake denies | Invoke-HttpOnlyTransport still defaults to module-qualified live Cmdlet | Safe RED in capability-reduced runspace, then same GREEN |
| Block before real command, even module-qualified | Existing test imports all live definitions and relies on debugger exit actions; presence of nine breakpoints is not execution proof | Empty InitialSessionState, autoload disabled, only audited pure definitions and safe cmdlets; no live definition imported |
| Preserve49 regression scenarios | Current suite uses memory adapters but weak process isolation | Retain49 assertions; replace direct execution and breakpoint-presence assertions with static/capability assertions |
| Operator contracts | Fixed endpoints, zero retry/redirect,5s+90s soft limits, strict new Grant and consumption | Re-run pure orchestration and binding assertions; inspect real adapter statically |
| Writer contracts | Fixed schemas, bounded diagnostics, CreateNew/flush/readback/hash and immutable checkpoint | In-memory failure regression; disk/native IO NOT RUN |

## Implementation Plan — before modifications

1. Keep Collector/SafeEvidence/product/workflows unchanged. Reuse existing
   PowerShell runspaces, AST parser and .NET collections/JSON/hash APIs. No new
   library, package, runtime, database format or licensing change is needed.
2. Build a test-only capability-reduced runspace from an EMPTY session state;
   disable module autoload, expose only named safe cmdlets and AST-extracted
   pure functions. Never dot-source the complete operator/writer/Collector in
   that runspace. Read source as data in the controller; pass immutable text.
   Audit commands/types/member access before executing the finite test source.
   This is containment for reviewed repository tests, not an arbitrary hostile
   FullLanguage script sandbox. If isolation cannot be verified, do not run.
3. Add missing-Fake/explicit-null and resolution/isolation regressions. Against
   old source the fallback can reach only CommandNotFound, never a real command.
   Preserve RED bytes; remove implicit live fallback, give the separately
   approved real adapter an explicit live function excluded from test projection.
4. Run the same regression suite GREEN. Exercise the original49 scenarios and
   related safe diagnostic contracts only within the reviewed projection.
   Never recreate either historical real invocation. Debugger behavior may be
   examined only using a harmless in-memory canary, not a Web command.
5. Review operator, Grant, writer and cleanup paths. Record partial failures,
   counters versus physical packets,5s settings versus hard deadlines, and90s
   soft budget honestly. No actual evidence directory, live adapter or ExecuteOnce.
6. Run parser/UTF8/whitespace/docs/privacy/scope checks, publish one Draft PR and
   update169. Commits use [skip ci] because the standard workflow starts forbidden
   product/sidecar/database operations. Do not rerun it or alter required checks.
7. Only if Review Qualified, update the unsigned Owner request with exact new
   code/hash/root identities. Owner alone supplies a new genuine ID/window.
   No old7574243635/7576457508/CIM/Construct authority is reusable. Then stop.

No change to business rules, APIs, persistence, migrations or runtime gates.
`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`.
Descriptor NOT GENERATED; S3-A NOT RUN. ZIP remains paused.
