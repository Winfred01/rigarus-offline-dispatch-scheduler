# #169 C2-A standalone native qualification

## Design Compliance Checklist

December4,2026. Owner explicitly authorizes only Standalone Native Capability
Qualification in this task. PR184 is human-merged; baseline
`f37379d4a459d1ea19e478c18642171b32825bcf`. Its CI264 is3/3 SUCCESS. The root's
unrelated README/untracked documents remain untouched. Independent branch
`codex/issue-169-c2a-native-qualification` starts at that main.

Reread AGENTS880c79b, checklistd3b9bea, plan/decisionsc592869,
playbook/demo73f5813, architecturec98e6df, datab20bd30, C2 design/reviewc592869,
and [locked-source audit](2026-12-04-issue-169-c2a-capability-audit.md)bbce5d4.
All exist/readable; fresh checkout mtimes around21:50 UTC are not authority dates.
Original UI figures are not applicable: a qualification-only test window is not
a product page or redesign. No business database or existing browser store is used.

| Requirement | Implementation boundary | Acceptance |
| --- | --- | --- |
| Exact locked native stack | Separate test crate, registry versions/checksums equal product lock; no product manifest/bootstrap change | A01 |
| New synthetic ownership | Exclusive fresh root marker; exactly two native-created pair directories; no existing root adoption | A02 |
| Real custom Environment | Options2 exclusivity before creation, injected via public Tauri builder; native UDF/Source/PID | A03 |
| Isolation | Same-UDF owned contender and different-UDF owned process; preserve HRESULT, distinguish unrelated errors | A04/A05 |
| Exit/reopen | Register native exit event before Close; match browser PID; bounded event pump, reopen same test pair | A06/A07 |
| Negative cases | Native navigation/new-window denial, invalid test ownership rejection | A08/A09 |
| No migration proof | No sidecar/DB/production IPC, preparation/migration false, no Verified Quiescent | A10 |
| Reproducible evidence | Exact commit/EXE hash/OS/runtime/results/owned-process residues | A11/A12 |

## Implementation Plan — commit before code

1. Add a separate `tests/Rigarus.NativeCapability` Rust crate/config/minimal HTML.
   Copy registry lock entries unchanged from product lock; only standalone root
   package/dependency references differ. Direct Windows bindings use already
   locked webview2-com0.39.1/windows0.62.2. No dependency upgrades.
2. The probe creates a new marked root and two store/profile pairs. A controller
   spawns exact own executable children with strict fixed modes and bounded
   lifetimes. Child processes validate marker/pair ownership before COM/Tauri.
   Paths stay in native test code; no React IPC or arbitrary SQLite path exists.
3. Use STA/native callbacks, custom environment and exclusive UDF; serve only
   the crate's local minimal page, register exit before window closure and keep
   pumping until exact BrowserProcessExited or timeout. Preserve all failures;
   missing event/identity is Unsupported, not success. No process-name killing.
4. Add focused unit/static harness tests for ownership/identity/result rejection
   and lock parity. Retain test roots and failed evidence; no store deletion.
5. No host compiler installation: add a separate bounded Windows CI build workflow
   and exact privacy allowlist for this test crate/workflow. Existing `ci.yml`
   and all existing scheduled automation tasks stay unchanged. Upload only probe
   executable/checksum/build identity, not stores/databases/native logs.
6. Download exact-HEAD CI artifact, verify hash/commit, run on this authorized
   interactive Windows host, retaining raw logs/stores locally. Record native
   results independently of CI/unit evidence. No NSIS installation is involved.
7. Submit sanitized acceptance report and Draft PR, update169. Do not merge.

## Trust and failure boundaries

The probe's marker proves only ownership of this test's newly created files.
Profile UUID is a synthetic test identity, not a SQLite lineage proof. Native
UDF/source/environment and exact owned process lifetime are checked separately.
Use no browser/security flags or policy change. A contender denial must have
the expected native HRESULT; generic startup failure cannot pass isolation.

Fresh-root creation is exclusive; a supplied old/unmarked root is rejected.
Close/reopen does not clear data, create business requests or adopt localStorage
pending. Only a synthetic test key may be used to check store persistence.
Cancellation/timeout retains owned evidence and records failure; no unknown
process or browser is forcibly terminated. Child cleanup, if required, is limited
to a retained exact own-process handle after a bounded graceful deadline.

This qualifies selected native capabilities only. No all-origin/writer inventory,
durable intent ledger, ingress freeze or request reconciliation is implemented.
`migration_allowed=false`, `preparation_allowed=false` remain unconditional;
no complete C1/C2 attestation, PR A,175, production or customer UAT is unlocked.
Protected130D10 and153 recovery protocols are outside all test paths.

## Planned acceptance (unexecuted at design commit)

| Case | Required evidence | Status |
| --- | --- | --- |
| A01 | Exact locked registry parity and compile/unit result | NOT RUN |
| A02 | Two fresh pairs; existing/unmarked root rejection | NOT RUN |
| A03 | Custom env, option, native UDF/Source/browser identity | NOT RUN |
| A04 | Same Store second process rejected with exact HRESULT | NOT RUN |
| A05 | Different Store succeeds while first is alive | NOT RUN |
| A06 | Exact browser exit callback and bounded resource release | NOT RUN |
| A07 | Reopen and native identity/storage persistence | NOT RUN |
| A08 | External navigation/new-window denied | NOT RUN |
| A09 | Invalid ownership/input safely rejected | NOT RUN |
| A10 | No business APIs/DB, both gates false | NOT RUN |
| A11 | Artifact/host/runtime identities and all results retained | NOT RUN |
| A12 | Exact owned-process exit/residue result | NOT RUN |

