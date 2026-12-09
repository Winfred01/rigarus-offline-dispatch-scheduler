# Issue #216 — first pure property-regression slice (Design-First)

## Sources and current baseline actually inspected
- Root `AGENTS.md`, `docs/DEV-DESIGN-CHECKLIST.md`, `docs/00-PROJECT-PLAN.md`, `docs/09-DELIVERY-PLAYBOOK.md`, `docs/02-ARCHITECTURE.md`, `docs/03-DATA-MODEL.md`, `docs/05-DEMO-ACCEPTANCE.md`, `docs/10-CLIENT-DECISIONS.md`, current employee foundation production code and its existing foundation tests, `.github/workflows/ci.yml`.
- Issue #216 captures the owner-requested target and complete tracked Git tree. Source commit pinned for this slice: `012fda470f875fd607ab88a44176cb94bed04980`. Repository public. Current source checkout time and original UI DOCX not inspected: irrelevant to this *test-only* change, not falsely claimed as verified.
- Existing open Draft PR #215 is unrelated and must not be updated or merged by this slice.
- Relevant owner/issue: #169, PR #209 (employee foundation). Schema21 and all migration flags remain unchanged. This pilot concerns only already-merged pure employee input normalization and validation, **not an upgrade permission**.

## Design compliance mapping

| Requirement | Actual existing behavior | Narrow test-only change | Acceptance |
| --- | --- | --- | --- |
| NFC/casefold canonical tag key | `employee_foundation.skill_name` | seeded strings; output canonical and idempotent | 256 deterministic seeds and boundary cases |
| Duplicate normalized tags | `prepare_skills` rejects key collision | case variants and padded names | no duplicate new tags |
| Active/inactive catalog protection | `prepare_skills` checks active and reuses existing keys | vary tag identities and cases | active reuse; inactive refusal |
| Preset copy union and limits | `apply_preset` uses ordered union and checks membership | generated active selections & preset membership | ordered, idempotent, invalid membership refused |
| Employee number formatting | `employee_number` is optional text, no numeric conversion | padded zero-prefix and internal spaces | identity preserved |
| Search ordering and cap | `search_skills` filters active and caps100 | seeded catalogue ordering / case | active prefix preserved |
| Unsafe input & capability gates | `clean_text`, `foundation_status` | varying controls/BIDI and gate fields | reject unsafe input; never enable persistence |

## Implementation plan
- Add **one** `src/Rigarus.Backend/tests/test_employee_foundation_properties.py` unittest module. No change to `employee_foundation.py`, schema, migration, Tauri, Rust, .NET, sidecar, dependency lock, CI or runtime.
- Use **Python standard-library reproducible generated-input property checks** with 256 fixed seeds per relevant invariant and explicit `subTest(seed=...)` values. This is a bounded property-regression **pilot**, not Hypothesis shrinking or exhaustive proof. Any later dev-only PBT dependency requires separate locked dependency/CI review.
- Do not use SQLite, HTTP, subprocess/Worker, native process, customer data, or GitHub Actions with prohibited DB/Pipe suites during this slice. This test file imports only production *pure* `rigarus_backend.employee_foundation`.
- The property checks make falsifiable statements about these pure functions only. They do **not** qualify #169 S3, new nullable storage, SQL persistence, historical migration, Native Worker, a Windows installer, or end-user acceptance.
- This slice intentionally deletes **zero** production files. Issue #216 requires a comprehensive bugfix→property ledger and dependency analysis before any reduction. Do not remove old WPF compatibility code, old test fixtures, receipts, UI images or `docs/acceptance` merely to hit a 50% file-size target.

## Verification and status
- Isolated Python seed pilot: 11 generated-input test methods PASS in an ephemeral local Python sandbox against a **manually transcribed equivalent copy** of the reviewed pure function source. This is *not* a byte-identical repository checkout and NOT a Windows/CI regression qualification.
- Actual repository Python3.13, Ruff, full unittest discovery, GitHub CI, native Windows/offline, packaged Sidecar and migration: **NOT RUN** in this authoring environment; Codex/human must run safe isolated checks on exact PR HEAD and report truthfully.
- Gate: separate Draft PR, no auto merge, release or schema change. After the real exact-head pure tests pass and a property/bug history matrix is populated, review deletions as separately scoped PRs. If a property finds a pre-existing defect, report FAIL and preserve existing runtime rather than changing behavior under a deletion approval.

## Bug-history accounting
Initial labels: `BUG-209-NORMALIZE`, `-DUPLICATE`, `-REUSE`, `-INACTIVE`, `-PRESET`, `-PRESET-GATE`, `-LIMIT`, `-NUMBER`, `-SEARCH`, `-INPUT`; `BUG-169-GATE` is a property of default-closed preview status. These are regression family IDs, **not proof of distinct historical defects**. Issue #216 requires a separate exhaustive historical PR/issue ledger with exact originating commits/receipts before claiming every bug is covered.

### Preserved safety
`migration_allowed=false`; `preparation_allowed=false`; `Verified Quiescent=false`. Descriptor NOT GENERATED; S3-A NOT RUN. No customer or real database touches.

## Review follow-up: independent oracles and exact-source verification

Review 6258743856 found P06. Separate Draft PR 218 contains the RED-first minimal
product repair. This test-only PR is stacked on its branch; neither is merged.
The original 11 tests have now passed on exact head e45f313 in the real locked
Windows Python 3.13.7 environment. This supplements, and does not rewrite, the
earlier semantic-copy result. The original suite did not detect P06.

Before editing tests, the bounded plan is: independent expected display/key
vectors, Unicode normalization equivalences and deliberate non-equivalences;
list-based first-occurrence union oracle (not the production dict algorithm),
input/preset value and identity snapshots; raw bool/float aliases; explicit
49/50/51 selection boundaries; mixed active/inactive/matching/nonmatching search
with 99/100/101/150 active matches; exhaustive approved BIDI and Cc characters.
Use only actual pure source, seed-reproducible stdlib tests and no new dependency.

Also measure tracked production lines, AST statements and import dependencies
separately from tests, docs, locks and bytes. Survey all merged PRs for a defect
ledger; mark unreviewed defects explicitly instead of treating family labels as
historical proof. No deletion is authorized by a measured percentage alone.
