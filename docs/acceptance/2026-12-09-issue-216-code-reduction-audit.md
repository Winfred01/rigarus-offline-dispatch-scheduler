# Issue 216: code reduction baseline and first verified property slice

This is a measured baseline and a completed P06/property slice, **not a claim that
half the program has been safely removed or every historical defect converted**.
Baseline Git commit: `012fda470f875fd607ab88a44176cb94bed04980`.

## Reproducible measurement

Read the tracked tree with `git ls-tree -r -l -z <commit>`, then read each unique
blob with `git cat-file --batch`. Decode text as strict UTF-8; keep binary bytes
separate. Count physical lines with splitlines and nonblank lines with strip.
Do not count dependencies, documents, screenshots or tests as production code.
Python AST statement counts exclude string-expression/docstring statements.
No application module, database, worker or native experiment is run by this audit.
Raw local inventory and its read-only tooling remain local; the definitions below
are sufficient to independently repeat the counts using Git objects.

| Category | Files | Bytes | Physical text lines | Nonblank |
|---|---:|---:|---:|---:|
| Python backend module tree, including shipped engineering CLIs | 121 | 992,080 | 26,713 | 24,525 |
| React/TypeScript/CSS source tree | 59 | 622,752 | 20,079 | 19,776 |
| Rust source files, including inline tests | 11 | 270,367 | 7,288 | 7,125 |
| .NET compatibility CS/XAML | 34 | 80,440 | 1,815 | 1,598 |
| Test directories and test drivers | 154 | 1,652,818 | 41,980 | 38,805 |
| Engineering scripts | 48 | 437,491 | 7,346 | 7,138 |
| Documentation and reviewed media | 321 | 8,151,383 | 37,154 | 31,186 |
| Dependency locks | 4 | 303,454 | 10,889 | 10,016 |
| Other config/assets | 30 | 47,774 | 1,070 | 1,055 |

Total tracked tree: **782 files / 12,558,559 bytes**. Binary media contributes bytes
but no text lines. Rust includes 1,959 inline test lines / 1,943 nonblank lines.
Reviewed cfg(test) module spans are daily_evidence269–407,
database_recovery417–471, day_create_intent1111–1815, draft_journal188–430,
draft_restore359–525, replanning590–748, restore_faults92–120,
safe_backup403–533, schedule_search107–182, and sidecar38–57/1152–1217/1320–1488.
These spans are measurement exclusions, not deletion requests.

After separating those inline tests, maintained source is **53,936 physical
lines / 51,081 nonblank lines**, including .NET compatibility. The active
Python/Web/Rust trees account for 52,121 physical lines. Python has **11,701 AST
statements** under the definition above. A 50% target for the compatibility-inclusive
baseline would remove at least **26,968 physical lines of actual maintained
source**, with corresponding behavioral proof. Minification or deleting blank
lines does not establish a reduction in complexity or executable statements.

## Dependency audit and why no mass deletion was made

The AST import graph reaches 115 of 121 backend modules from api, sidecar and
__main__. It found no dynamic import/exec/eval call sites in that module tree;
this does not prove absence of external CLI callers, packaging or reflection.
An exact signature/body AST scan found no duplicate Python functions spanning
at least ten physical lines. This only rules out that narrow duplicate class.

Six modules (917 physical lines) are outside that entry-root graph:
day_capability_example, day_driver_example, day_recommendation_example,
day_rig_example, day_weekend_example, recommendation_example. All six are explicit
engineering CLI contracts in README or the delivery playbook; recommendation_example
is also imported by test_recommendation_generator. Therefore they are **not dead
code** and were retained. Even removing all six would be only 1.7% of maintained
lines and would break existing documented/tested behavior.

No 26,968-line removable set is supported by this evidence. WPF readers, legacy
half-day identity, frozen schemas, backup-v1, receipt recovery, maintenance
admission and fault tooling remain dependencies or historical contracts. A
generated-input test cannot replace required native, persistence or offline
qualification. Deleting acceptance media would shrink repository bytes without
reducing program code and would destroy evidence.

## Completed engineering work

- Separate Draft PR 218 fixes P06 after actual RED evidence. It adds 3 net product
  lines; production reduction so far is **0%**, not 50%.
- This PR 217 remains test-only relative to the PR 218 base. It strengthens the
  original 11-method pilot into 14 methods with independent expected values,
  first-mention union oracle, preserved inputs, bool/float collisions, Unicode
  equivalence and width distinctions, 49/50/51 limits, mixed search populations
  with 99/100/101/150 active matches, and all approved BIDI/Cc controls.
- Real Windows Python 3.13.7, 27 applicable locked packages, assertions active;
  actual project files imported after blob verification. P06 15/15 plus pilot
  14/14 passed. These are 29 test methods, not a fabricated count of random cases.
- The original 11/11 passed on exact original PR 217 head e45f313; the old
  manually transcribed-source result remains historical.
- The P06 old-function mutation is killed by the two original regressions.
  The strengthened pilot's alias method also kills it (one method, six failing
  subcases, zero errors). These intentional mutation failures are not GREEN tests.
  No full CI, GUI, Pipe, SQLite, CIM or native qualification was run.
- Ruff check/format and staged privacy pass. [skip ci] prevents a broad pipeline
  from starting unrelated native/database tests. A skipped pipeline is not PASS.

## Remaining slices and deletion gate

1. Complete per-defect extraction from actual historical patches, beyond the
   candidate index in the linked ledger. Give each defect an invariant, generator,
   independent oracle, minimum counterexample, real-source RED/GREEN or mutation
   evidence, and required integration layer.
2. Audit actual callers and public behavior before extracting shared logic.
   First assess pure duplicated validation/snapshot code; retain typed FullDay/
   LegacyHalfDay and old frozen-version implementations. Each proposed deletion
   needs a dependency diff, behavioral equivalence and scoped regression evidence.
3. Measure the new production LOC and AST statement counts after each accepted
   slice. Stop when a required behavior, unknown consumer or safety boundary would
   be removed. Do not promise 50% if equivalence cannot support it.

Current evidence supports human review of the two focused Draft PRs, not bulk
deletion. Historical CI337/344/347 and S3_IDENTITY_LOST remain unchanged.
The root user changes and frozen worktrees/packages were not written. Private
221-file evidence was not independently rehashed here; no new 221/221 claim.
All three global gates remain false; Descriptor NOT GENERATED; S3-A NOT RUN.

## Actual pure-source identities

| Input | SHA256 |
|---|---|
| Actual repaired employee_foundation.py | `feeb038673db743315c4d5ee757365c96ef40af35e1d51ed826b78a456ce97b7` |
| Strengthened pilot module | `f335107ed2e4d4c756854eb8fd3a0f29121ec78be4c30befc47497c76c8df114` |
| P06 regression module | `2b923e56794c04a8f1b8e01ff1d2e571df305a8f6c35168f0b5e92489781405a` |

Both pure test modules import only the actual employee_foundation product module
and stdlib. They can be independently run from the backend folder with the locked
environment using unittest discovery restricted to each exact filename; do not
run unrestricted discovery for this slice. The local isolated audit harness also
verified actual module __file__, Git blob and no forbidden calls. The strengthened
pilot requires the separate PR218 fix; the PR217 base is that repair branch.
