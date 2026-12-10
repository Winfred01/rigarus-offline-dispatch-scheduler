# Issue 169: bounded Approval HTTP diagnostics

## Design-first scope
Initial implementation base: main 698d8c5cf86508dda7b56e0d995dcdf0cef5eb68. The previously reviewed
Collector blob 5c8dc8153050abddca29e1ad32cbb978fdfca497 is an identity pin for
the consumed request only. This change creates a new Collector identity; the
old one-shot grant cannot authorize the changed bytes. This slice does not
create or prepare .local/cim-onequery-v1.

Only GitHub approval GET failure observability changes. HTTP method, endpoints,
headers, five-second timeout, error policy, approval validation, latest-comment
check, source checks and all fail-closed gates stay fixed. No token, retry,
alternate API, proxy, TLS, CIM, Worker, SQLite or migration behavior is added.

## Diagnostic contract
ApprovalPhase is Initial or Revalidate. HttpRequestStage is one of:
- OwnerCommentGet
- IssueCommentsPageGet

The phase differentiates the first grant read from the pre-query revalidation;
the page index is a bounded integer 1..5 and is NotObserved for the owner
comment GET. EvidenceStatus has an explicit threshold. `Observed` requires a
readable exception
type and HResult plus at least one HTTP-specific signal (status code or a
defined HttpRequestError). Any readable safe fields short of that threshold
produce `PartiallyObserved`. No readable failure detail produces
`NotObserved`. Any failed safe-property read takes precedence as `Unreadable`.
Stage, phase, page and elapsed time are context, not failure evidence. Status
can only be an integer 100..599. HttpRequestError is emitted only for the exact
runtime type `System.Net.Http.HttpRequestError` and a value accepted by
`Enum.IsDefined`; arbitrary enums, undefined values, or unsupported runtime
types produce `NotObserved`.
Exception and inner-exception types are bounded CLR type names, HResults are
signed 32-bit values, and elapsed milliseconds are nonnegative and capped at
60000. No exception message, response body, headers, URL, token, credential,
process information or filesystem path is recorded.

One record is at most 11 scalar fields, depth 1, with fixed enum-like strings
and a total serialized cap of 2048 UTF-8 bytes. Extraction is best-effort and
must never replace the original failure or change Blocked/Incomplete behavior.

## Flow
The concrete GET helper starts a stopwatch, uses only the existing Fetch
scriptblock, and records diagnostics if that call or its safe response-status
inspection fails. The approval reader supplies a fixed stage and phase for each
request. The core copies the most recent bounded diagnostic into its result
only on failure. A new core run starts with NotObserved to prevent reuse of
stale diagnostics. Diagnostics do not change request count or order.

## Test plan (pure Mock)
Before production edits, add pure tests for owner-comment GET, list GET and
pagination failures; status 401/403/404/429/500; statusless HttpRequestException;
timeout, DNS/socket, TLS and connect failures; unreadable nested property;
redaction of sensitive strings; and Blocked/query/reservation non-effects for
initial and revalidation failures. Retain all existing 103 authorization/resource
regressions. All network adapters are memory-only; none is a Windows network
diagnosis.

## Later authorization separation
The next real diagnostic attempt requires a new, independently signed #169
Owner grant, not the consumed 7576457508 grant. A future request must bind the
new Collector commit and SHA256, SafeEvidence SHA, exact GET URL forms (single
comment plus issue comment pages 1..5), maximum request count 6 for Initial or
Revalidate, timeout 5 seconds, no CIM query/Worker/SQLite/Construct, exact
Windows execution context and a fresh evidence destination. It must list
allowed evidence fields from this contract and give an explicit UTC validity
window. No such execution grant is issued by this change.

migration_allowed=false
preparation_allowed=false
Verified Quiescent=false
Descriptor NOT GENERATED
S3-A NOT RUN

## PR #221 review correction (post-merge)
PR #221 merged into `main` before this review correction could be applied. The
current follow-up is based on `main` `5c0e8016099167064025831dc6ffd9b68e194ba7`;
it updates this design and the acceptance report together with the three
bounded fixes below.

- EvidenceStatus follows the explicit rule above. Extraction exceptions never
  replace the primary HTTP failure; a read failure sets `Unreadable`.
- Serialization first validates and normalizes only the fixed scalar schema.
  At more than 2048 UTF-8 bytes, invalid schema, serialization failure, or
  size-check failure, return a constant fallback object containing only
  `NotObserved` fields and `EvidenceStatus=Unreadable`. Never return the
  candidate object after an error.
- HttpRequestError uses a runtime-safe exact type lookup and requires a defined
  value; unavailable runtime support or other Enum values remain
  `NotObserved`.

The change does not alter GET behavior, timeout, approval identity checks,
LatestId comparison, or any fail-closed gate.