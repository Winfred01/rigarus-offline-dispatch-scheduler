"""Strict bounded backup v1 metadata; verification is not restoration."""

import hashlib
import json
import re
import sqlite3
import struct
import zipfile
from datetime import datetime, timezone
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    field_validator,
)

from .day_backup import logical_digest
from .schema_registry import SCHEMA21, backup_schema, validate as validate_schema

DB_LIMIT = 256 * 1024 * 1024
ARCHIVE_LIMIT = DB_LIMIT + 128 * 1024
MANIFEST_LIMIT = 65536
CHUNK = 65536
COMPATIBILITY = "Verification only. Whole-database restore is not implemented or authorized by this package."
Hex = Annotated[str, Field(strict=True, pattern=r"^[a-f0-9]{64}$")]
Commit = Annotated[str, Field(strict=True, pattern=r"^[a-f0-9]{40}$")]


def uuid(value):
    if not isinstance(value, str) or str(UUID(value)) != value:
        raise ValueError("INVALID_IDENTITY")
    return value


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Exact(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Coverage(Exact):
    database: Literal["Included"] = "Included"
    attachments: Literal["NotImplemented"] = "NotImplemented"
    recovery_files: Literal["ExcludedUnapproved"] = "ExcludedUnapproved"
    disaster_recovery_complete: StrictBool = False

    @field_validator("disaster_recovery_complete")
    @classmethod
    def not_complete(cls, v):
        if v:
            raise ValueError("Not a disaster recovery package.")
        return v


class Database(Exact):
    schema_version: Literal[21]
    migration_ids: list[Annotated[str, Field(max_length=100)]] = Field(
        min_length=21, max_length=21
    )
    profile_id: str
    schema_sha256: Hex
    logical_sha256: Hex

    @field_validator("profile_id")
    @classmethod
    def identity(cls, v):
        return uuid(v)

    @field_validator("migration_ids")
    @classmethod
    def migrations(cls, v):
        if tuple(v) != SCHEMA21.migrations:
            raise ValueError("UNSUPPORTED_SCHEMA")
        return v


class Member(Exact):
    path: Literal["data/rigarus.db"]
    size: Annotated[StrictInt, Field(gt=0, le=DB_LIMIT)]
    sha256: Hex


class Manifest(Exact):
    backup_format: Literal["rigarus-sqlite-backup-v1"]
    backup_id: str
    created_utc: str
    application_version: Literal["0.1.0"]
    build_commit: Commit
    database: Database
    coverage: Coverage
    encryption: Literal["NoneSyntheticOnly"]
    members: list[Member] = Field(min_length=1, max_length=1)
    restore_compatibility: Literal[COMPATIBILITY]

    @field_validator("coverage", mode="before")
    @classmethod
    def complete_coverage(cls, v):
        if isinstance(v, Coverage):
            return v
        if not isinstance(v, dict) or set(v) != set(Coverage.model_fields):
            raise ValueError("INCOMPLETE_COVERAGE")
        return v

    @field_validator("backup_id")
    @classmethod
    def identity(cls, v):
        return uuid(v)

    @field_validator("created_utc")
    @classmethod
    def timestamp(cls, v):
        if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", v):
            raise ValueError("INVALID_TIMESTAMP")
        datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ")
        return v


def unique_object(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("DUPLICATE_MANIFEST_KEY")
        result[k] = v
    return result


def schema_digest(c):
    rows = c.execute(
        "SELECT type,name,tbl_name,sql FROM sqlite_schema ORDER BY type,name"
    ).fetchall()
    return hashlib.sha256(repr(rows).encode()).hexdigest()


def database_metadata(c, *, deadline, check):
    schema, identity = validate_schema(c)
    if (
        c.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
        or c.execute("PRAGMA foreign_key_check").fetchone()
    ):
        raise ValueError("DATABASE_INVALID")
    return Database(
        schema_version=21,
        migration_ids=list(schema.migrations),
        profile_id=identity,
        schema_sha256=schema_digest(c),
        logical_sha256=logical_digest(c, deadline=deadline, check=check),
    )


def read_metadata(stream, *, expected_id, expected_profile):
    stream.seek(0, 2)
    size = stream.tell()
    if size < 22 or size > ARCHIVE_LIMIT:
        raise ValueError("ARCHIVE_LIMIT")
    stream.seek(-22, 2)
    sig, disk, cd_disk, entries_disk, entries, cd_size, cd_start, comment = (
        struct.unpack("<4s4H2LH", stream.read(22))
    )
    if (
        sig != b"PK\x05\x06"
        or disk
        or cd_disk
        or comment
        or entries != 2
        or entries_disk != 2
        or cd_size > 4096
        or cd_start + cd_size != size - 22
    ):
        raise ValueError("INVALID_ARCHIVE_DIRECTORY")
    stream.seek(0)
    with zipfile.ZipFile(stream) as z:
        infos = z.infolist()
        if len(infos) != 2 or {i.filename for i in infos} != {
            "manifest.json",
            "data/rigarus.db",
        }:
            raise ValueError("INVALID_ARCHIVE_MEMBERS")
        for i in infos:
            if (
                i.compress_type != zipfile.ZIP_STORED
                or i.flag_bits & 1
                or i.extra
                or i.comment
                or i.is_dir()
                or (i.external_attr >> 16) & 0o170000 == 0o120000
                or i.file_size != i.compress_size
                or i.header_offset >= cd_start
            ):
                raise ValueError("INVALID_ARCHIVE_MEMBER")
        mi, db = z.getinfo("manifest.json"), z.getinfo("data/rigarus.db")
        if mi.file_size > MANIFEST_LIMIT or not 0 < db.file_size <= DB_LIMIT:
            raise ValueError("ARCHIVE_LIMIT")
        raw = z.read(mi)
        value = json.loads(
            raw,
            object_pairs_hook=unique_object,
            parse_constant=lambda _: (_ for _ in ()).throw(
                ValueError("INVALID_JSON_NUMBER")
            ),
        )
        backup_schema(value.get("backup_format") if isinstance(value, dict) else None)
        m = Manifest.model_validate(value)
        if (
            m.backup_id != expected_id
            or m.database.profile_id != expected_profile
            or m.members[0].size != db.file_size
        ):
            raise ValueError("BACKUP_IDENTITY_MISMATCH")
        return m


def hash_stream(stream, check):
    digest = hashlib.sha256()
    count = 0
    while chunk := stream.read(CHUNK):
        check()
        count += len(chunk)
        if count > ARCHIVE_LIMIT:
            raise ValueError("ARCHIVE_LIMIT")
        digest.update(chunk)
    check()
    return count, digest.hexdigest()


def readonly_database(path):
    c = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True, timeout=1)
    c.execute("PRAGMA query_only=ON")
    return c
