# #216 P06 — regression-first validation-order repair

## Design Compliance Checklist

Current main012fda470f875fd607ab88a44176cb94bed04980; Draft217 head
e45f3132635647546cf076d2a6b138400635d199 is unmerged. Read its actual source,
11 properties, review6258743856 and Issue216 comments including the earlier
environment BLOCKED7548741320. No duplicate active task/repair branch found.
This owner's renewed implementation request authorizes ordinary code/tests;
the review explicitly asks for a separate regression-first product repair.

Read current AGENTS/DEV-DESIGN-CHECKLIST,00 project/09 delivery/10 decisions,
02 architecture/03 data/05 acceptance, PR209 foundation design, current pure
employee_foundation and existing tests. UI figures are not applicable: no UI,
API/storage/schema/scheduling rule change. Strict positive integer IDs, original
normalizer, active membership, ordered copy-union, UNIQUE50 cap and default-closed
storage flags are established contracts, not new business choices.

Root user README/design edits and frozen worktrees are untouched. Use an isolated
real Git clone, branch codex/issue-216-p06-validation from origin/main, plus a
separate read-only detached217 worktree. Both exact commits were fetched into the
new clone. Existing approved Windows Python3.13.7 Launcher/Base hashes match;
all27 applicable locked distributions match uv.lock (platform markers evaluated;
macOS/emscripten-only dependencies are not falsely required on Windows). Ruff0.15.6
is already installed. No runtime/dependency installation or lock change.

| Requirement | Existing defect / preserved behavior | Verification |
| --- | --- | --- |
| Validate every raw ID | dict.fromkeys currently hides True/1.0 behind integer1 | Actual RED on unchanged production blob492a54f1bdc36fcc489abe8b63bc5b2a4bcb9f2a |
| Reject malformed raw members | Exact-int positive_id before hashing/membership | Boolean/float/subclass/unhashable/unknown/inactive cases |
| Keep valid union | Original insertion order, idempotence and unique cap50 | Independent list oracle;49/50 accept,51 refuse; duplicate mentions >50 allowed |
| Preserve identities/revisions | Original strict preset ID/revision and errors | Boundary and failure-priority checks |
| Regression provenance | A real defect, not a guessed historical family | RED/GREEN plus rollback-mutation kill and minimized examples |

## Implementation Plan — before product edit

1. Execute only original217's explicitly reviewed pure module at exact HEAD in
   the owner-local verified environment; original11 passing does not cover P06.
2. Add a focused pure regression module. Obtain failing Boolean/int and float/int
   tests against unchanged main production source BEFORE its edit. Keep raw output
   local; publish sanitized counts/source/hash/counterexamples, not private paths.
3. Minimal apply_preset edit: validate every raw selected/preset member using the
   existing positive_id and active set before deduplication. Preserve original
   ordered union, unique count limit and preset identity/revision checks/messages.
4. Run the new pure regression/property suite with SQLite/subprocess/network/native
   audit tripwires; no full discovery/API/SQLite/Pipe/CIM/Worker suite. Execute Ruff
   check/format on modified Python files, UTF-8/diff and staged privacy checks.
5. Verify exact final commit and kill a temporary in-memory rollback mutant. Do
   not mutate frozen/main files or claim model tests qualify native behavior.
6. Publish separate Draft repair PR, no merge. Strengthen original217 tests in its
   existing branch, with explicit dependency on the repair; do not hide RED or
   mark a still-buggy exact head as merge-ready.

Independent read-only216 work also measures production/test/tool/docs inventories
and historical bug-regression coverage before any deletion candidate. No50%
claim from formatting, removing evidence/tests/locks or unproven compatibility
code. Deletion requires dependency and behavior proof; inability to prove it is
reported, never replaced by an arbitrary mass removal.

No business DML/DDL/migration, Source/Runtime rebuild, real CIM/native experiment,
customer/D10/Restore/Apply/Publish/Release, auto merge or old evidence modification.
migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.
