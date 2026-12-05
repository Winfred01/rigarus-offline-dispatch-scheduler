# C2-A technical disposition review — no new execution

## Design Compliance Checklist

Owner requests bounded contract/alternative review after completed diagnosis,
not more native probes. Live PR185 is human-merged at
`a8ad212941b53eb0ea4f77c794bd078fc15c4741`, replacing the supplied stale Draft
status. Its final head c44b889 has CI283/2843/3 SUCCESS and Standalone19 SUCCESS.
Merge is not full C2-A acceptance. Main CI285 is a separate push run, in progress
at initial inspection. Source/CI, qualification and owner approval remain distinct.

Isolated branch codex/issue-169-c2a-disposition starts from that main. Original
dirty root README/untracked documents and the prior probe worktree stay untouched.
This separate documentation PR does not add changes to already-merged185.

Re-read affected sections of AGENTS880c79b, checklistd3b9bea, plan/decisionsc592869,
playbook/demo73f5813, architecturec98e6df, datab20bd30, C2 authority/audit, C2-A
design and original/control/diagnostic acceptance records, latestc44b889. All are
readable. Checkout times are not authority dates. Original UI figures are N/A:
no product page, navigation, native executable or bootstrap is changed.

| Review requirement | Evidence and boundary | Output |
| --- | --- | --- |
| Does exact-code expectation apply to this API path? | Read primary Win32 Options2/Environment docs across versions, exact locked COM options/callback/bindings, diagnostic8624704 | Contract applicability and uncertainty, not a new success code |
| What alternatives exist? | Compare vendor clarification/runtime qualification and cooperating native guard/maintenance designs against existing C2 trust boundary | Proposed routes and limitations only |
| Preserve actual qualification | Original/control/diagnostic reports remain unchanged; no native execution, binary replacement or data access | A04 FAIL / full C2-A NOT READY |
| Separate approvals | Partial evidence is not complete attestation; merge/CI do not authorize C2-B | All authority flags false; no implementation approval inferred |

## Implementation Plan — review only

1. Verify live main/PR/CI and current169 discussion. Do not reuse the old Draft
   status or reopen/change185. Create an independent documentation branch.
2. Verify cached official registry archives against current Cargo.lock before
   reading source; distinguish library/ABI version, target-compatible version and
   actual installed Runtime. Do not execute a probe, download/install a runtime,
   run new GUI/VM experiments or alter host settings.
3. Compare explicit archived and current primary Microsoft contracts. An omitted
   sentence is not an approved relaxation; generic-error examples are not causal
   proof. Record source limitations and inferences separately from observations.
4. Document recommended disposition, alternative scope/failure guarantees and
   exact owner decisions needed. Keep EXPECTED_DENIAL and all old records intact.
5. Link planning/decision register to this Proposed review. Run documentation,
   source-integrity and staged privacy checks only; product/native tests N/A for
   this documentation-only slice. Create Draft PR for human review; no merge.

No C2-B, new native capability run, SDK/Runtime upgrade, product startup/IPC,
database/Schema/PR A/175, production gate, unknown state cleanup, protected130D10,
Release, customer data, scheduled automation or host changes. migration_allowed,
preparation_allowed and Verified Quiescent remain false.

## Technical decision recommendation

**Keep the existing exact-code contract. A04 FAIL; complete C2-A NOT READY.**
There is direct Win32 documentation for the expectation; this review found no
adequate basis to add E_UNEXPECTED or discard the required code. The owner may
review partial assets independently. There is no new positive attestation,
implementation approval or qualification result in this documentation change.

### Q1 — applicability to the actual Controller path

