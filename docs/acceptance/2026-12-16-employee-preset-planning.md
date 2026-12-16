# Employee skill preset planning verification

## Scope

Baseline `c8471aa80621167e83d24fa0cd4980b2b2bd15a6`. See the
[design checklist and plan](../design/2026-12-16-employee-preset-planning.md).
This change prepares a pure, immutable preset change. It does not expose a
save endpoint or enable a database upgrade.

## Results

| Check | Result | Evidence |
| --- | --- | --- |
| New test before implementation | Expected development failure | Import failed because `prepare_skill_preset` did not exist. This was a missing feature, not a demonstrated failure in the existing application. |
| New pure planning tests | PASS, 8 | `python -B -m unittest discover -s tests -p test_skill_preset_planning.py` |
| Existing preset validation | PASS, 15 | `python -B -m unittest discover -s tests -p test_employee_preset_validation.py` |
| Existing employee properties | PASS, 14 | `python -B -m unittest discover -s tests -p test_employee_foundation_properties.py` |
| Git whitespace | PASS | `git diff --cached --check` |
| UTF-8, Python AST and local links | PASS | Strict decoding and parsing of the changed files, with local document targets checked. |
| Staged privacy scan | PASS, 822 paths | `scripts/Test-RepositoryPrivacy.ps1` |
| Ruff | PASS | Ruff 0.15.6 from the lockfile, installed in the isolated project environment with its locked Windows wheel hash. `ruff check` and `ruff format --check` passed for both changed Python files. |
| Windows CI | NOT RUN | The commit skips CI because the current pull request workflow also builds and uploads an offline installer acceptance kit. |
| Storage, native UI, packaged application and customer acceptance | NOT RUN | Outside this pure domain slice. |

The new tests cover name normalization and collisions, invalid names, stale
revisions, invalid or inactive members, the 50-member boundary, malformed
catalogues and preservation of prior employee selections. A future storage
transaction must recheck the revision and name uniqueness before writing.

No schema, backup, migration, runtime permission, UI, API or workflow changes
were made. `migration_allowed=false`, `preparation_allowed=false`, and
`Verified Quiescent=false` remain in effect. Saved presets and unassigned
employee persistence remain unavailable until the approved storage work is
qualified. No customer data or production operations were used.
