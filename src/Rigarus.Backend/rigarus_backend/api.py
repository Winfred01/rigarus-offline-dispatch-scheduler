import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from starlette.responses import JSONResponse
from pydantic import BaseModel

from .domain import DemoProject
from .day_draft_api import day_draft_router
from .day_editor_api import day_editor_router
from .day_recommendation_api import day_recommendation_router
from .impact_preview_api import impact_router
from .replanning_api import replanning_router
from .draft_apply_api import draft_apply_router
from .draft_restore_api import draft_restore_router
from .schedule_workbench import workbench_router
from .schedule_search import schedule_search_router
from .daily_calendar_api import daily_calendar_router
from .assignment_api import assignment_router
from .availability_api import availability_router
from .working_calendar_api import working_calendar_router
from .foreman_api import foreman_router
from .bulk_project_api import bulk_project_router
from .import_preview_api import import_preview_router
from .project_api import project_router
from .rig_api import rig_router
from .roster_api import crew_router, employee_router
from .storage import DemoStore, UnsupportedDatabaseError, initialize_database
from .safe_backup import BackupManager
from .safe_backup_api import backup_router


class DemoNote(BaseModel):
    note: str


def create_app(
    database_path: Path,
    *,
    database_initialized: bool = False,
    enable_day_draft_writes: bool = False,
    enable_daily_calendar_writes: bool = False,
    enable_day_editor_test_writes: bool = False,
    enable_draft_transaction_test_writes: bool = False,
    enable_draft_restore_test_writes: bool = False,
    draft_restore_test_root: Path | None = None,
    enable_safe_backup_test: bool = False,
    safe_backup_test_root: Path | None = None,
    day_create_prototype: tuple[Path, str] | None = None,
) -> FastAPI:
    store = DemoStore(database_path)
    backups = BackupManager(
        database_path,
        enable_test=enable_safe_backup_test,
        test_root=safe_backup_test_root,
    )

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        if not database_initialized:
            initialize_database(database_path)
        try:
            yield
        finally:
            backups.close()

    app = FastAPI(lifespan=lifespan, openapi_url=None)
    app.state.backups = backups
    app.state.c2b_posts = 0

    if day_create_prototype is not None:

        @app.middleware("http")
        async def c2b_wire_counter(request, call_next):
            # Test-only wire observation, not a receipt or a database mutation.
            if request.method == "POST" and request.url.path == "/day-editor/submit":
                app.state.c2b_posts += 1
            return await call_next(request)

    @app.middleware("http")
    async def backup_boundary(request, call_next):
        is_backup = request.url.path == "/backups" or request.url.path.startswith(
            "/backups/"
        )
        if is_backup and request.method == "POST":
            length = request.headers.get("content-length", "")
            if (
                not length.isascii()
                or not length.isdigit()
                or int(length) > 2048
                or "transfer-encoding" in request.headers
            ):
                return JSONResponse({"detail": "BACKUP_REQUEST_LIMIT"}, status_code=413)
        if (
            not is_backup
            and request.method not in ("GET", "HEAD", "OPTIONS")
            and backups.capturing
        ):
            return JSONResponse(
                {"detail": "BACKUP_MAINTENANCE_ACTIVE"}, status_code=423
            )
        return await call_next(request)

    app.include_router(backup_router(backups))
    app.include_router(project_router(database_path))
    app.include_router(assignment_router(database_path))
    app.include_router(day_recommendation_router(database_path))
    app.include_router(impact_router(database_path))
    app.include_router(replanning_router(database_path))
    app.include_router(
        draft_apply_router(
            database_path, enable_test_writes=enable_draft_transaction_test_writes
        )
    )
    app.include_router(workbench_router(database_path))
    app.include_router(
        draft_restore_router(
            database_path,
            enable_test_writes=enable_draft_restore_test_writes,
            test_root=draft_restore_test_root,
        )
    )
    app.include_router(
        day_editor_router(
            database_path,
            enable_test_writes=enable_day_editor_test_writes,
            prototype=day_create_prototype,
        )
    )
    app.include_router(
        day_draft_router(database_path, enable_writes=enable_day_draft_writes)
    )
    app.include_router(schedule_search_router(database_path))
    app.include_router(availability_router(database_path))
    app.include_router(
        daily_calendar_router(database_path, enable_writes=enable_daily_calendar_writes)
    )
    app.include_router(working_calendar_router(database_path))
    app.include_router(crew_router(database_path))
    app.include_router(employee_router(database_path))
    app.include_router(foreman_router(database_path))
    app.include_router(rig_router(database_path))
    app.include_router(import_preview_router(database_path))
    app.include_router(bulk_project_router(database_path))

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ready"}

    @app.get("/demo")
    def read_demo() -> DemoProject:
        try:
            return store.read()
        except (sqlite3.Error, UnsupportedDatabaseError) as error:
            raise HTTPException(
                503, "Unable to read the local demo project."
            ) from error

    @app.put("/demo/note")
    def save_note(request: DemoNote) -> DemoProject:
        try:
            return store.save_note(request.note)
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        except (sqlite3.Error, UnsupportedDatabaseError) as error:
            raise HTTPException(503, "Unable to save the local demo note.") from error

    return app
