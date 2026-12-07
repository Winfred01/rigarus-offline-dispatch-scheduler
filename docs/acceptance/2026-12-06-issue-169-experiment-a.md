# Experiment A — INCONCLUSIVE, stopped before the native pipe method

**No native cancellation result was obtained. Do not report A PASS or a repaired337.**

## Authority and source

[Owner7470043735](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7470043735)
granted one bounded owned full-pipe diagnosis, not B/cancellation repair/migration.
Base main2070ef6ba1dc6face4fdeb8c9d39d73b0b07dd38;201/O1,202/O2,200 merged.
[Pre-code plan](../design/2026-12-06-issue-169-experiment-a.md) committed9c8dc29.

| Source/build identity | Actual fact |
| --- | --- |
| Initial evidence driver |4f692fa05ea3229f77bd8ddd2e7974f211590645 |
| Attempted diagnostic source | **82bc3af9470ae7ffb07b92892849c5f09103dfb7** |
| Actual attempted driver SHA256 | `b31c033b9fa28f04fff20a4fb842a86b82864d910c1906f844015b0996ba71b7` |
| Parent Python |3.13.7, MSC1944,64-bit; child requested same virtual-environment executable but failed before its own identity readback |
| Requested Python launcher EXE SHA256 | `200d001707ed494066ef00e31e38330e32490c2a74a450ca5d66d2179396fd0e` |
| OS /token | Windows11 Pro x64,10.0.26200, effective Administrator=false |
| Source product module/test | Exact201 bytes, unchanged; no build/new Sidecar/runtime |

Final driver9cb3e262fa68265dbd79fdf4f855d1914455dfaf adds only test-side identity
fields and removes an unexecuted extra supervisor wait. **It was NOT natively
rerun.** Final evidence-only HEAD and automatic CI are recorded in the Draft PR.

## Actual chronology — keep both startup outcomes

1. Initial explicit launcher invocation at4f692fa failed during UTF8 Git common-dir
   output decoded with the host GBK default. This was **before guard creation,
   child launch and native method entry**. Raw tool traceback/original source and
   an ignored preflight-failure record are retained; native sample count was0.
2. The test-only Git helper was changed to explicit UTF8, with a pure regression,
   committed82bc3af before any native fixture existed.9 pure tests passed; readonly
   preflight confirmed clean source, ordinary parent paths and absent native guard.
3. The authorized guarded launch at82bc3af exclusively created the fixed
   approval-specific attempt record, then launched one owned diagnostic child.
4. Child stderr reports AssertionError in the compound condition:

   `execution == attempt["execution"] and os.getppid() == attempt["parent_pid"]`

   This statement precedes child-started persistence, Trace construction and the
   original test call. Child exited **1**, forced=false; retained Popen wait/poll
   observed the exit. Parent printed INCONCLUSIVE; the outer PowerShell tool exit
   was1. The parent's separate Python numeric exit was not independently captured,
   so do not infer it from the intended return code.
5. No child-started or child-result file exists. **Native method entries0;
   targeted CancelSynchronousIo/WriteFile calls0; diagnostic child launches1.**
   These counts follow the actual failure site/control flow, not missing-marker
   inference alone. Two launcher invocations must not be mislabeled two full-pipe
   runs: the first was a preflight-only encoding failure and the second stopped
   before the only intended native test. No native sample was completed.
6. Stopped. The fixed attempt guard was not reset/deleted and no alternate
   Lab/request/guard was substituted. No third launcher/native invocation.

## Required native answers

| Question | Actual outcome |
| --- | --- |
| Cancel calls/origins/results |0 target calls; send/close cancellation not reached; no0/1168 result |
|1168 after a successful cancellation? |NOT OBSERVED |
| WriteFile/995 |NOT RUN /NOT VERIFIED |
| Ticket |Not created |
| Output thread/join |Not created /NOT RUN; diagnostic process exit is a different fact |
| Output thread Handle release |No LabOutput Handle created; native release contract NOT VERIFIED |
| Poisoned/no retry |NOT RUN, not guessed from source |
| Original native time/error assertions |Unchanged but NOT REACHED; no elapsed/995/0 PASS |
| Owned process cleanup |Child exit1 observed, no forced termination; exact driver+execution command-line residual count0 |
| Original337 cause |Still UNCLASSIFIED; A supplies no cancellation evidence |

