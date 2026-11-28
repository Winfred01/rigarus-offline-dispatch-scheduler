# Coherent SQLite chain source fixture

Developer-only synthetic backend reproduction; no customer/default policy or
desktop chain workflow. From `src/Rigarus.Backend`:

```powershell
uv sync --locked --group bundle
uv run --locked python -m unittest discover -s tests -p test_replanning_snapshot.py -v
```

The committed fixture seeds a temporary current-schema SQLite database, A/B/C,
independent daily Crew/Project/Employee inputs, driver/Level/SYN-Q/Rig evidence,
stable staffed day records and unrelated legacy AM with the same integer ID.
Only official Stores and isolated test SQL create or fault this synthetic data;
the adapter itself uses one query-only view, never initialization or mutation.

Internal interfaces:

```python
snapshot = build_replanning_snapshot(local_path, explicit_query)
result = replan_from_snapshot(snapshot)
freshness = check_replanning_freshness(local_path, snapshot, query=current_query)
```

The query must explicitly bind the expected profile UUID and named synthetic
FS/calendar-day contract. Dependencies/locks/effort are supplied; no persisted
business policy is invented. Omit current_query only when deliberately comparing
the exact retained query; it does not observe external graph/lock edits. Current
means equal scoped observations at that read. The pure result still says Not
checked/Pending/Apply=false/Publish=false. Do not expose raw snapshots to a UI/API.

Actual A5→8 yields A Nov23–Dec2/B Dec3–4/C Dec7–8. A5→2 yields A Nov23–24/
B Nov25–26/C Nov27/30. Stored rows remain equal. Current-review edits invalidate
before a read; changes to observed SQLite sources invalidate after a coherent
re-read. Unknown read errors do not yield Current. The source path itself is
opaque-hashed, and no physical WAL hash is used for business equality.

See [full source results and limits](../../docs/acceptance/2026-11-28-issue-19-source.md).
No UI/route/migration/chain writing/Publish or #130 D10 operation is part of this
fixture. A legally usable disconnected Windows VM and customer UAT remain separate.
