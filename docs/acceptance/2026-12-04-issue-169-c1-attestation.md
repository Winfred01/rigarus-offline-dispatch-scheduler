# #169 C1 — partial evidence and remaining trust boundary

## Verdict and exact scope

**Ready with conditions / Blocked for migration.** The backend-only reservation,
strict negative-evidence reader and stale-session refusal are implemented.
Trustworthy positive WebView attestation is **not** implemented. No current
producer can emit Verified Quiescent; every result has migration/preparation
false and usable=false. Recommend review of these partial components, not full
C1 acceptance, actual migration approval or PR A implementation.

Fetched main `2c7a215a0c27693413234d3ef3c52423972b3bf5` contains human-merged181.
The user's earlier description of181 as Draft was superseded by live metadata;
this task did not merge it or infer additional implementation permissions.
Branch `codex/issue-169-c1-webview-attestation`; design-first `8645e07`;
initial product `23e85ca`; final product
`1cf67150b5a31e7f7d68f0bee7bd68540fcf1b47`.
[Draft PR182](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/182)
and [pre-code design/source inventory](../design/2026-12-04-issue-169-c1-attestation.md).

## C0's three review conditions, checked after its human merge

| Owner condition | Actual source/evidence | Bounded conclusion |
| --- | --- | --- |
| Ordinary existing profiles unaffected | `admit` returns None for unmarked roots; no normal startup C1 dispatch; actual Employee lifecycle, Project save/reopen and Legacy repeat/reopen tests PASS | No marker adoption, nullable changes or C1 gate added to ordinary saves |
| Version/backup separation | Frozen v1 validator versus canonical C0 validator; existing archive tests and extra-index distinction PASS | v1 Verify neither grants C0 admission nor Restore/migration authority |
| Unknown state refuses | Known external folders, unknown/partial C0 records, corrupted point and unsupported WebView all deny preparation; C0 tests PASS | Only registered scoped backend paths are covered; not a proof of every external path/origin or ordinary-profile recovery state |

Merged-main [CI257](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47405749920)
was freshly checked **3/3 SUCCESS**. This is C0 baseline evidence, not C1 CI or
an owner signoff of C1. Original C0 source/report and historical failure samples
are retained unchanged; no merged PR content was rewritten.

## Actual implementation and data contracts

| File | Responsibility / limit |
| --- | --- |
| `maintenance_attestation.py` | Strict16KiB observation DTO, no duplicate fields/fake authority, canonical profile comparison; held C0 Lease and SQLite reservation; single-use session, exact live recheck, sanitized fail-closed CLI |
| `maintenance-observation.ts` | Read-only Storage interface; bounded128 keys/64,000 characters per value; known day-editor/recovery-hint IDs, unreadable/changed/invalid state; no notes/personnel/business payload in report |
| `day-editor-state.ts` | `readJournal` input annotation narrowed to read-only getItem capability; existing parsing/submit/receipt/cleanup behavior unchanged |
| `sidecar.py` | Separate test-only `--maintenance-attestation` mode, bounded observation argument, fixed controlled profile DB; no HTTP/SQL/renderer-path API |
| Three test files |20 backend component cases,1 new source/packaged CLI case,12 frontend cases, including actual TS-to-Python DTO compatibility |

Origin/store labels are explicitly **claims**; UUID equality is not physical
store authentication. Exported reports expire before CLI return. A copied report
cannot be submitted to migration, because no such operation exists. Session
release/restart/input change requires fresh inspection. Logical/schema identity
and C0 safety verification do not substitute for WebView evidence.

No C1 observer is wired into the production UI; no Rust IPC or WebView directory
is changed. The observer can report unsafe evidence, but cannot enumerate all
windows, origins or partitions. Persisting native intent before all writes and
independently owning the store lifecycle would be a major architectural change;
its design is recorded for separate approval, not implemented implicitly here.

## Test matrix — do not substitute layers

| Case | Actually executed | Outcome / unverified remainder |
| --- | --- | --- |
| Fresh claimed profile/store | TS/Python DTO and native CLI | Identity fields checked; empty known-key view Unsupported; **physical WebView pairing NOT RUN** |
| Valid original pending / unknown submitted result | Unit and packaged CLI | Pending/Active, original ID preserved; no receipt inference/replay |
| Malformed pending / deep JSON | TS and Python tests, controlled CLI input | Invalid/Unknown, bounded rejection, source retained; real WebView corruption NOT RUN |
| Wrong profile / foreign profile record | TS/Python/native CLI | Unknown/Mismatch, no evidence reuse |
| Different store claim / origin | TS/Python/native CLI | Remains Unsupported; cannot honestly assert which physical store is wrong |
| Read unavailable / changing read | TS controlled reader and packaged classifier | Unsupported or Unknown; actual WebView permission failure NOT RUN |
| Existing supported connection / raw writer | Real SQLite/OS guard component tests; actual native SQLite Busy | Acquisition refused; no DML or cleanup |
| New writer during session | Actual `storage.connect` and raw SQLite contention tests | Held Lease/reservation rejects; not a claim of terminating/controlling old clients |
| New Store edit after release | Official DemoStore in its own fixture | Old session rejected, new session/digest required; intentional note edit separately accounted |
| Unknown external pending | Scoped component/native CLI | Original bytes retained, refused; no130D10 access |
| Multiple windows / origins / old client versions | Source audit only | **Unsupported / NOT RUN**; single configured window is not complete enumeration |
| Normal close and two process reopens | Component and packaged CLI | Old session cannot reenter; new nonce on each reopen; all reports unusable |
| SafetyPoint already verified | C0 Online Backup/component/native CLI | Independent point verifies, still no WebView/migration permission |
| Cancellation | Controlled exception during component session | Lease released, retained input unchanged; GUI cancellation NOT RUN |
| Source data | Full logical digest/integrity/FK | Unchanged across inspection/native cases; only explicit fixture seeding and one separate Store-edit test write |
| Ordinary FullDay/Legacy/Employee/Project/backup/recovery | Targeted cases, packaged23 suite and CI | No new business rule or recovery semantics; GUI/installed qualification separate |

