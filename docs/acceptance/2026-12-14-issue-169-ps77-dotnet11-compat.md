# Rigarus #169 — PowerShell 7.7 / .NET 11 Compatibility Slice

## Scope and status

- Purpose: bind the existing HTTP-only candidate to the measured PowerShell 7.7.0 / .NET 11.0.0 runtime and preserve its existing isolation, request, and evidence contracts.
- This is a compatibility engineering handoff only. No Operator, live adapter, DNS/HTTP/network request, product build, migration, SQLite, CIM, S3-A, ZIP, or Release was run.
- No UI, business-rule, customer-data, SQLite, or migration behavior changed.
- The old source `87455eaf02abb6609bcfffb112f44ac37abaf474`, old handoff `b9edb2251da554507f02c062b783e6324887a3fd`, old worktree, its evidence, both historical violation records, and consumed Grant `7648776559` remain outside this change and unchanged.

## Design-first and regression-first evidence

The Design-First record was committed before implementation. It maps the runtime, packet, evidence writer, and isolation requirements to the existing source and focused acceptance cases.

Before source implementation, the new exact-identity case returned `PURE_PROJECTION_REFUSED`: the capability-reduced harness rejected the not-yet-defined identity assertion before executing it. This was a missing compatibility implementation in the reviewed projection, not a runtime startup or network failure. The failing run had 65 existing/other cases pass and the targeted case fail. No expected result was changed.

After the minimal implementation, the same focused gates passed:

| Gate | Result | Network / live execution |
| --- | --- | --- |
| `Test-ApprovalHttpOnlyReadiness.ps1` | 66 PASS, 0 FAIL, 0 SKIP | Physical requests `NotObserved`; live definitions not loaded |
| `Test-HttpOnlyPureIsolation.ps1` | 11 PASS, 0 FAIL, 0 SKIP | Injected bodies not executed; pre-execution refusal verified |
| PowerShell AST on four changed scripts | PASS | Static parse only |
| Strict UTF-8 decode on four changed scripts | PASS | Read-only bytes |
| `git diff --check` | PASS | No whitespace errors |
| Staged repository privacy scan | PASS, 64 staged paths scanned | Static scan only |
| Collector / SafeEvidence / product / workflow scope | PASS, unchanged | Compared as local Git content; no build |

Five focused readiness cases were added: exact new runtime identity accepted; historical 7.6.9/.NET 10 identity denied; Utility and Automation SHA drift denied; the 25-field packet and Operator/Writer environment labels agree; and the Writer accepts the exact new label. The existing 61 readiness scenarios and 11 pre-execution isolation scenarios remain represented.

## Measured candidate identity

Values were measured in the current process, not copied from the earlier observation:

| Field | Measured / fixed candidate value |
| --- | --- |
| Source commit | `1a80e18ef3ed349728ce0ed0774a9d670a828e8b` |
| Candidate source-root digest | `4af473d628d470dbe02a69e84c086cd01701b940bbb431c4e0c338d1f7393ed1` |
| Runtime | Windows 11 x64, build 26200; PowerShell 7.7.0 Core FullLanguage; .NET 11.0.0; non-admin |
| Utility assembly | `3bafe535f394213a451abbc37499d80fdf0530c762cae50147eafe114f9ef569` |
| Automation assembly | `59dff4693dda77f09166bf2bf1dd982f8c6c826fa1e7379990ce985e9e8d2e4d` |
| Collector | `45ef6969c9a181b1c2077a584396c96e222447700d9002577eb6f5bce619747a` (unchanged) |
| SafeEvidence | `057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb` (unchanged) |
| Operator | `9b4474ec72adf2b9e2f5484a201b6e3b0f100849741a28feddaa86d8eee67600` |
| Evidence Writer | `6f29b96e63943b5962661c0074079241f1f6d7e7af9fb8e7a69dd09b40a20515` |
| Pure-test harness | `b4c224fa8fb91882c70cf4d89851b050c780aa8f6372941ecb6e8d8382609a9f` |
| Readiness tests | `7b8b87292d5679cee376fc638973808cedaefafa20cd1f6eb120bf61fceb9141` |

The acceptance table lists exact SHA-256 values for the four changed source files; the design and acceptance records are included in the clean handoff tree. Collector and SafeEvidence remain unchanged from the latest main source.

The process exposed no `CODEX_PERMISSION_PROFILE` marker, so the existing required `:workspace` marker gate remains unsatisfied in this shell. The implementation deliberately did not set or weaken that check. The four requested proxy-variable groups were absent at measurement time; no proxy evaluation or effective system-proxy test was done.

## Minimum implementation

- The Operator pins exact PowerShell edition/version, language mode, .NET description, Utility SHA-256, and Automation SHA-256 through fixed approved constants. The preflight hashes the currently loaded Utility and Automation assembly files and rejects drift.
- The Utility SHA remains in the existing dedicated Grant field. The Automation SHA is an explicit approved Operator constant, bound by the existing `source_commit` and `operator_sha256` fields. It is not generated at execution time and is not encoded into `environment`.
- Historical real-execution preparation already performed an outer Automation assembly SHA check. This change does not claim that prior verification was absent; it adds the fixed Automation identity check to the candidate Operator's own preflight path.
- The packet remains exactly 25 fields. Owner/latest/unmodified/window/source identity checks are unchanged.
- The Writer's fixed context label matches the Operator and Grant packet label.
- Collector, SafeEvidence, workflows, product code, proxy rules, and network library behavior are unchanged.

The existing contracts remain fixed: default deny; explicit Fake required; missing/null Fake denied; no real adapter in pure tests; Owner/latest/unmodified/window/identity validation; exact GET allowlist and Initial/Revalidate phases; no more than six GETs per phase and twelve total; pages 1–5 with `per_page=100`; 5-second connection and operation timeouts; 90-second soft budget; zero retry and redirect; 2048-byte UTF-8 diagnostic limit; `Unreadable`/`NotObserved` and fixed fallback; primary request failure separated from save failure; exclusive evidence directory and `CreateNew`, flush, readback, SHA-256 and manifest; partial-failure retention; uncertain cleanup never PASS; duplicate-run refusal; and no token, headers, response body, exception message, or private path disclosure.

## Unsigned candidate request status

This PR contains compatibility engineering and an unsigned request summary only. No Owner Grant was created, approved, or consumed. A future one-time request must use a new independent window and the unchanged strict 25-field schema. Its source commit is the commit above; the complete clean handoff is the final Draft PR head. The request summary to be reviewed with the PR must bind that handoff, the root digest, the current Collector/SafeEvidence/Operator/Writer/Utility identities, and the exact measured runtime. `not_before`, `expires_at`, and the approval comment ID remain unset until an Owner separately decides whether to authorize a future execution. No network or execution permission follows from this engineering PR.

## Not proven / gates

- Startup of a fresh PowerShell process and successful use of the candidate remain NOT RUN.
- The current shell's local eligibility is blocked by the missing `CODEX_PERMISSION_PROFILE` marker.
- DNS, proxy routing, TLS, physical HTTP behavior, and the historical `NameResolutionError` cause remain unknown. This change does not fix or explain that event.
- No admission pass, HTTP success, CIM qualification, or migration qualification is claimed.
- Branch CI and product builds are NOT RUN; commits use `[skip ci]` because the complete workflow may launch prohibited product activity.

`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`; `Descriptor NOT GENERATED`; `S3-A NOT RUN`; `ZIP=PAUSED`.
