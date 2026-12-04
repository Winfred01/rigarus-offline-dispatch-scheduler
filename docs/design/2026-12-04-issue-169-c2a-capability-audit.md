# #169 C2-A — locked-source capability audit and execution gate

## Design Compliance Checklist

December4,2026,21:28 UTC. Freshly fetched main is
`ac61fdc502fa909079f30af78c5dfe77c556eefc`, human merge of [PR183](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/183).
Its source head was `c59286907b84910f1d8a43ac09c9e648507852cc`; PR CI262 passed
3/3. No PR comments, review submissions or review threads supplied additional
implementation approval at inspection. This record narrows the source-feasibility
question in the [C2 architecture](2026-12-04-issue-169-c2-native-authority.md),
without changing that document's historical observations or approval boundary.

Scope: read-only inspection of the exact locked dependency sources and preparation
of a bounded native qualification. No probe executable, WebView environment,
business database, maintenance state or native request ledger is created here.
An isolated branch preserves the original root's unrelated edits. Original UI
figures are not claimed inspected: no layout, navigation or product UI changes.

Sources reread: AGENTS880c79b, Design-Firstd3b9bea; plan/decisionsc592869;
playbook/demo73f5813; architecturec98e6df; datab20bd30; current C2 design/review;
Cargo.lock1bf8341; Cargo.toml, tauri.conf and C0/C1 gate-return paths.
Required tracked documents were readable; checkout mtimes around21:21 UTC are
not approval timestamps. Local source evidence remains ignored and unpublished.

## Implementation Plan — audit only

1. Verify live main/PR/CI and preserve unrelated working trees.
2. Download official registry archives for the four exact locked packages.
   Compare each complete SHA-256 against Cargo.lock before reading archive members;
   inspect text without extracting or executing dependency code.
3. Trace the public custom-environment API through Tauri, runtime-wry and wry.
   Inspect exclusive-access options and browser-exit callback definitions.
4. Record source findings separately from compile/runtime claims, and prepare
   the smallest standalone native test contract for specific execution approval.
5. Run documentation/privacy checks only. No application build is needed for a
   documentation-only audit; do not count unchanged CI as new C2-A runtime tests.

## Exact sources and integrity

Archives obtained from `https://static.crates.io/crates/`, all four independently
hashed and matched to the checked-in Cargo.lock. No dependency/version was changed.

| Package | Exact version | Full archive SHA-256 |
| --- | --- | --- |
| tauri | 2.12.5 | `5fb0244332cfb9cee7e2a568bf5da29a36ed8fdbd717f6f47a66b6b7b358c072` |
| tauri-runtime-wry | 2.12.3 | `e1aa9d8b7a120f879f44fdc1053f7b7dbf416bf0bbc6a72b714dec46b782b52f` |
| wry | 0.57.2 | `a490119196d02a51d0871df7b9119a1f3e46d75b7e90053a801454d5c6b3491c` |
| webview2-com | 0.39.1 | `3f89fca7a704cee10dcb3654c1dbb8941d1783132f1917358af75bec37a7d7e6` |

Local normalized hash record: `verified-packages.json`, SHA-256
`f1ea205cd668020ed8c93c647dfef102bf705bf1837ad617c9c9f3637b3695ab`.
These are four archive-integrity checks, **zero product/native tests**. Archive
member reads were bounded to4MiB each; no source archive is added to the repository.

## Source findings

Line locators below refer to each listed registry archive, not application files.

| Capability | Actual locked-source observation | Remaining proof |
| --- | --- | --- |
| Public custom environment | tauri `src/webview/webview_window.rs:1432` exposes Windows/wry `WebviewWindowBuilder::with_environment`; `src/webview/mod.rs:1386` exposes the corresponding Webview builder | Compile a separate test using the locked dependencies |
| Environment reaches wry | runtime-wry `src/lib.rs:4988` forwards the supplied environment; wry `src/webview2/mod.rs:140` clones it instead of calling its default environment factory | Observe the actual native environment/UDF in the running test |
| Native access | tauri `src/webview/mod.rs:184` exposes PlatformWebview controller and `:193` environment; `with_webview` schedules native access on the main thread | Correct COM apartment, callbacks and process lifetime in Windows |
| Explicit exclusivity option | webview2-com `src/options.rs:195` has `set_exclusive_user_data_folder_access`; Options2 implementation at`:425` forwards the COM option | Set before environment creation; read back and test a conflicting process |
| Default wry behavior | wry's default factory uses default environment options and does not set this exclusive-access option | Existing ordinary app startup is not newly declared exclusive |
| Exit callback binding | webview2-com `src/callback.rs:382` defines BrowserProcessExitedEventHandler | Register before closure, bind event to the exact environment/process lifetime, observe actual exit |

