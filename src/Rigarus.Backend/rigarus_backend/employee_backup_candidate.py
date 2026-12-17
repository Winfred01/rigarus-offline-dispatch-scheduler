"""Unregistered backup-v2 candidate. No paths, activation, publication or restore.

The caller owns and pins the streams and database connection. A separately
approved, fixed Schema must be supplied by trusted code, never from a manifest.
Extraction alone is not verification. Call verify_database on the extracted
database before treating a candidate archive as verified.
"""

import hashlib
import json
import re
import struct
import zipfile
from typing import Annotated, Literal

from pydantic import Field, StrictInt, field_validator

from . import backup_format as v1
from .day_backup import logical_digest
from .schema_registry import SCHEMA21, Schema, _validate

EMPLOYEE_TABLES = frozenset(
    (
        "EmployeeProfiles",
        "SkillTags",
        "EmployeeSkills",
        "SkillPresets",
        "SkillPresetMembers",
        "EmployeeAudit",
        "SkillTagAudit",
        "SkillPresetAudit",
        "EmployeeSaveReceipts",
    )
)


class DatabaseV2(v1.Exact):
    schema_version: Annotated[StrictInt, Field(gt=21, le=2_147_483_647)]
    migration_ids: list[Annotated[str, Field(min_length=1, max_length=100)]] = Field(
        min_length=22, max_length=100
    )
    profile_id: str
    schema_sha256: v1.Hex
    logical_sha256: v1.Hex

    @field_validator("profile_id")
    @classmethod
    def identity(cls, value):
        return v1.uuid(value)


class ManifestV2(v1.Manifest):
    backup_format: Literal["rigarus-sqlite-backup-v2"]
    database: DatabaseV2


def _descriptor(schema):
    if (
        type(schema) is not Schema
        or type(schema.version) is not int
        or not 21 < schema.version <= 2_147_483_647
        or type(schema.migrations) is not tuple
        or not 22 <= len(schema.migrations) <= 100
        or schema.migrations[: len(SCHEMA21.migrations)] != SCHEMA21.migrations
        or any(type(m) is not str or not 1 <= len(m) <= 100 for m in schema.migrations)
        or tuple(sorted(set(schema.migrations))) != schema.migrations
        or schema.tables != SCHEMA21.tables | EMPLOYEE_TABLES
        or type(schema.sha256) is not str
        or not re.fullmatch(r"[0-9a-f]{64}", schema.sha256)
    ):
        raise ValueError("UNSUPPORTED_CANDIDATE_DESCRIPTOR")
    return schema


def _binding(database, schema):
    schema = _descriptor(schema)
    if (
        type(database) is not DatabaseV2
        or database.schema_version != schema.version
        or tuple(database.migration_ids) != schema.migrations
        or database.schema_sha256 != schema.sha256
    ):
        raise ValueError("CANDIDATE_SCHEMA_MISMATCH")


def database_metadata(connection, schema, *, deadline, check):
    """Measure a database against a separately pinned candidate descriptor."""
    schema = _descriptor(schema)
    check()
    _, profile = _validate(connection, (schema,), exact_objects=True)
    check()
    result = DatabaseV2(
        schema_version=schema.version,
        migration_ids=list(schema.migrations),
        profile_id=profile,
        schema_sha256=v1.schema_digest(connection),
        logical_sha256=logical_digest(connection, deadline=deadline, check=check),
    )
    _binding(result, schema)
    return result


def verify_database(connection, manifest, schema, *, deadline, check):
    """Verify the separately opened extracted database, including logical data."""
    if type(manifest) is not ManifestV2:
        raise ValueError("INVALID_CANDIDATE_MANIFEST")
    _binding(manifest.database, schema)
    actual = database_metadata(connection, schema, deadline=deadline, check=check)
    if actual != manifest.database:
        raise ValueError("DATABASE_PROOF_MISMATCH")
    return actual


def _empty(output):
    position = output.tell()
    output.seek(0, 2)
    size = output.tell()
    output.seek(position)
    if position != 0 or size != 0:
        raise ValueError("OUTPUT_NOT_EMPTY")


def _copy(source, target, limit, check):
    digest = hashlib.sha256()
    size = 0
    while True:
        check()
        chunk = source.read(v1.CHUNK)
        if not chunk:
            break
        if type(chunk) is not bytes:
            raise ValueError("INVALID_BINARY_STREAM")
        size += len(chunk)
        if size > limit or target.write(chunk) != len(chunk):
            raise ValueError("ARCHIVE_LIMIT_OR_WRITE_FAILED")
        digest.update(chunk)
    check()
    if not size:
        raise ValueError("EMPTY_DATABASE_MEMBER")
    return size, digest.hexdigest()


