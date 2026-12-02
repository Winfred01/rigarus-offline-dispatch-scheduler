"""Bounded desktop projection of existing daily resolution. No writes/tokens."""

import json
from contextlib import closing
from time import monotonic
from uuid import UUID

from .availability import range_dates
from .daily_calendar_store import snapshot, DailySourceError
from .storage import connect

FORMAT = "rigarus-daily-evidence-desktop-v1"
LIMIT = 131072


def _profile(c):
    row = c.execute("SELECT ProfileId FROM DayEditorWorkspace WHERE Id=1").fetchone()
    if row is None or str(UUID(row[0])) != row[0]:
        raise DailySourceError("Daily evidence profile identity needs review.")
    return row[0]


def _flags():
    return dict(
        readonly=True, validation_status="Pending", applyable=False, publishable=False
    )


def read_profile(path):
    with closing(connect(path, read_only=True)) as c, c:
        c.execute("BEGIN")
        return dict(format=FORMAT, database_identity=_profile(c), **_flags())


def read_desktop(path, scope, entity_id, start, end, *, monthly=False):
    dates = range_dates(start, end)
    if monthly:
        if scope != "Employee" or len(dates) > 31 or start[:7] != end[:7]:
            raise ValueError("Choose employee dates within one calendar month.")
    elif len(dates) > 7:
        raise ValueError("Choose at most seven ordered local dates.")
    deadline = monotonic() + 10
    with closing(connect(path, read_only=True)) as c, c:
        c.set_progress_handler(lambda: int(monotonic() >= deadline), 1000)
        c.execute("BEGIN")
        identity = _profile(c)
        value = snapshot(c, scope, entity_id, start, end)
        entries = []
        for entry in value["entries"]:
            change = entry["change_id"]
            revision = None
            if change is not None:
                row = c.execute(
                    "SELECT Revision FROM DailyCalendarChanges WHERE Id=?", (change,)
                ).fetchone()
                if row is None:
                    raise DailySourceError("Daily event provenance is incomplete.")
                revision = row[0]
            halves = {}
            for slot in ("AM", "PM"):
                raw = next(
                    (
                        h
                        for h in value["legacy_source"]["entries"]
                        if h["local_date"] == entry["local_date"] and h["slot"] == slot
                    ),
                    None,
                )
                native = None
                if raw:
                    table = (
                        "EmployeeAvailabilityChanges"
                        if scope == "Employee"
                        else "WorkingCalendarChanges"
                    )
                    row = c.execute(
                        f"SELECT Revision FROM {table} WHERE Id=?", (raw["change_id"],)
                    ).fetchone()
                    if row is None:
                        raise DailySourceError("Legacy event provenance is incomplete.")
                    native = row[0]
                halves[slot] = dict(
                    state=raw["state"] if raw else "Unknown",
                    change_id=raw["change_id"] if raw else None,
                    revision=native,
                )
            entries.append(
                dict(
                    local_date=entry["local_date"],
                    state=entry["state"],
                    recorded_state=entry["recorded_state"],
                    review_status=entry["review_status"],
                    needs_review=entry["needs_review"],
                    known_blocked=entry["known_blocked"],
                    legacy_reviewed=entry["legacy_reviewed"],
                    change_id=change,
                    revision=revision,
                    notes=entry["notes"],
                    source="DailyEvidence" if change is not None else "NoDailyEvidence",
                    legacy_am=halves["AM"],
                    legacy_pm=halves["PM"],
                )
            )
        if monotonic() >= deadline:
            raise DailySourceError("Daily evidence read budget exceeded.")
        result = dict(
            format=FORMAT,
            database_identity=identity,
            scope=scope,
            entity_id=entity_id,
            start_date=start,
            end_date=end,
            revision=value["revision"],
            legacy_revision=value["legacy_revision"],
            entries=entries,
            **_flags(),
        )
        if len(json.dumps(result, ensure_ascii=False).encode("utf-8")) > LIMIT:
            raise DailySourceError("Daily evidence response budget exceeded.")
        return result
