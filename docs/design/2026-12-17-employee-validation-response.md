# Employee validation responses (#234)

## Design compliance checklist

Baseline `41b20a5b45560c2b4e191248629e00f583e71100`, the merge of #233.
[#234](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/234)
tracks a separate API response defect. The [Unicode domain correction](2026-12-17-employee-unicode.md)
rejects malformed text. The locked FastAPI/Pydantic stack can reject it earlier,
then fail while serializing the validation error containing the original input.

AGENTS.md, the design checklist, project plan, delivery playbook, architecture,
data model, acceptance and decision register were read again on 2026-12-17 UTC.
Their revisions and checkout times are recorded in the
[preceding design](2026-12-17-employee-unicode.md). The affected implementation
is `roster_api.py` at the #233 merge. No UI layout is changed.

| Requirement | Current behavior | Correction | Acceptance |
| --- | --- | --- | --- |
| Invalid employee text | Preview can return 500 while encoding an error | Guard employee request-validation responses | Escaped lone surrogates return 422 with no invalid input echoed |
| Ordinary validation | FastAPI supplies field details | Preserve its normal response format | An ordinary invalid field still returns 422 details |
| Valid Unicode | Supplementary characters are supported | Preserve normal preview | Valid text reaches the read-only preview |

## Implementation plan

Use the existing FastAPI route handler and response encoder. Restrict the guard
to employee routes. If the standard validation response cannot encode as UTF-8,
return a fixed safe 422. Do not change the domain, schema, UI, migration,
permissions or other routers. Test through an in-process ASGI client with all
storage calls mocked or refused. No native application or network is needed.

## Verification

The locked FastAPI stack reproduced four 500 subcases before the guard. All
three API tests now pass, including normal errors and valid supplementary text.
Three Unicode property tests and 47 related employee tests also pass. Ruff and
format checks pass. Native acceptance, database tests and Windows CI are NOT RUN.
The S3 and PR A gates remain closed. ZIP remains paused.
