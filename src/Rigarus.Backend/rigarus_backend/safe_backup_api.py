"""Fixed controlled-profile backup routes, never restore or arbitrary path I/O."""

import sqlite3
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import field_validator

from .backup_format import Exact, uuid
from .safe_backup import BackupError
from .storage import UnsupportedDatabaseError


class Identity(Exact):
    profile_id: str

    @field_validator("profile_id")
    @classmethod
    def valid(cls, v):
        return uuid(v)


class Start(Identity):
    request_id: str
    kind: Literal["Create", "Verify"]
    backup_id: str | None = None

    @field_validator("request_id", "backup_id")
    @classmethod
    def valid_id(cls, v):
        return uuid(v) if v is not None else v


def backup_router(manager):
    router = APIRouter(prefix="/backups")

    def invoke(call):
        try:
            return call()
        except UnsupportedDatabaseError as e:
            raise HTTPException(409, "UNSUPPORTED_SCHEMA") from e
        except LookupError as e:
            raise HTTPException(404, "BACKUP_JOB_NOT_FOUND") from e
        except (BackupError, ValueError) as e:
            code = str(e)
            safe = {
                "PATH_UNSAFE",
                "PROFILE_CHANGED",
                "SYNTHETIC_BACKUP_CREATION_CLOSED",
                "BACKUP_BUSY",
                "REQUEST_ID_REUSED",
                "CATALOG_LIMIT",
                "ARCHIVE_LIMIT",
                "INVALID_IDENTITY",
            }
            raise HTTPException(
                409, code if code in safe else "BACKUP_VALIDATION_FAILED"
            ) from e
        except (OSError, sqlite3.Error) as e:
            raise HTTPException(503, "BACKUP_STORAGE_UNAVAILABLE") from e

    @router.get("")
    def context():
        return invoke(manager.context)

    @router.get("/{identifier}/inspect")
    def inspect(identifier: str, profile_id: str):
        return invoke(lambda: manager.inspect(uuid(identifier), uuid(profile_id)))

    @router.post("/jobs")
    def start(request: Start):
        if (request.kind == "Create" and request.backup_id is not None) or (
            request.kind == "Verify" and request.backup_id is None
        ):
            raise HTTPException(422, "INVALID_OPERATION")
        return invoke(
            lambda: manager.start(
                request.request_id, request.kind, request.backup_id, request.profile_id
            )
        )

    @router.get("/jobs/{identifier}")
    def status(identifier: str, profile_id: str):
        return invoke(lambda: manager.status(uuid(identifier), uuid(profile_id)))

    @router.post("/jobs/{identifier}/cancel")
    def cancel(identifier: str, request: Identity):
        return invoke(
            lambda: manager.status(uuid(identifier), request.profile_id, cancel=True)
        )

    return router