Installed/offline Windows qualification remains BLOCKED;153 R13/R14/R19 NOT RUN.
Actual results will be recorded in a separate acceptance document, not inferred
from this plan or the four source checks in184.

## Native-evidence contract correction before affected code

Native run3 at535834a confirms identical injected/native COM IUnknown and a
canonical ProfilePath inside the new UDF, but ProfileName is empty. The original
probe's nonempty-name assertion is an invalid extra assumption, not a failed
SDK call. Locked wry only sets ProfileName when explicitly supplied; this probe
supplies none. Microsoft's Profile reference describes a name separately from
the full profile directory path and does not establish nonempty names as identity.

Correct only this standalone default-profile contract: require the canonical
native path to equal the exact owned `UDF/EBWebView/Default` directory, plus
native label empty or case-insensitive Default. Preserve the actual label in
evidence; do not fabricate a supplied name or accept another path/profile. Keep
COM identity, native UDF, Source, persistence, exclusivity and exit checks.
Add a regression for the observed empty label and wrong-path/other-label cases.
This is stronger path identity than prefix containment and no production default
or migration authorization. Commit this evidence-based delta before code.

## Independent cases after a refused qualification

If the peer's actual HRESULT is unclassified, retain the qualifier's FAIL and
the strict error contract. Do not add a generic error to a success whitelist.
Already verified, task-created fixtures with a recorded normal owner exit may
support separate bounded reopen/different-store observations through the existing
child protocol. They are not a retry of the failed access or a full-parent PASS.
The diagnostic driver validates the exact executable/hash/source, original failed
context, protected evidence hashes and fresh child phase names. It closes only
its exact owned children and reports overall qualification failed, both gates
false and Verified Quiescent false even when independent cases succeed.

## A04 peer positive controls — resumed Design-First

The owner's follow-up specifically authorizes original-peer controls and error
attribution, not C2-B or a product architecture change. Refetched main remains
f37379d; PR185 is Draft at3897438. Its CI279 is now3/3 SUCCESS and Standalone14
SUCCESS. Re-read AGENTS/checklist, plan/decisionsc592869, playbook/demo73f5813,
architecturec98e6df, datab20bd30, the locked capability audit and both C2-A records.
Checkout mtimes are not authority. UI figures are not applicable: no product UI,
IPC, SQLite or bootstrap change. Original root-worktree edits remain protected.

### Compliance and observation boundaries

- Freeze the actually native-tested4343c5c executable/hash; do not replace it with
  a newer CI executable. Keep the entire original run4 evidence immutable.
- Use a new marked control round with the identical two-pair marker and child
  protocol. A fresh A owner is the occupancy reference for all controls in this
  round. This reproduces the original relationship without moving run4 records.
- Invoke the exact same `a-contender` child, STA COM initialization, Win32 STATIC
  HWND and single CreateCoreWebView2Controller call. No retry, flag, assertion or
  timing-budget change. Capture stdout/stderr and actual process exit separately.
- The old binary has a fixed result filename. Preserve each new result by an
  exclusive, no-overwrite rename into its named scenario archive before the next
  invocation; never modify its bytes or any previously published failure record.
- For the different-UDF control, a separate fresh marked pair uses its own empty
  A slot while the reference A owner stays alive. Keep the executable and phase
  constant; only the owned marker/UDF identity changes. No directory junctions,
  Store copying, existing-data clearing or unmarked path adoption.
- Observe own HWND/PID/thread/class from outside through read-only Win32 APIs.
  Successful COM initialization is source-inferred if execution reaches the
  controller; the old binary does not expose its success HRESULT. Its merged
  synchronous/callback controller error cannot independently identify that
  substage. Mark unobservable values NOT OBSERVED, not fabricated measurements.
- The original peer closes a successful controller without registering a browser
  exit callback or reporting Browser PID. Do not infer exit qualification from
  process exit. The separate owner retains its existing native callback/handle
  assertions. No debugger injection, host component or policy change is proposed.

### Implementation Plan

1. Add one bounded PowerShell control driver. Verify exact executable hash and
   embedded source, fresh root creation, marker/session/phase and closed gates.
   Keep create-new raw evidence and original hashes; sample only owned windows.
2. On the new reference pair: start A owner, run peer against occupied A, close
   owner with its existing control file, verify normal callback/handle result,
   then run the identical peer against the released exact A UDF. Separately keep
   a new reference owner alive while the peer visits a fresh other pair.
3. Report HRESULT/state/actual exits/observable windows plus explicit unobservable
   COM and callback fields. Stop at a bounded failure; never reinterpret worker0
   as capability PASS. Existing45s native and90s child budgets stay unchanged.
4. Add focused driver result-classification regressions: free failure is not
   exclusivity, generic denial cannot qualify, missing/unknown evidence blocks,
   expected denial needs both positive controls. Native evidence remains distinct.
5. Append sanitized A04 findings to acceptance and update existing Draft PR185.
   Do not rewrite historical FAIL, broaden the strict0x8007139F contract or claim
   a complete C2-A pass from this diagnostic driver. Both gates and Verified
   Quiescent stay false. More invasive instrumentation requires separate review.
