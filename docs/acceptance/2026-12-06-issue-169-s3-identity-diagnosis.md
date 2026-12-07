# S3_IDENTITY_LOST: source diagnosis and correction review

**Likely cause — further evidence needed. No runtime correction or second run.**

## 1. Disposition and evidence identity

Main is `89b96be9c33a56ee7b9f6f3172c676929e584c1b`. PR198 is merged;
[PR199](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/199)
remains Draft/unmerged at `b657654d701e527a8dc048d69b26b71cc5990f70`.
Its exact-head [CI336](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47703967011)
is 3/3 SUCCESS. That does not turn its one native FAIL into a PASS.

The original native-tested source is **91937de2fd325bfdcb7a644baa35334802655044**.
This independent diagnosis starts from main and imports none of PR199's product
code. [Pre-test Design-First plan](../design/2026-12-06-issue-169-s3-identity-diagnosis.md)
was committed as dea044d before adding pure tests. No runtime source is changed.

| Original fact | Evidence and interpretation |
| --- | --- |
| Worker2 /launcher1, not forced | Local owned-process observation and launcher assertion; raw stdout only says Blocked/S3_IDENTITY_LOST |
| Descriptor/SafetyPoint not generated | Original acceptance record and empty descriptor directory; no candidate/hash to freeze |
| Source schema21, history21, integrity ok/FK0 | **Historical** independent mode=ro postfailure audit; not re-executed here |
| Logical SHA before/after equal | `d3cf2d658cd53962032873539952daabf0846492573dfc9a0ba5ec936020e1f3`; includes all tables, sequences, history and mixed typed fixtures |
| Actual EXE SHA256 | `ced5d7c68c1be80621bc6e87e6590c10fc230b63d23583bcbbdd7b40fd048acb` |
| Original DLL /PYD SHA256 | `4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea` / `1f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2` |
| Runtime | Historical matched SQLite3.54.1; no Runtime load/probe/build in this diagnosis |
| Original request | `b4ebaad5-8766-4a8f-b8a3-63dde964d658`, unchanged, not replaced or resent |

The [original stopped-run report](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/blob/b657654d701e527a8dc048d69b26b71cc5990f70/docs/acceptance/2026-12-06-issue-169-s3-descriptor.md)
is retained unchanged. Local byte-hash checks cover original registration,
Profile marker, DB/access guard/WAL/SHM, one-use guard, stdout/stderr, observed
exit, historical audit and EXE/DLL/PYD. These files are never opened through
SQLite here. No cleanup or claim that WAL/SHM must be absent is made.

## 2. Three subconditions: what can actually be determined

