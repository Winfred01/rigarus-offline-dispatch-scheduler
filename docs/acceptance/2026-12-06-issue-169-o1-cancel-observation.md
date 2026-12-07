# O1 observation-only review evidence

## Scope and identities

[Formal O1/O2 approval](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7468433873)
permits this code and pure tests without another approval. Independent branch
`codex/issue-169-o1-cancel-observation`, base
`4ef376e3ad7804112836f918ec013e237e8a0c1c`; pre-code plan a6ab5e8.
See [Design-First checklist](../design/2026-12-06-issue-169-o1-cancel-observation.md).
No O2 code, merge or production gate change is included.

## Actual changes

- LabOutput records up to four separate send/close cancellation observations;
  overflow is counted. Original last cancel_result continues to be overwritten
  exactly as before.1168 is an unsuccessful API result, never a success whitelist.
- Existing WriteFile return/error, current ticket completion/error, normal output
  loop exit, joined/not-exited state and existing CloseHandle result are separate
  observations. IO/ticket/cleanup store bounded latest facts, not an unlimited log.
  BeforeCall/active never means kernel-pending. Normal loop exit is distinct from
  close's thread-is-alive observation and from successful handle release.
- No extra Cancel/WriteFile/CloseHandle, wait or native status query is introduced.
  Failed CloseHandle's cached error is observed without changing cleanup behavior.
  Existing false-close behavior, poisoned admission, errors and budgets stay intact.
- Only bounded internal primitives, no payload/paths/handle numbers/PIDs/Profile.
  No new IPC/log/file channel. Diagnostic failure cannot replace an IO exception.
- Existing full-pipe assertions get diagnostic **messages only**. Expected0/995,
  Poisoned, join,1.5s and no-retry assertions are unchanged. They were not manually
  executed; normal automatic CI may exercise them.

## Actual verification and preserved failure

| Evidence layer | Actual result |
| --- | --- |
| New test_lab_output_observation.py | **14 PASS /0 FAIL**, CPython3.13.7, fixed uv0.10.12 locked offline restore |
| Deterministic cases | First1168;0→1168; active-before-IO; completion racing cancel; actual fake WriteFile995/success; fake ticket/loop exit; unjoined close; failed release; skipped cancel; bounded/redacted/lost observation; Poisoned/no-retry; deadline refusal |
| Runtime use in tests | object.__new__, fake kernel/thread/events; no LabOutput initializer, real thread/pipe/process or SQLite connection |
| Formatting/static/privacy | Final exact results and current HEAD CI in Draft PR ledger; no lock/config changes |
| New native/packaged/GUI/build/DDL | **NOT RUN**, explicitly prohibited |
| Original CI337 | **2 PASS /1 FAIL**,1025 tests/1 failure; backend packaged steps skipped.18 old PR200 identity mocks passed. Not rerun/reclassified |

The first new-test attempt used an incorrect ValueError expectation for existing
CompatibilityError (a sqlite3.DatabaseError subtype); corrected to that exact
existing type. Unused imports/formatting were corrected. No old assertion was
weakened, no native test was repeated and these are not extra final PASS counts.

CI337 lacks per-attempt trace; actual first/later cancellation, IO final995 and
retry-denial proof remain unclassified. A passing new CI would not establish its
root cause or repair the cancellation protocol. A failing new CI should now
include separate observations without granting any new native-run authority.
Original15 core evidence files/192 package files and original guard/request/DB/
WAL/SHM remain local, with read-only hash preservation checked independently.

## Review judgment and remaining boundaries

**Ready with conditions: observation-only code for human review.** No native
cancellation qualification, actual CI337 repair or new EXE/package is claimed.
Exact source HEAD/automatic CI are in the Draft PR, separate from baseline338.
Any behavioral repair or new owned native pipe test needs separate authority.

All three global flags false; A04 FAIL, B19/B22 BLOCKED; descriptor NOT GENERATED,
S3-A NOT RUN/S3-B BLOCKED; migration/PR A/175/ZIP not authorized. No customer,
protected recovery, host/runtime/automation, schema, merge or Release action.