## Actual automated results

- Initial source target:22 PASS. Final product C1 target: **21 PASS**,5.392s
  (20 component +1 source-mode CLI). Earlier broader target: **76 PASS**,42.472s
  (before adding the extra deep-JSON test), includes24 C0,29 backup source/API
  and3 ordinary persistence cases. These overlaps are not independent totals.
- Frontend: **178 PASS**,0 skipped; includes12 new tests and actual TS/Python
  observation transport. Prettier, TypeScript and Vite build PASS. Existing
  large-bundle warning remains; new observer is not imported by product UI.
- Final matching packaged sidecar: **23 PASS**,41.088s; repeated coverage,
  including1 new C1 case. Existing Apply/Restore tests use their own new fixtures
  and gates; they do not touch a protected scene or qualify migration.
- Ruff check/format: **189 files PASS**; locked Python bundle/npm restore PASS.
- New independent cases: **33** (20 component +1 CLI +12 frontend).
  Discovery count932 backend is not by itself a PASS result.
- Final product [CI259](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47408993329)
  was running at report assembly; PR summary records observed final jobs and
  any later documentation-head run separately. No old CI is counted as C1.

Retained development failures: restricted cache writes failed and offline npm
cache missed; ordinary authorized host-cache locked restore succeeded without
policy/config changes. Restricted frontend attempt:162 PASS/8 FAIL, including
45s Python-fixture spawn timeouts and dependent assertions. The same assertions
then passed178/178 on the authorized host with no waits/assertions changed.
That attempt's shell subsequently completed format/build and returned0; its
frontend tests are **still recorded FAIL**, not hidden by the final shell exit.
Malformed deep JSON was hardened before final native build, not reported as a
confirmed customer-data incident. No historical tests become new C1 tests.

## Real Windows packaged CLI — source unchanged

App version0.1.0, build stamp `1cf67150b5a31e7f7d68f0bee7bd68540fcf1b47`.
Sidecar EXE SHA-256:
`6addc20c35cda8f1e5510aee7fc121ef4a737156e3439449e9c03bc6c01fbe36`.
Registry: ProductName Windows10 Pro, DisplayVersion25H2, build26200/UBR9974.
2 adapters Up: connected development host, not qualified offline VM. WebView
version is N/A to this CLI evidence; Tauri EXE/NSIS not run locally.

New profile `d36942bd-3ad0-449b-905a-77107bf6c7d6`; synthetic store **claim**
`6547ae0e-c0d1-478c-8c46-012f55d87370` is not an actual paired WebView.
Native tests run the actual TS observer against a synthetic in-memory read-only
Storage, then feed that bounded observation to the real packaged Windows EXE.
This is cross-stack native CLI verification, **not native WebView GUI attestation**.

14 child invocations: empty, valid pending, broken pending, foreign pending,
different store claim, controlled unreadable reader, controlled changing read,
first reopen, second reopen, test flag off, real SQLite Busy, C0 safety capture,
post-safety C1 inspection, unknown external pending. C1's13 invocations exit2
with expected refusal/incomplete states; C0 capture exits0. Nonzero2 here is an
asserted safety refusal, not an application success or an omitted failure.

C0 safety request `f9902428-be8f-4f37-a76d-995fe62dc4fd` retained. Original pending
ID `22222222-2222-4222-8222-222222222222` retained in the synthetic observation.
Full source logical SHA-256 before/after:
`343ba5eda08a65c0b2a518dd073f90063d6c788abdebf7c64ea17ec42a0bd041`.
Integrity **ok**, FK violations **0**, owned matching sidecar residue **0**.
Same integer1 FullDay/LegacyPM records, staffing/day snapshots, notes, Crew/
Employee/Project/Rig links and Employee sequence2020 are unchanged. Version and
Restore receipt tables are empty in this fixture, not a nonempty recovery test.
Only expected C0 marker/guard/safety files and intentional unknown test marker
were created outside SQLite; unknown bytes and safety point remain retained.

Local ignored evidence: `.local/c1-evidence/native-result.json`, fixture,
observer/runner scripts, build and test logs. Result file SHA-256:
`93148842e3d6e562cf92b2cd479f0517fe7f4fadd50b1747db3db8ca1ed4136d`.
No raw database, backup, local path, screenshot or diagnostic is uploaded.

## Remaining risks and approval requested

No confirmed unresolved P0/P1 is established within this partial component
scope. The missing positive authority is an explicit design gate, not a claim
that full C1 works. Do **not** approve the full Verified Quiescent capability or
PR A based on these results.

Next separately approve/design native write-intent authority before dispatch,
physical owned-store/origin/window lifecycle and complete writer ingress freeze.
Keep original day-editor/Apply/Restore transactions and receipt semantics;
unknown old stores/journals remain unsupported, never silently adopted. Existing
master Save unknown-result handling also needs a bounded independent contract.
After those are implemented/qualified, approve actual schema/version/rebuild
and backup/restore compatibility before PR A. #175 still waits PR A acceptance.

Real WebView store binding, multiwindow/old binary qualification, renderer
abnormal exit/restart, actual storage ACL/quota failure, C1 GUI/Narrator/DPI:
**NOT RUN**. Actual three-table migration/new schema: **not implemented**.
#153 R13/R14/R19 remain NOT RUN; offline installation/upgrade/OS restart remain
BLOCKED. No host/security change, production gate, customer migration, merge,
Issue closure, Release or UAT approval occurred.
