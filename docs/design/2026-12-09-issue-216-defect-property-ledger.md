# Issue 216: historical defect-to-property ledger (incomplete)

Baseline `012fda470f875fd607ab88a44176cb94bed04980`.
This ledger separates fixed defects, contract families, unresolved observations
and property qualification. It never treats a native FAIL as a fixed bug.

The public closed-PR metadata survey found **137 merged PRs**, #12 through #214,
including feature/test PRs. Only 17 titles match fix/bug/defect/regression wording.
A separate full baseline Git-history subject scan found **52 non-merge candidate
commits** with `(^fix([(:]|:)|bug|defect|修复)`, case-insensitive ERE. Neither title
scan is a complete defect inventory: feature PRs can contain repairs, and a
commit can contain multiple defects. Candidate extraction and patch review must
continue. The full bounded subject index is preserved below to avoid counting
only convenient examples.

## Known invariants and evidence layers

| Origin | Defect/invariant | Actual source or regression pointer | Property status / required layer |
|---|---|---|---|
| P06 / review6258743856 | Validate every raw ID before equality deduplication; bool/float aliases must not disappear | employee_foundation.apply_preset; test_employee_preset_validation; test_employee_foundation_properties | NEW actual-source RED2/GREEN15; old implementation mutation killed2; strengthened pilot14 PASS; pure rule only; PR218 unmerged |
| PR209 | NFC/casefold display/key; active reuse; inactive refusal; ordered value-copy; limits; search ordering | employee_foundation.py and pilot14 | NEW seeded independent-oracle coverage; these are contract families, not ten proven historical bugs; no persistence qualification |
| PR190 / ebf8e7b | Repeated failed proofs cannot erase known Committed or native Blocked | day_create_intent.rs; Rust repeated-authority regressions | Existing deterministic coverage inspected; generalized event-sequence property pending; Rust/native layers retained |
| PR192 / 24e062a | First terminal authority survives contradictory outcomes and failed terminal persistence | day_create_intent.rs::conflicting_terminal_outcomes_preserve_first_authority_without_another_claim and first_authority_survives_failed_terminal_persistence_and_later_contradictions | Existing both-directions/two-reopen cases; generalized sequence oracle pending; NOT RUN here |
| PR196–197 | Output deadline, poisoned channel and owned cancellation differ from actual IO completion | offline_lab.py; test_offline_lab_output.py | Native cases retained; pure model extension must not replace Windows evidence; CI337 cause still unclassified; CI347 send0→close1168 historical FAIL |
| PR200/202/211 | Stable object continuity differs from mutable size; first failed role and short circuit preserved | test_s3_identity_observation.py; test_am1_readiness.py | Existing exhaustive boolean interleavings and fake metadata inspected; original native S3 cause remains unconfirmed; no new construct |
| PR205 | Only exact owned D→C or D→L→C; PID alone is insufficient | tests/pipe_process_identity.py; test_pipe_process_identity.py | Existing pure identity cases; generalized topology/state mutations pending; no new child |
| PR208 | JSON UTC fields stay strings; duplicate/unknown keys and altered bytes reject | scripts/ExperimentAReleaseReadback.ps1 and Test-ExperimentAReleaseReadback.ps1 | Existing fixed examples; generated JSON/type/duplicate-key properties pending; no authorization record written |
| PR213 / 79065b3 | Every post-Popen failure retains first cause and bounded owned cleanup; unknown exit cannot PASS | tests/offline_lab_migration_launcher.py; test_offline_lab_migration_supervisor.py | Existing stage/fault matrix; event-sequence property pending; no Worker invocation |
| PR214 | Typed non-string keys cannot collide; cycles/budgets bounded; partial persistence is Incomplete | scripts/SafeEvidence.ps1; Test-SafeEvidence.ps1 cases integer/string, enum, Boolean, cycles, budgets | Existing52 pure + disk history retained; generated typed-graph properties pending; no CIM/disk rerun here |
| PR85 | Progress JSON cannot traverse provider metadata; append must preserve reader sharing and errors | acceptance harness and its tests | Native PS5.1 regression retained; generated primitive projection/append-state properties pending |
| PR151/173/174 | Tour focus, calendar modes, navigation and keyboard tables preserve usable state | corresponding frontend/UIA regression suites and native acceptance reports | Model/DOM properties need independent focus/state oracle; native keyboard/GUI evidence cannot be replaced |
| PR60/#42 | Readiness accepts exact bounded ready signals; delayed or absent readiness preserves deadline/failure | sidecar.rs::readiness_tests and startup tests | Existing Rust/native tests; generated malformed frames/time schedules pending |
| PR12/#5 | No-match grep is successful scan; unexpected paths, secrets and command errors still fail | scripts/Test-RepositoryPrivacy.ps1; original commit796409f | Existing regression history; generated path/error-code properties pending |