Frozen source:
[pins162–191](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/blob/91937de2fd325bfdcb7a644baa35334802655044/src/Rigarus.Backend/rigarus_backend/offline_lab_migration.py#L162),
[check300–346](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/blob/91937de2fd325bfdcb7a644baa35334802655044/src/Rigarus.Backend/rigarus_backend/offline_lab_migration.py#L300).

```python
container_held() and source_held() and physical(db) == db_id
```

| Branch | Exact code behavior | Actual failed-run conclusion |
| --- | --- | --- |
| A container_held | Opens real read/no-delete handles for **all ancestors, root first**, then container; compares each complete Image.file_id dictionary; all() stops at first inequality | A/B/C culprit **Unconfirmed**. A could fail at an ancestor, not necessarily container itself. No per-pin before/after metadata recorded |
| B source_held | Same mechanism for all DB ancestors and DB; acquired after schema initialization/seed, before lab-registration; container is sampled again as an ancestor | If A false, B was NOT EVALUATED. No native per-handle evidence proves B true/false |
| C physical(db)==db_id | ordinary()/lstat, reject unsafe type/reparse and multiple file links; compare Python st_dev/st_ino; does not compare size | Runs only if A and B true. Historical pre/postfailure path IDs match, but actual check-time evaluation/result unknown |

Python AND evaluates A→B→C; all() inside each held callback also evaluates
root→leaf. A generic aggregate error cannot identify the first false branch or
whether later branches ran. A helper exception would normally propagate its own
FILE_ID_UNAVAILABLE/PATH_UNSAFE code rather than become S3_IDENTITY_LOST. Thus
the observed code identifies a **boolean aggregate refusal**, not proof of a
particular handle failure, reparse or permission event.

The descriptor-directory pin is also entered, but its yielded checker is not
called by this aggregate. That is not evidence of continuous per-pin sampling;
its handles remain held by the context. No new permission is inferred from it.

## 3. Image.file_id: physical identity versus mutable state

[Image.file_id107–132](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/blob/91937de2fd325bfdcb7a644baa35334802655044/src/Rigarus.Backend/rigarus_backend/db_recovery_io.py#L107)
returns **volume + file_id + size**, after checking that native metadata is
readable, reparse is absent and link count is one. S3 compares the entire dict.
Image's existing recovery-image uses need sealed content/length validation;
changing this shared method globally would be an unjustified safety regression.

Microsoft describes VolumeSerialNumber + FileIndex as object identification,
and nFileSizeHigh/Low separately as length. File IDs have filesystem/time limits;
64-bit IDs are not a universal ReFS guarantee. A future correction must retain
live handles and supported-filesystem/path validation, not rely on stale IDs
alone. See [BY_HANDLE_FILE_INFORMATION](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/ns-fileapi-by_handle_file_information)
and [GetFileInformationByHandle](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getfileinformationbyhandle).

**Confirmed source-level mechanism:** if size alone changes, the S3 held check
returns False despite identical volume/file ID. Pure tests execute the frozen
functions and reproduce this for a fake directory, a fake DB and a fake ancestor.
This establishes a semantic coupling, **not the actual native root cause**.

Container pins precede profile/seed creation; source pins precede the registration
file. These controlled operations change directory contents after pinning. Normal
SQLite/WAL/checkpoint activity can change file state without replacing its object.
Neither fact proves that Windows returned a changed Size in this run. Directory
size reporting, the exact file/ancestor, before/after values and the exact WAL
event are **not recorded and not newly tested**. Do not promote this plausible
sequence into confirmed causality or assert all directory additions change Size.

Container/DB native Volume/File ID equality at the failed check remains Unknown.
The historical audit asserted Python path physical identity initially/finally;
that is narrower than a native handle trace through the refusal. No actual
replacement/reparse/permission cause has been demonstrated. Their absence at
every instant also cannot be proved from the grouped log.

## 4. Timeline: source order is not observed phase telemetry

| Step | Code location / actual record | Classification |
| --- | --- | --- |
|1 Launcher creates fresh container | Frozen launcher; original container identity/one-use guard | Confirmed existing construction record |
|2 descriptor directory created | construct264, directory present | Confirmed existing artifact |
|3 container pins acquired | construct265; later registration means preceding scopes entered | Inferred from frozen control flow, no individual native snapshots |
|4 schema21 initialized | create_synthetic_profile266; historical audit21 | Confirmed resulting state; exact native event times not logged |
|5 fixed synthetic seed committed, WAL witness | seed_lab268 and registration witness | Confirmed recorded seed identity/digest; no new execution |
|6 DB+parents and descriptor pinned, C0 Lease held | construct270–278 | Inferred from reached registration, not proof of all identities at later refusal |
|7 lab-registration sealed | construct282–292; original file retained | Confirmed artifact |
|8 connection FK0 and other policies chosen/read back, WAL required | construct348–365 | Inferred: grouped error lies after this block; no standalone PRAGMA event log |
|9 first check | construct366, before BEGIN | **Unknown** whether this was the failing invocation |
|10 BEGIN IMMEDIATE, reserved=True | construct367–368 | **Unknown** reached/succeeded; absence of started is insufficient |
|11 second check and source validation | construct370–380, after BEGIN | **Unknown** whether this was the failing invocation |
|11b logical_digest check callbacks before started | construct381 | Additional possible failing invocation(s), also unlogged |
|12 durable started.json | construct392–402 | Durable record not reached/observed; no inference that BEGIN never ran |
|13 safety copy/independent verify | Later block | Not reached in retained failed-run evidence; no SafetyPoint |
|14 three-table rebuild loop | Later block after safety | Not reached; no candidate generated |

The first check **in source** is pre-BEGIN. The failing check **in the actual
attempt** is not localized to pre/post-BEGIN. Source schema21 afterward means
OriginalSchemaObserved, not proof that a migration transaction was rolled back.

## 5. Minimal correction proposal — NOT implemented

First add S3-private, bounded subcondition/phase observation; preserve the refusal.
Only if separately approved, separate S3 identity/state contracts locally.

| Protection | Required future behavior; never replaced by a stable tuple alone |
| --- | --- |
| Stable object identity | Keep exact owned live handles, original share/access/open flags, volume+file ID equality and same owner/thread/lifetime. Reject unavailable/closed/mismatched metadata |
| Path and parent binding | Recheck each controlled path/ancestor's ordinary type/reparse attributes and binding to the pinned object; retain no-delete handles. Filesystem limitations/unknown binding block. No symlink/rename loophole |
| DB physical path | Keep the independent st_dev/st_ino comparison and link-count checks, plus native path/handle binding. A stale handle alone does not prove the pathname still denotes it |
| Content/state | Keep schema21 hash/history/Profile, complete logical digest and snapshots/IDs/sequences. Keep parent ownership, exact actor/file inventory, deadline and transaction policy checks |
| Allowed mutable state | Directory entries only within the current fixed phase allowlist; DB/WAL/SHM only within explicitly expected initialization/checkpoint behavior and complete logical equality. Unexpected logical data, actor or file still blocks |
| Sealed files | Registration, started, safety/candidate/result retain exact length/hash, strict readback, exclusive creation and output ownership checks. No global removal of size |
| Backup/rebuild | Keep independent SafetyPoint Verify, dependency/PK/FK/index/trigger/history/sequence preservation, rollback-only construction and all current stop conditions |

Removing Size from an **S3-local physical comparator** would not itself remove
replacement detection based on live handle/volume/file ID/path binding. However,
that narrow claim does not qualify replacement resistance or content integrity.
The full independent obligations above need tests. In a fake API that does not
emulate Windows sharing, a path can be redirected while its old handle stays
valid: tests intentionally show why both handle and path checks must remain.
These tests do not allege a demonstrated Windows replacement vulnerability.

Smallest contemplated runtime diff: only offline_lab_migration.py's private pins/
check and dedicated tests. Preserve Image.file_id, C0/C1/S2, backup_paths and public
recovery contracts unchanged. A change needing new filesystem support, safety
boundary, protocol, Schema or production code stops for separate review.

**No runtime change has been made, no corrected product SHA/EXE exists, and no
claim of safety non-regression or functional native repair is made.** The proposed
separation is reviewable; its implementation and Windows qualification are pending.

## 6. Future diagnostic contract (design only)

Keep bounded fail-closed classification. Possible private reason codes:
S3_CONTAINER_HANDLE_IDENTITY, S3_SOURCE_HANDLE_IDENTITY,
S3_DATABASE_PATH_IDENTITY; keep the top-level Blocked/legacy error association.
Do not catch an earlier helper error and falsely label a later comparison.

- Explicit phase: PreBegin /PostBegin /BaselineDigest /later fixed checkpoints;
  track BEGIN success separately, never infer it from a filesystem artifact.
- Role: ContainerAncestor /Container /SourceAncestor /Database; bounded ancestor
  ordinal only, no path. First-failure code plus later **NotEvaluated**, not False.
- Flags: stable_identity_match, mutable_size_match, metadata_readable,
  path_binding_match, comparison_includes_mutable; Unknown if not sampled.
- Transaction-active/FK-policy readback, current native Blocked state and false
  authority flags; session/generation only as non-sensitive lab-local correlators.
- Do not expose raw identity numbers, exact sizes, handles/pointers, paths,
  usernames, full Profile records, payloads or credentials. No raw traceback.
- Retain the existing budget, observation count limits and original records;
  diagnostic sampling never changes admission or turns Unknown into Ready.

Do not eagerly evaluate unsafe later branches after a failure just to populate a
report. Capture snapshots as checks run and mark omitted branches NotEvaluated.
Mock call-order/exception tests already establish this distinction; no native
diagnostic output has been implemented or tested in this slice.

## 7. Actual checks and limits

| Layer | This slice's actual status |
| --- | --- |
| Pure Python fake-metadata contracts | **18 PASS /0 FAIL**, CPython3.13.7; no database/native call/child process in test code |
| Frozen provenance | Four exact function snippets + aggregate from91937de, with source hashes/line locators; source snippets are data, no migration SQL or module import |
| Positive/negative contracts | Size-only divergence; unchanged identity; volume/file ID mismatch; closed handle; reparse/hardlinks; mocked file/parent replacement; same-length content mutation; all eight outer boolean combinations and nested short circuit; original flags/order/cleanup |
| Proposed stable projection | Pure comparison illustration only; NOT an integrated admission function or runtime fix |
| Locked restore | uv0.10.12 sync --locked --offline, current lock unchanged, isolated environment |
| Ruff /format /UTF8 /links /staged privacy /diff | PASS: both new test files; strict UTF8/AST/local links for four changed files; privacy722 staged paths; no whitespace errors |
| Windows native /new build /new DB audit /second descriptor | **NOT RUN**, prohibited in this slice |
| Actual file replacement /directory size /WAL phase telemetry | **NOT RUN**; fake contracts do not cover OS enforcement |
| Existing integrity/FK/residual0 | Historical PR199 evidence only, not newly counted as PASS |
| Current diagnosis HEAD CI | Separate from336; see live Draft PR check ledger, no inherited PASS |

Initial wrong relative tool/source locators and first formatting check were
corrected before final checks. They launched no native worker or SQL and did not
change assertions, budgets or the original failed sample. No product regression
suite/build was manually rerun merely to inflate test counts.

## 8. Next owner decision: correction and a separate bounded construction

**No retry approval is assumed.** The exact historical culprit and failing phase
remain Unconfirmed. First approve a bounded S3-private diagnostic/correction diff
with the unchanged before-contract tests and the independent protections in §5.
Review exact resulting source SHA before allowing a matching packaged build.
This diagnosis commit is not the source identity of a corrected product.

Before a new run, present: code diff; pure and applicable regression results;
exact new product SHA/build identity; actual new EXE/DLL/PYD SHA256; expected
Runtime/Source ID (same approved3.54.1 unless separately changed); sanitized phase
schema; one approved construction only and owned-process identity/deadline.
Hashes not built/measured are **TBD**, never copied from the old EXE as expected
new identities. If unchanged DLL/PYD are reused, independently remeasure them.

The smallest next authorization can be **diagnostic-only S3 pins/check changes**,
leaving all comparison semantics intact. A separate owner-reviewed decision may
then approve the stable-identity/content separation after its safety tests. Do
not bundle an unconfirmed cause into a pre-approved repair. Either path still
needs a separate explicit bounded construction grant after source/package review;
neither approval is supplied by this diagnosis report.

The failed lab, request, original guard and all original evidence stay untouched.
Reusing that initialized lab would violate fresh construction: any future approved
attempt needs an explicitly authorized fresh owned lab and distinct attempt guard,
linked to this failed sample, never deletion/rotation of the original guard or
substitution to hide failure. No normal Profile/customer/unknown Store is eligible.

Stop immediately on identity/readback/actor/phase mismatch, deadline, missing
safety/rollback proof, or any unexpected refusal. No automatic repeat, whitelist,
new request to rescue the run, full S3-01–42 or business migration follows. Even
if a candidate is generated, stop for human descriptor freeze before full S3-A.

## 9. Gates and final assessment

`migration_allowed=false`, `preparation_allowed=false`,
`Verified Quiescent=false`. A04 FAIL; B19/B22 BLOCKED; descriptor NOT GENERATED;
full S3-A NOT RUN; S3-B BLOCKED; PR A/175/ZIP not authorized. No release, merge,
Issue closure, Restore, protected data, runtime or host/automation change.

No new confirmed data-corruption P0/P1 is established. The descriptor path remains
functionally blocked; its precise native cause is still unresolved. **Likely
cause — further evidence needed** is the engineering diagnosis, not an approval
of a correction, another construction or database migration.