The consumed attempt has a real owned child process and raw stderr, but **not a
real full-pipe sample**. Classify the overall experiment INCONCLUSIVE, not native
PASS and not proof that LabOutput's contract failed. The test-driver admission
refusal itself is confirmed; the failing boolean within the compound guard was
not logged separately. Execution-token equality is expected by construction,
but cannot be substituted for a child-side per-condition observation.

## Hypothesis and next separate decision

Windows venv process indirection is a plausible contributor to the parent-PID
assumption. CPython3.13.7's [venvlauncher source](https://github.com/python/cpython/blob/v3.13.7/PC/venvlauncher.c)
describes a redirector launching the original interpreter. This source-level
fact does **not** prove the actual failed child process chain or which boolean
failed. No new process experiment was run to resolve it.

Before another pipe run, review a **test-driver-only launch identity preflight**:
record token-match, actual PID/PPID, expected parent and exact Python/redirector
identities without creating a Pipe. Retain real ownership/creation identity; do
not remove the parent check, accept arbitrary grandparents or rewrite expected
PID to match whatever is observed. Select a verified launch strategy only after
evidence and approval. This is not an O1/product cancellation fix.

Postfailure9cb3e26 adds that per-condition evidence for future use, while retaining
the exact guard. Pure tests also revealed/restricted the supervisor timeout's
unexecuted second8s wait: it now waits once, targets only its retained child on
timeout, and treats unobserved termination as INCONCLUSIVE. Neither postfailure
change was executed natively; the attempted82bc3af remains immutable history.

The original attempt directory must remain consumed. A new preflight/native
attempt needs **separate explicit owner authorization**, its measured source/
Python identity and a newly approved linked evidence/guard location. No automatic
retry under the old guard/permission. B remains NOT APPROVED regardless of A.

## Actual checks and preserved data

| Layer | Actual result |
| --- | --- |
| Before guarded launch |9 pure driver tests PASS, including UTF8 correction; original method inherited unchanged |
| Final pure suite | **11 PASS /0 FAIL**, includes the9, not20 independent passes |
| Locked restore/format/lint | uv0.10.12 sync --locked --offline; Ruff/format PASS, no lock change |
| Privacy/UTF8/links/diff | Final measurements recorded with Draft PR; no raw evidence uploaded |
| Product/native behavior repair |NONE; LabOutput/original test unchanged |
| Actual Windows full-pipe qualification | **INCONCLUSIVE /native method NOT RUN** |
| New build/package/SQLite/S3/DDL |NOT RUN |

CI337 FAIL log and CI344 cancellation log were saved locally, with originals
unchanged on GitHub.344's source Python1065 PASS and successful Sidecar build do
not make its cancelled packaged Foreman stage a PASS; cancellation cause unknown.
Later automatic PR CI is separate and must not count as this experiment or repair.

The original15 evidence records and192 bundle files, original Request/Profile/
S3 guard/DB/WAL/SHM were independently rehashed before/after; raw databases were
never opened through SQLite. A's new attempt/exit/stdout/stderr and startup error
stay in local ignored evidence. Parent/child paths, PIDs and raw handles are not
published. Root owner edits remain untouched.

## Final disposition

**INCONCLUSIVE. No new confirmed product P0/P1; test-driver startup qualification
is incomplete.** No evidence to classify337's race, cancellation outcome or
resource safety. Do not merge this as an accepted native qualification; human
review must address the harness admission before any newly authorized sample.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
Descriptor NOT GENERATED; B/S3/migration/PR A/175/auto scheduling/ZIP unapproved.
No merge/Issue closure/Release, host/runtime/security/automation/customer/D10 work.