def write_unverified_archive(
    snapshot, output, *, schema, database, backup_id, build_commit, check
):
    """Write a candidate archive to an exclusive empty stream. Verify separately.

    The caller retains any partial output on failure and handles flushing,
    filesystem durability, readback and publication under its own controls.
    """
    _binding(database, schema)
    v1.uuid(backup_id)
    if type(build_commit) is not str or not re.fullmatch(r"[0-9a-f]{40}", build_commit):
        raise ValueError("BUILD_IDENTITY_UNAVAILABLE")
    _empty(output)
    snapshot.seek(0)
    with zipfile.ZipFile(
        output, "w", compression=zipfile.ZIP_STORED, allowZip64=False
    ) as archive:
        with archive.open("data/rigarus.db", "w") as member:
            size, digest = _copy(snapshot, member, v1.DB_LIMIT, check)
        manifest = ManifestV2(
            backup_format="rigarus-sqlite-backup-v2",
            backup_id=backup_id,
            created_utc=v1.utc(),
            application_version="0.1.0",
            build_commit=build_commit,
            database=database,
            coverage=v1.Coverage(),
            encryption="NoneSyntheticOnly",
            members=[v1.Member(path="data/rigarus.db", size=size, sha256=digest)],
            restore_compatibility=v1.COMPATIBILITY,
        )
        raw = manifest.model_dump_json().encode("utf-8")
        if len(raw) > v1.MANIFEST_LIMIT:
            raise ValueError("MANIFEST_LIMIT")
        archive.writestr("manifest.json", raw)
    if output.tell() > v1.ARCHIVE_LIMIT:
        raise ValueError("ARCHIVE_LIMIT")
    check()
    return manifest


def _members(stream):
    """Validate the fixed ZIP envelope, including local header consistency."""
    stream.seek(0, 2)
    size = stream.tell()
    if not 22 <= size <= v1.ARCHIVE_LIMIT:
        raise ValueError("ARCHIVE_LIMIT")
    stream.seek(-22, 2)
    trailer = stream.read(22)
    if len(trailer) != 22:
        raise ValueError("INVALID_ARCHIVE_DIRECTORY")
    sig, disk, cd_disk, on_disk, total, cd_size, cd_start, comment = struct.unpack(
        "<4s4H2LH", trailer
    )
    if (
        sig != b"PK\x05\x06"
        or disk
        or cd_disk
        or comment
        or on_disk != 2
        or total != 2
        or cd_size > 4096
        or cd_start + cd_size != size - 22
    ):
        raise ValueError("INVALID_ARCHIVE_DIRECTORY")
    stream.seek(0)
    with zipfile.ZipFile(stream) as archive:
        infos = archive.infolist()
        if len(infos) != 2 or {i.filename for i in infos} != {
            "manifest.json",
            "data/rigarus.db",
        }:
            raise ValueError("INVALID_ARCHIVE_MEMBERS")
        cursor = 0
        for info in sorted(infos, key=lambda item: item.header_offset):
            if (
                info.header_offset != cursor
                or info.compress_type != zipfile.ZIP_STORED
                or info.flag_bits not in (0, 0x800)
                or info.extra
                or info.comment
                or info.is_dir()
                or ((info.external_attr >> 16) & 0o170000) not in (0, 0o100000)
                or info.file_size != info.compress_size
            ):
                raise ValueError("INVALID_ARCHIVE_MEMBER")
            stream.seek(cursor)
            header = stream.read(30)
            if len(header) != 30:
                raise ValueError("INVALID_LOCAL_HEADER")
            sig, _, flags, method, _, _, crc, compressed, plain, name_len, extra_len = (
                struct.unpack("<4s5H3I2H", header)
            )
            name = info.filename.encode("ascii")
            if (
                sig != b"PK\x03\x04"
                or flags != info.flag_bits
                or method != info.compress_type
                or crc != info.CRC
                or compressed != info.compress_size
                or plain != info.file_size
                or name_len != len(name)
                or extra_len
                or stream.read(name_len) != name
            ):
                raise ValueError("INVALID_LOCAL_HEADER")
            cursor += 30 + name_len + plain
        if cursor != cd_start:
            raise ValueError("INVALID_ARCHIVE_DIRECTORY")
        manifest, database = (
            archive.getinfo("manifest.json"),
            archive.getinfo("data/rigarus.db"),
        )
        if (
            not 0 < manifest.file_size <= v1.MANIFEST_LIMIT
            or not 0 < database.file_size <= v1.DB_LIMIT
        ):
            raise ValueError("ARCHIVE_LIMIT")
        return archive.read(manifest), database.file_size


def read_metadata(stream, *, schema, expected_id, expected_profile):
    _descriptor(schema)
    v1.uuid(expected_id)
    v1.uuid(expected_profile)
    raw, size = _members(stream)

    def invalid_number(_):
        raise ValueError("INVALID_JSON_NUMBER")

    value = json.loads(
        raw.decode("utf-8", "strict"),
        object_pairs_hook=v1.unique_object,
        parse_constant=invalid_number,
    )
    manifest = ManifestV2.model_validate(value)
    _binding(manifest.database, schema)
    if (
        manifest.backup_id != expected_id
        or manifest.database.profile_id != expected_profile
        or manifest.members[0].size != size
    ):
        raise ValueError("BACKUP_IDENTITY_MISMATCH")
    return manifest


def extract_archive(stream, output, *, schema, expected_id, expected_profile, check):
    """Extract to an empty owned stream; the caller must still verify the database."""
    _empty(output)
    manifest = read_metadata(
        stream,
        schema=schema,
        expected_id=expected_id,
        expected_profile=expected_profile,
    )
    stream.seek(0)
    with zipfile.ZipFile(stream) as archive, archive.open("data/rigarus.db") as source:
        size, digest = _copy(source, output, v1.DB_LIMIT, check)
    if size != manifest.members[0].size or digest != manifest.members[0].sha256:
        raise ValueError("HASH_MISMATCH")
    output.flush()
    return manifest