The source pointers were inspected statically; only the 29 employee pure methods
were executed in this slice. Prior PASS counts are history, not a rerun.
Do not remove any old deterministic, GUI, database or native regression merely
because a property exists.

## Full candidate-commit subject index

Every entry below still requires per-defect patch decomposition and a distinct
test evidence record before exhaustive conversion can be claimed. The mapping
above is a starting point, not an implicit PASS for these rows.

| Commit | Subject | Exhaustive property status |
|---|---|---|
| `79065b3b5189` | fix: supervise one owned S3 rehearsal worker through early faults [skip ci] | Pending patch-to-defect mapping |
| `b1d2d94feaaa` | fix: separate S3 held identity from verified content state [skip ci] | Pending patch-to-defect mapping |
| `a03cbec95759` | fix: bound S2 output backpressure by the live session deadline | Pending patch-to-defect mapping |
| `1e616e75832e` | fix: retain real read handles for S2 source and safety output identity | Pending patch-to-defect mapping |
| `e01e8b075560` | fix: preserve controlled S2 exit after launcher pipe loss | Pending patch-to-defect mapping |
| `40e848ac7e1e` | fix: stop the private S2 input reader before interpreter shutdown | Pending patch-to-defect mapping |
| `058e7b59f31c` | fix: permit read-only held metadata and preserve native refusal traces | Pending patch-to-defect mapping |
| `db747ab10abd` | fix: bind runtime lab regression children to the exact checkout | Pending patch-to-defect mapping |
| `24e062a7e4bf` | fix: preserve known Create authority and report conflicting evidence | Pending patch-to-defect mapping |
| `ebf8e7b18122` | fix: retain known server outcome through repeated unavailable proofs | Pending patch-to-defect mapping |
| `3ec2b8fa39f9` | fix: block native admission when terminal receipt revalidation fails | Pending patch-to-defect mapping |
| `6dea1617a2b3` | fix: canonicalize native envelope identity and preserve strict scope on reopen | Pending patch-to-defect mapping |
| `8624704cad7c` | fix: avoid COM implementation counter field collision | Pending patch-to-defect mapping |
| `1cf67150b5a3` | fix: bound malformed C1 JSON depth without losing fail-closed response (#169) | Pending patch-to-defect mapping |
| `52de88bc1af3` | fix: preserve v1 archive semantics separately from C0 admission (#169) | Pending patch-to-defect mapping |
| `09094fd0cf31` | fix: expose saved schedule tables to keyboard review (#168) | Pending patch-to-defect mapping |
| `e66ac89f6245` | fix: compact saved-check review while retaining every observation | Pending patch-to-defect mapping |
| `524705accc5d` | fix: keep multiweek grid viewport compact after native comparison | Pending patch-to-defect mapping |
| `6c3ab80c7cbd` | fix: clarify remaining multiweek and unavailable workflow UI (#168) | Pending patch-to-defect mapping |
| `89b93e4a98d8` | fix(ui): retain explicit legacy mode across calendar remounts | Pending patch-to-defect mapping |
| `8a74fd5ba174` | fix(ui): unify schedule navigation and route project Assign to Full Day | Pending patch-to-defect mapping |
| `2cda6f879ad4` | fix: keep saved-check review anchored to one week | Pending patch-to-defect mapping |
| `d5912bd7d6d9` | fix: align Projects list and details in a responsive two-column workspace | Pending patch-to-defect mapping |
| `15b8489e8bc4` | fix: make employee calendar layout and span selection usable in native EXE | Pending patch-to-defect mapping |
| `0675f91e049e` | fix: retain verified review context across restore preview cancellation (#153) | Pending patch-to-defect mapping |
| `34521815395c` | fix: isolate maintenance faults from read-only inspection (#153) | Pending patch-to-defect mapping |
| `67cfcd1f5076` | fix: retain exact uncertain recovery identity in desktop controls (#153) | Pending patch-to-defect mapping |
| `a014adcb33a6` | fix: harden recovery path pins and retained worker shutdown (#153) | Pending patch-to-defect mapping |
| `05bc3d0a7a6c` | fix: align backup detail labels and contextual help after native review | Pending patch-to-defect mapping |
| `054f3181b03b` | fix: isolate build lookup stdin and cover malformed backup budgets | Pending patch-to-defect mapping |
| `ec932793f00b` | fix: return dismissed first-use tour focus to Help (#143) | Pending patch-to-defect mapping |
| `3916f2cfc655` | fix: contain first-run tour keyboard focus (#143) | Pending patch-to-defect mapping |
| `bcb4f855c782` | fix: qualify first-run tour handoff and storage notice (#143) | Pending patch-to-defect mapping |
| `6040dd4b7f32` | fix: reject non-string guided tour exit markers | Pending patch-to-defect mapping |
| `98ec7f9ef1ed` | fix: avoid inferring dated staffing from search master details (#99) | Pending patch-to-defect mapping |
| `2ab1eb8f5af1` | fix: reuse existing selected view style for evidence modes (#101) | Pending patch-to-defect mapping |
| `9584a77de67f` | fix: clarify daily versus paired legacy calendar labels (#101) | Pending patch-to-defect mapping |
| `8e512c8edbb3` | fix: retire consumed Locate target when leaving job schedule (#71) | Pending patch-to-defect mapping |
| `801c99e611b5` | fix: harden read-only chain responses, input help and native cancellation | Pending patch-to-defect mapping |
| `56e1bca65620` | fix: retain independently confirmed before effort in chain preview | Pending patch-to-defect mapping |
| `35aae629a4e3` | fix: reject contradictory crew locks and retain failed-date diagnostics | Pending patch-to-defect mapping |
| `d5e7a161fea4` | fix: include complete qualification proof in Restore observations | Pending patch-to-defect mapping |
| `6ab055673ca7` | fix: expose protected resource source identities in impact scope | Pending patch-to-defect mapping |
| `648afbd51c82` | fix: reload changed impact scope only after clearing selection | Pending patch-to-defect mapping |
| `e8f62507ccb7` | fix: admit bounded annual scopes through read-only impact bridge | Pending patch-to-defect mapping |
| `675d090037d8` | fix: retain recovery until exact Draft receipt acknowledgement (#120) | Pending patch-to-defect mapping |
| `9864a6c0880a` | fix: explain day-based snapshot staleness explicitly (#99) | Pending patch-to-defect mapping |
| `ef8ecf0a8107` | fix: retain canonical missing evidence for empty plans (#28) | Pending patch-to-defect mapping |
| `e028564cfe17` | fix: allow supervisor reads during acceptance log append (#35) | Pending patch-to-defect mapping |
| `a3bffe446367` | fix: materialize acceptance progress text before JSON (#35) | Pending patch-to-defect mapping |
| `da66698fd994` | fix: keep week filters visible and reveal saved drafts | Pending patch-to-defect mapping |
| `796409febc08` | fix(ci): report success when privacy scan finds no matches | Pending patch-to-defect mapping |

## Completion rule

For every confirmed fixed bug, require: exact originating/fix commit; invariant;
valid/invalid generator domains; independent oracle; stable counterexample and
seed; execution against actual source; regression-first or mutation proof;
non-integration tests distinguished from required Windows/SQLite/GUI/offline
checks. One defect can require several properties and one property can protect
several defects; counts must not be equated. Unknown historical failures remain
unclassified until evidence supports a cause. Whole-history completion is
**NOT ACHIEVED**. No deletion eligibility is inferred from this index.