| Primary source, inspected December5 UTC | Finding and limit |
| --- | --- |
| [Win32 Options2,1.0.1264.42](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environmentoptions2?view=webview2-1.0.1264.42), put_ExclusiveUserDataFolderAccess,2022-08-08 | Explicitly covers another process creating a Controller on the same UDF while exclusive access is enabled, with ERROR_INVALID_STATE. It also covers differing option values. This is direct Win32 evidence, not a .NET-only inference |
| [MicrosoftDocs Win32 source,1.0.1938.49](https://github.com/MicrosoftDocs/webview2-win32-reference/blob/main/1-0-1938-49/icorewebview2environmentoptions2.md),2023-09-18 metadata | Independently retains that explicit cross-process Controller wording; not limited to different true/false options |
| [Current-selected Win32 Options2,1.0.4314.35](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environmentoptions2?view=webview2-1.0.4314.35) | Shorter property description/default false; it omits the detailed HRESULT paragraph. No affirmative replacement rule was found. Omission cannot approve a new code |
| [Current-selected Environment,1.0.4314.35](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environment?view=webview2-1.0.4314.35), CreateCoreWebView2Controller remarks | Documents asynchronous creation and invalid-state behavior for shared-option mismatch; E_UNEXPECTED is also described for possible UDF permission failures. That is a possible failure category, not proof this host has an ACL defect or accepted exclusion |
| [Runtime distribution](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution), Evergreen/Fixed Version | Runtime servicing is distinct from SDK/interop package versions. A fixed-version proposal would need separately approved distribution/servicing decisions |

The published Win32 reference pages flag themselves as no longer maintained.
The official API index links back to this Win32 reference; that navigation does
not provide a newer explicit relaxation. Record this documentation limitation,
rather than claim an exact current-Runtime implementation guarantee from an old
page. The evidence supports retaining the designed expectation; it does not
establish why Runtime158 returns the different callback code.

No particular NuGet SDK version is inferred from a browser version string.
No documentation says a generic failure plus a null Controller proves correct
exclusive-store enforcement. The observed zero synchronous HRESULT merely
confirms dispatch; the completed callback supplies the creation failure.

### Exact locked-source versus Runtime review

Source archives were rehashed against the current Cargo.lock before reading:

| Archive | SHA-256 |
| --- | --- |
| webview2-com0.39.1 | `3f89fca7a704cee10dcb3654c1dbb8941d1783132f1917358af75bec37a7d7e6` |
| webview2-com-sys0.39.1 | `b3a07132775117d6065853d9d1178157b8c90e228de47129d6bce2c7edebedfb` |

- options.rs64: default target-compatible string comes from
  CORE_WEBVIEW_TARGET_PRODUCT_VERSION. bindings.rs1013 declares **145.0.3800.47**.
  This is the binding's target-product constant, not a pin of the installed Runtime.
- options.rs425: COM Options2 getter/setter and direct Rust accessors use the same
  stored boolean. The interface is implemented; no source evidence of an ignored
  setter or a special error-code mapping was found. This is not independent proof
  the Runtime consumed every option as intended.
- bindings.rs14504: generated Environment vtable exposes the Controller call's
  raw HRESULT. The completed-handler trait at11919 separately exposes its HRESULT
  and nullable Controller. callback.rs28 converts HRESULT to Result; that can hide
  positive success-code distinctions, not turn an arbitrary error into the
  expected denial. Diagnostic8624704 bypasses that ambiguity by retaining both.
- main.rs passes a null browserExecutableFolder and no fixed Runtime directory;
  the recorded actual native Runtime is **158.0.4370.45**. Cargo.lock fixes
  Tauri2.12.5/runtime-wry2.12.3/wry0.57.2/COM0.39.1, not that executable Runtime.

**Inference:** package locking alone cannot establish behavior of every installed
Runtime version. The145/158 difference is an inventory finding, not a diagnosed
cause. This review neither upgrades dependencies nor selects/installs a Runtime.

### Existing native result and disposition

The [one-image report](../acceptance/2026-12-05-issue-169-c2a-diagnostic.md) is
the execution authority for its own source8624704/hash, not a new test here:

- Occupied A: sync0, completed callback0x8000FFFF once, Controller null. A04 FAIL.
- Free B and released exact A: sync/callback0, non-null usable Controllers,
  native identity checks and matched normal exit callbacks/retained handles PASS.
- Original histories/images preserved; coordinator exit2 is consistent with the
  strict denial failure. No rejected-peer Browser PID/lifetime proof is invented.

**Confirmed boundary:** completed callback. **Unconfirmed cause:** Runtime/SDK/
broker/permission behavior. No Dispatch/Foreman/Employee product defect or ACL
diagnosis follows from this data. No generic-error whitelist is proposed.

## Q2 — alternatives while retaining the strict contract

No change of observer or assertion alone can make the existing0x8000FFFF result
satisfy unchanged A04. The following are alternatives for review, not implemented
work or permissions. Each keeps historical FAIL and all migration gates closed.

| Route | Benefit | Limit / approval needed |
| --- | --- | --- |
| Keep strict contract, stop repeats; prepare sanitized vendor clarification | Recommended next disposition: retain useful identity/lifecycle evidence while seeking a specification/Runtime explanation | No external issue/message submitted. Sending a repro or new diagnostics requires a separate owner scope; no full qualification yet |
| Separately qualified fixed-Runtime comparison | Could isolate a version dimension if vendor guidance warrants it | NOT RUN. Must approve exact package/provenance/license/servicing and isolated scope first; no host install or automatic SDK/Runtime update. Cannot infer158 is faulty or choose an old vulnerable version merely for a green code |
| App-owned native admission guard and store registry | Proposed complementary design can bind cooperating instances to exact profile/store/session and hold protection through close/recheck | Design-only, unapproved architecture. Old/noncooperating clients can bypass a mutex/lease. Requires origin/window/writer inventory, Unknown/crash handling and proof revocation. It does not qualify SDK A04 or authorize C2-B |
| Separate controlled closed-store maintenance design | Could constrain maintenance to fully closed, positively owned new test environments | No implementation. Still needs complete writer/store/process closure proof and independent backend reservation/SafetyPoint. Avoiding the occupied API path is not an A04 pass or permission to migrate an existing profile |

A future native-guard design must account for canonical physical store identity,
Windows user/session boundary, generation/held handles and abandoned/unknown
ownership. Unknown or lost protection blocks; it never converts to persisted
Ready or clears old requests. This is a requirement list for independent design,
not a new synchronization mechanism added by this PR.

## Proposed owner disposition — not an approval record

| Decision | Recommendation | Current effect |
| --- | --- | --- |
| T1 exact-code contract | Retain0x8007139F. No evidence sufficient to approve generic-code substitution | Existing FAIL unchanged; no code/test edit |
| T2 evidence assets | Partial evidence may be accepted independently; complete C2-A rejected/not ready | Human merge185 already occurred; it is not complete qualification or Verified Quiescent |
| T3 next investigation/design | Stop repetitive probes. Choose a separate vendor-clarification or alternative-design scope only after human review | No new execution, external submission or implementation authorized by this document |
| T4 dependent work | Keep C2-B, three-table migration, PR A and175 blocked | Separate approval still required after resolving the native qualification/design gate |

**Ready for owner technical review; Blocked for complete C2-A and migration.**
No contract change is recommended for immediate approval. If the owner later
considers a different safety predicate, its guarantees, unsupported clients and
fresh acceptance plan must be reviewed independently before code or testing.
