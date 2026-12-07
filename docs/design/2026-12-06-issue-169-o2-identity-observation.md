# O2: first-failed identity and transaction-phase observations

## Design Compliance Checklist

[Owner7468433873](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7468433873)
explicitly approves O2 private diagnostic code and pure tests. Independent base:
main4ef376e3ad7804112836f918ec013e237e8a0c1c, human-merged199. No O1 code is
inherited. PR200 remains Draft;337 is2 PASS/1 FAIL;338 was running.

Re-read AGENTS/checklist;00/09/02/03/05/10 affected sections; S3 architecture,
descriptor report/current pins/check and original pure tests; PR200 source
findings/approval; Image.file_id and physical/path helpers. Source identities,
checkout mtimes/read UTC are in an ignored ledger. No UI change: DOCX/figures N/A.

| Requirement | Approved implementation / verification |
| --- | --- |
| Full dict identity | Keep current==original including size; unchanged handles/access/share flags and path/parent/reparse/link behavior |
| Short circuit | Preserve root→leaf all() and Container→Source→DBPath AND, no eager downstream sampling |
| First failure | Fixed role/ancestor ordinal, equality booleans, unknown/not-evaluated for unread branches; original Blocked reason |
| Phase | PreBegin/PostBegin/BaselineDigest/fixed later phase and successful-BEGIN observation; no added SQL/handle read for telemetry |
| Safe diagnostic output | Bounded sanitized error attachment/JSON only, no raw path/IDs/size/handles/Profile/session payload |

## Implementation Plan — before source changes

Modify only offline_lab_migration.py private pins/check instrumentation and error
diagnostic serialization; add S3-only pure mocks. A small private observer records
only results already evaluated by existing checks. Keep all native/DB call counts,
order, refusal codes and transaction control unchanged. Observer failures cannot
approve a condition or replace the original exception. Absent telemetry is unknown.

Phase assignment is inert metadata at existing checkpoints. BEGIN observed becomes
true only after the existing BEGIN succeeds; transaction-active uses the existing
reservation check, never an extra PRAGMA. Attach the bounded first-failure record
to the original exception; the existing CLI emits it without changing reason/gates.

Pure fake paths/kernel/connection prove full-size comparison, A/B/C failure,
ancestor ordering, exceptions, phase fields, redaction and no extra sampling. No
new native pipe/worker/DB/ConstructDescriptor, DDL, package/build or new Lab/Request.
No change to shared Image.file_id, C0/C1/S2, Schema, locks, runtime/workflows or UI.
Original evidence/guard remains. Current actual native culprit stays Unconfirmed.

Only pure tests/format/static/privacy run locally; ordinary auto CI is not native
qualification. All three global flags remain false; descriptor NOT GENERATED,
S3-A NOT RUN, S3-B BLOCKED, A04 FAIL, B19/B22 BLOCKED, PR A/175/ZIP unapproved.
Deliver an independent Draft PR for human review, without merge or Release.
