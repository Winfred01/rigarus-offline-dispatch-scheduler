# Pure synthetic A→B→C replanning examples

This is a developer test fixture, not a customer workweek/resource policy.
No SQLite, HTTP or desktop writer is involved. See the
[verified dates and scope](../../docs/acceptance/2026-11-28-issue-19-core.md).

From `src/Rigarus.Backend`, restore the existing locked environment, then run:

```powershell
uv sync --locked --group bundle
uv run --locked python -m unittest discover -s tests -p test_replanning.py -v
```

To inspect the actual immutable plans using the committed synthetic fixture:

```python
import sys
sys.path.insert(0, "tests")
from test_replanning import fixture
from rigarus_backend.replanning import replan

for desired_days in (8, 2):
    request = fixture(desired_days)
    result = replan(request)
    print(result.status, result.freshness, result.applyable, result.publishable)
    for option in result.options:
        for plan in option.plans:
            print(plan.work_item_id, plan.previous_confirmed_remaining_days,
                  plan.confirmed_remaining_days, plan.start_date,
                  plan.finish_date, plan.dependency_reasons)
```

The explicit contract is `rigarus-synthetic-fs-calendar-days-v1`. Lag0 means the
next calendar date after the predecessor's last proposed work date is the floor;
the successor's own supplied calendar still applies. `previous_remaining` is
independent confirmation, never computed from old Draft rows. `traversal_order`
is explicit input for otherwise unordered siblings, not an inferred priority.
An incomplete declared graph/resource scope or unknown lock observation cannot
produce a complete purported-safe chain. No selected result writes anything.
All results retain Pending/Apply=false/Publish=false and Not checked freshness.
