# #168 — native source errors and recovery

Baseline main `0941e9da4003a4ddc4760cbacb79b18fd933b3d2`, merged177.
Design-first commit `c7066be` records the exact
[qualification plan and fault boundaries](../design/2026-12-04-issue-168-source-error.md).
This is a documentation/evidence slice: no product code, schema, policy, test
assertion, response budget or production gate changed. No product defect was
established. Owner acceptance remains PENDING and169 implementation BLOCKED.

## Native environment and source identity

Executed December4,2026,06:21:42–06:27:22 UTC in a fresh synthetic root, UUID
`0a251a82-433e-456a-bec0-9c4d5bbf75dc`. Windows11 Pro10.0.26200.9974,
WebView2 158.0.4370.45,1442×992; one physical adapter Up. This is a connected
development-host experiment, not an installed/offline VM qualification.

The existing release runtime's actual build stamp is
`d1ba42951ffcdce613b9976d586d4a1bb2cd0a23` (PR174 CI merge). Its complete src tree
`039d0aff30637b35a72cd1c8c497a327d8cc4f11` equals current main's src tree.
EXE SHA256 `e81600302e0e9a34e09fdda7d9fcb40d82a0ce6c037623304a06a67d7c1c0cf9`;
matching sidecar EXE `844fe5423387e9d70b80c5f1539871c28ec3d3d84924b4d9862af1123444efc3`.
No new installer was built or installed for this Markdown-only change. It is not
claimed that the binary was compiled at this documentation HEAD.

Only child-process smoke root and isolated WebView preferences were supplied;
inherited RIGARUS/WEBVIEW2 overrides were removed first. No daily/Apply/Restore/
Publish write-test flags were enabled. The original review window/process was
left intact. Only the owned fault/reopen app instances were normally closed.

## Faults actually executed

The official Stores seeded two employees, four Crews, one Project/two WorkItems,
FullDayDraft1/LegacyHalfDay1 and histories. Employee A has31 daily Unavailable
observations with legal1900-character CJK notes, deliberately exceeding the
desktop128KiB JSON response budget. Employee B has a small valid December4
Available observation. The domain projection really raised its existing budget
error; this was not a forged HTTP response or prewritten error in the UI.

| Case | Actual native action and result | Status |
| --- | --- | --- |
| S01 source-budget rejection | Select A's December month. Real Source Error;31 disabled Evidence unavailable date controls; no Loaded Employee1/Current success or assumed Unknown records. | PASS |
| S02 bounded range/owner isolation | Switch A to1Week: exact saved Unavailable evidence loads. Return Month: error returns. Select B: correct employee2 and December4 Available, error cleared. Return A: error, not B's evidence. Serial switches only, not a forced late-response race. | PASS |
| S03 explicit source correction | Official DailyCalendarStore exact revision/token save changes only A's synthetic notes to a short explanation and appends rev2. Single native Reload then loads A's full month, retaining Unavailable. Old rev1/1900-character notes remain in history. No UI Save. | PASS |
| S04 actual SQLite Busy | After settled reads, owned helper switches this fixture only to DELETE journal mode and holds BEGIN EXCLUSIVE with120s maximum/release marker. One Reload clears old cells, disables Reload while Loading, then produces Source Error and31disabled unavailable cells. First error observation11.2s after request; this is an upper observation bound, not an exact5s network-latency measurement. | PASS |
| S05 release and reread | Release marker ends the helper, rolls back its empty transaction and restores WAL. Helper exits0 with repaired logical snapshot unchanged. Before Reload UI still shows the error; one Reload recovers exact employee1/month/Unavailable evidence. | PASS |
| S06 reopen and preservation | Alt+F4 owned instance; reopen same profile/WebView; no repeated tour; People/select A loads saved negative month without error. Corrected full snapshot remains equal; final owned app/sidecar/WebView remainder0, original review process preserved. | PASS |

S04 is deliberately a **rollback-journal exclusive-lock** experiment. Ordinary
WAL writers generally do not block readers; this test does not claim otherwise.
No customer file, ACL, system security/network setting or protected recovery
scene was touched. The empty exclusive transaction made no data SQL writes.
Normal application WAL mode was independently checked after release/reopen.

The UI bridge uses a conservative generic non-success source message. The
underlying controlled cause is established by the fixture/budget exception or
owned lock, not inferred from that generic message. The test does not claim
HTTP Timeout, interrupted network transport, renderer tracing or exact wire
status instrumentation. Immediate UIA trees could lag screen transitions;
fresh read-only observations confirmed final state, without repeating inputs.

## Separate expected writes from UI invariance

All43tables/schema objects/sequence values use the existing logical_digest in a
pinned read-only SQLite transaction. Initial seed digest, also unchanged after
S01/S02 navigation:
`fe33a834ba5949e05000a68b0a097cefda3c6b1eb2e242f322fd7aea7c90037f`.

S03 is an intentional synthetic Store mutation, not a read-only result. A's daily
history revisions are1(length1900) and2(length55), both Unavailable; total
DailyCalendarChanges8→9. The original long history remains. Other table counts
are unchanged. No whole-database equality is claimed across this deliberate save.

Repaired baseline digest, identical after Busy,Reload,reopen and final close:
`277f5bd7364501e88f0fddd0058ea72082bd97cd6a6b8120da8acc628a6748b2`.
Every checked integrity_check=ok and foreign_key_check=0rows. Typed equal visit
IDs, history and source revisions survive. DraftVersions/RestoreVersions/
RestoreReceipts are0before/after, not evidence of nonempty recovery coverage.
Pending inventory remains empty. WAL byte hashes are not preservation evidence.

Raw fixture/lock marker/observations/snapshots remain local under the owned
`issue-168-source-error-evidence` directory; no raw files are committed.
28-observation JSONL SHA256:
`e73d96751dbf59a590f387d78371d9aa18c09067a79eec8c17198b38647bb372`.
Original DOCX/images and tool screenshots are not uploaded by this follow-up.

## Checks and remaining gates

- Existing backend daily-evidence tests: **8PASS** in1.882s, current worktree,
  owned synthetic fixtures,90s bounded host subprocess. Existing frontend
  schedule-window tests: **4PASS**,0fail/skip in129.700ms.12independent automated
  tests; six native cases are counted separately;0new product tests.
- Setup evidence retains one read-only inspection command's relative-path
  as_uri error; corrected absolute-URI query verified WAL/history. This was not
  a product failure or a successful native assertion.
- Full local runtime rebuild/locked restore/Rust/.NET/packaged sidecar repetition
  is not applicable to a Markdown-only diff; exact-head Windows CI is tracked
  separately in the PR. Old177CI246 is not reused as this head's result.
- Documentation checks PASS:181docs Markdown files decode as strict UTF8;
  640relative links resolve,0missing; git whitespace check PASS; staged privacy
  PASS for634paths. No raw evidence or privacy-allowlist change is staged.

HTTP Timeout,malformed responses,forced asynchronous races,Narrator,DPI,high
contrast,reduced motion and narrow-window failure recovery remain NOT RUN.
Qualified offline installation/upgrade/OS restart remains BLOCKED. Full L01–L25
parity,owner/customer acceptance and production readiness are not implied.
169 product/migration remains BLOCKED; no merge,Issue closure,Release,customer
data access,130D10 access or153R13/R14/R19 requalification was performed.