The custom environment is a supported public path in these exact sources. This
removes the earlier lack of exact-version API evidence; it does **not** prove
that a compiled integration, same-store exclusion, complete origin coverage or
shutdown attestation works. A data-directory argument or WebView profile name
alone is not exclusive environment ownership. No private invoke internals or
Chromium/security flags are proposed as substitutes.

Microsoft's [Options2 reference](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environmentoptions2)
documents exclusive UDF access; its [Environment5 reference](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environment5)
documents browser-process exit notifications and shared-environment coordination.
These references explain expected API behavior, not this host's qualification.
Closing a Tauri window does not itself prove the browser resources have exited.

## Proposed standalone C2-A execution contract

**Execution remains pending specific owner authorization.** PR183's design merge
does not approve C2-B or product persistence changes. A concentrated request for
only the following capability test is separate from routine source/Git work.

- Compile a separate test executable against the existing locked versions;
  do not change production bootstrap, sidecar, IPC, permissions or business Schema.
- Use exactly two newly created, owned synthetic profile/store pairs and a fresh
  local test origin. Store/profile names are test identities, not an existing
  business profile binding or Verified Quiescent authority.
- Explicit custom environment with exclusive UDF option set before creation;
  query native UDF/Source/controller/environment and capture bounded identity
  evidence. Browser claims and renderer-supplied paths are not authoritative.
- Deny external navigation/new windows in the probe, and verify denial. This
  does not prove future production coverage of every frame/store/writer.
- Test another owned process against the occupied UDF, then a distinct UDF;
  preserve actual HRESULTs and distinguish expected denial from unrelated startup
  failure. No unknown process termination, security changes or directory clearing.
- Register exact browser-exit notification before closing owned controls; keep
  the event loop alive within a deadline. Missing/mismatched exit is Unsupported.
  A normal re-open must revalidate identity; no persisted Ready is accepted.
- No business HTTP, SQLite, journal adapter, maintenance permit or request replay.
  Outputs retain `migration_allowed=false` and do not produce Verified Quiescent.
- Keep all stores/evidence local. Cleanup must not delete old stores or backups.

The current shell has no cargo/rustc/MSVC compiler on PATH and no Cargo source
cache. This is a local build-environment limitation, not proof the APIs fail.
Do not install host components implicitly. A separately authorized CI build can
provide an exact-SHA probe for native execution; CI compile success still does
not substitute for real Windows observation. A generic .NET/WebView2 test would
not qualify the exact Tauri/wry path and must not be silently substituted.

## Acceptance and remaining gates

| Case | Result at this audit | Next evidence / stop condition |
| --- | --- | --- |
| Four package archives match Cargo.lock | PASS,4 source-integrity checks | Preserve exact versions |
| Public custom environment source path | Source-reviewed, not compiled | Compile/type checks NOT RUN |
| Exclusive UDF and browser-exit callback definitions | Source-reviewed, not executed | Native behavior NOT RUN |
| Two new profile/store pairs and native Source identity | NOT RUN | Specific execution approval; mismatches block |
| Same-UDF process denied / distinct-UDF process allowed | NOT RUN | Capture actual native outcomes, no inferred PASS |
| Exit notification, reopen, owned-process residues | NOT RUN | Missing ownership/lifetime evidence is Unsupported |
| Business SQLite integrity/digest comparison | N/A, no database opened | Future tests must separately document any DB access |
| All-writer intent authority, freeze and Unknown recovery | Out of scope, C2-B unapproved | Separate design/implementation approval |
| Full C1/C2 attestation and migration / PR A /175 | BLOCKED | No flag or approval is unlocked by this audit |
|153 R13/R14/R19; offline install/upgrade/OS restart | Existing NOT RUN / BLOCKED unchanged | Independent qualified execution required |

Recommendation: **Ready for a bounded C2-A execution decision; Blocked for
migration.** No source-level blocker to custom-environment injection was found.
There is no new EXE/sidecar/NSIS identity, native PASS, customer UAT or production
approval in this documentation slice. Protected130D10,153 protocols, automation,
existing profiles and production gates are untouched.
