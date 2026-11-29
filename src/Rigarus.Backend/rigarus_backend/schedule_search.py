"""Bounded active saved-record metadata search. Never a dispatch validation."""

import json
import sqlite3
from contextlib import closing
from time import monotonic
from uuid import UUID

from fastapi import APIRouter, HTTPException

from .assignments import local_date
from .recommendation_adapter import _read_schema, SnapshotReadError
from .day_recommendation_adapter import ReadBudget
from .storage import connect

FORMAT = "rigarus-schedule-search-v1"
LIMIT = 1_048_576
MAX_RESULTS = 200
FIELDS = (
    "record_kind",
    "id",
    "revision",
    "work_item_id",
    "project_id",
    "crew_id",
    "crew_name",
    "local_date",
    "slot",
    "job_number",
    "site_id",
    "site_name",
    "work_type",
    "notes",
)


def search_schedules(path, term=""):
    if not isinstance(term, str) or len(term) > 160 or "\0" in term:
        raise ValueError("Search supports at most160 characters and no NUL.")
    term = term.strip()
    deadline = monotonic() + 10
    with closing(connect(path, read_only=True)) as c, c:
        c.set_progress_handler(lambda: int(monotonic() >= deadline), 1000)
        c.execute("BEGIN")
        _read_schema(ReadBudget(c))
        row = c.execute(
            "SELECT ProfileId FROM DayEditorWorkspace WHERE Id=1"
        ).fetchone()
        if not row or str(UUID(row[0])) != row[0]:
            raise ValueError("Search profile identity is invalid.")
        identity = row[0]
        needle = term.casefold()
        c.create_function("search_match", 1, lambda text: needle in text.casefold())
        queries = []
        for kind, table, slot in (
            ("FullDayDraft", "DayDraftAssignments", "NULL"),
            ("LegacyHalfDay", "DraftAssignments", "a.Slot"),
        ):
            queries.append(f"""SELECT '{kind}' AS record_kind,a.Id,a.Revision,
                a.WorkItemId,w.ProjectId,a.CrewId,c.Name,a.LocalDate,{slot} AS slot,
                p.JobNumber,p.SiteId,p.SiteName,w.Type,a.Notes
                FROM {table} a LEFT JOIN WorkItems w ON w.Id=a.WorkItemId
                LEFT JOIN Projects p ON p.Id=w.ProjectId
                LEFT JOIN Crews c ON c.Id=a.CrewId WHERE a.Status='Draft'""")
        query = " UNION ALL ".join(queries)
        rows = c.execute(
            f"""SELECT * FROM ({query}) WHERE search_match(
                record_kind || ' #' || Id || ' ' || COALESCE(JobNumber,'') || ' ' ||
                COALESCE(SiteId,'') || ' ' || COALESCE(SiteName,'') || ' ' ||
                COALESCE(Name,'') || ' ' || LocalDate || ' ' || COALESCE(slot,'Full Day') ||
                ' ' || COALESCE(Type,'') || ' ' || Notes || ' WorkItem #' || WorkItemId)
                ORDER BY LocalDate,record_kind,Id LIMIT ?""",
            (MAX_RESULTS + 1,),
        ).fetchall()
        records = []
        for values in rows[:MAX_RESULTS]:
            item = dict(zip(FIELDS, values))
            for field in ("id", "revision", "work_item_id", "project_id", "crew_id"):
                if type(item[field]) is not int or not 0 < item[field] <= 2**53 - 1:
                    raise ValueError("Saved search identity is incomplete.")
            local_date(item["local_date"])
            for field in (
                "crew_name",
                "job_number",
                "site_id",
                "site_name",
                "work_type",
                "notes",
            ):
                if (
                    not isinstance(item[field], str)
                    or len(item[field]) > 2000
                    or "\0" in item[field]
                ):
                    raise ValueError("Saved search metadata is incomplete.")
            if (item["record_kind"] == "FullDayDraft" and item["slot"] is not None) or (
                item["record_kind"] == "LegacyHalfDay"
                and item["slot"] not in ("AM", "PM")
            ):
                raise ValueError("Saved search slot does not match its record type.")
            records.append(item)
        result = dict(
            format=FORMAT,
            database_identity=identity,
            term=term,
            records=records,
            has_more=len(rows) > MAX_RESULTS,
            readonly=True,
            validation_status="Pending",
            applyable=False,
            publishable=False,
        )
        if (
            monotonic() >= deadline
            or len(json.dumps(result, ensure_ascii=False).encode()) > LIMIT
        ):
            raise ValueError("Search read budget exceeded. Refine the query.")
        return result


def schedule_search_router(path):
    router = APIRouter()

    @router.get("/schedule-search")
    def search(term: str = ""):
        if len(term) > 160 or "\0" in term:
            raise HTTPException(
                422, "Use a query of at most160 characters without NUL."
            )
        try:
            return search_schedules(path, term)
        except (sqlite3.Error, SnapshotReadError, OSError, ValueError, TypeError):
            raise HTTPException(
                503,
                "Unable to read saved schedules. Reload or refine search; no empty or complete result was assumed.",
            ) from None

    return router
