"""Frozen database/archive identities. No schema activation or migration."""

import hashlib
import sqlite3
from dataclasses import dataclass
from uuid import UUID


class SchemaError(sqlite3.DatabaseError):
    pass


@dataclass(frozen=True)
class Schema:
    version: int
    migrations: tuple[str, ...]
    tables: frozenset[str]
    sha256: str


SCHEMA21 = Schema(
    21,
    (
        "20261112045924_InitialDemo",
        "20261112072258_AddProjectsAndWorkItems",
        "20261115031137_AddCrewRoster",
        "20261115130213_AddEmployeeRoster",
        "20261119130000_AddRigInventory",
        "20261122030000_AddForemanHistory",
        "20261122040000_AddDraftAssignments",
        "20261122200000_AddAssignmentStaffing",
        "20261123010000_AddEmployeeAvailability",
        "20261123020000_AddWorkingCalendars",
        "20261124010000_AddDriverApprovals",
        "20261124020000_AddCapabilityEvidence",
        "20261124030000_AddDayDraftCompatibility",
        "20261124040000_AddDailyCalendars",
        "20261124050000_AddDailyDriverApprovals",
        "20261125010000_AddDailyCapabilities",
        "20261125020000_AddDailyRigs",
        "20261125030000_AddDailyWeekendConsent",
        "20261125040000_AddDayEditorReceipts",
        "20261126010000_AddDraftVersions",
        "20261127010000_AddDraftRestoreVersions",
    ),
    frozenset(
        (
            "AssignmentStaffingChanges",
            "AssignmentStaffingMembers",
            "CapabilityEvidenceCells",
            "CapabilityEvidenceChanges",
            "CapabilityEvidenceOwners",
            "Crews",
            "DailyCalendarCells",
            "DailyCalendarChanges",
            "DailyCalendarOwners",
            "DailyCapabilityCells",
            "DailyCapabilityChanges",
            "DailyDriverApprovalCells",
            "DailyDriverApprovalChanges",
            "DayDraftAssignments",
            "DayDraftChanges",
            "DayDraftMembers",
            "DayEditorReceipts",
            "DayEditorWorkspace",
            "DemoProjects",
            "DraftAssignments",
            "DraftRestoreReceipts",
            "DraftRestoreVersions",
            "DraftVersions",
            "DriverApprovalCells",
            "DriverApprovalChanges",
            "EmployeeAvailability",
            "EmployeeAvailabilityChanges",
            "Employees",
            "ForemanChanges",
            "Projects",
            "RigAllocationChanges",
            "RigAllocations",
            "RigConditionChanges",
            "RigConditionPeriods",
            "Rigs",
            "WeekendConsentChanges",
            "WeekendConsentScopes",
            "WorkItems",
            "WorkingCalendarCells",
            "WorkingCalendarChanges",
            "WorkingCalendars",
            "__EFMigrationsHistory",
        )
    ),
    "79682eca418e3b7c363ceb92444ecf7e37963b8e5f9ee1afc6147869440515af",
)
# Future registrations require separately approved descriptors/readers. No new
# version number, v2 DTO or migration is installed by this component.
SCHEMAS = (SCHEMA21,)
BACKUP_SCHEMAS = (("rigarus-sqlite-backup-v1", SCHEMA21),)


def backup_schema(format_name):
    for name, schema in BACKUP_SCHEMAS:
        if name == format_name:
            return schema
    raise SchemaError("UNSUPPORTED_BACKUP_FORMAT")


def schema_rows(c):
    rows = c.execute(
        "SELECT type,name,tbl_name,sql FROM sqlite_schema ORDER BY type,name LIMIT 1001"
    ).fetchall()
    if len(rows) > 1000 or sum(len(repr(r).encode()) for r in rows) > 1024 * 1024:
        raise SchemaError("SCHEMA_LIMIT")
    return rows


def _validate(c, schemas, *, exact_objects):
    rows = schema_rows(c)
    tables = frozenset(
        r[1] for r in rows if r[0] == "table" and not r[1].startswith("sqlite_")
    )
    if "__EFMigrationsHistory" not in tables:
        raise SchemaError("UNRECOGNIZED_SCHEMA")
    history = tuple(
        r[0]
        for r in c.execute(
            "SELECT MigrationId FROM __EFMigrationsHistory ORDER BY MigrationId LIMIT 101"
        )
    )
    sha = hashlib.sha256(repr(rows).encode()).hexdigest()
    schema = next(
        (
            s
            for s in schemas
            if s.migrations == history
            and s.tables == tables
            and (not exact_objects or s.sha256 == sha)
        ),
        None,
    )
    if schema is None:
        raise SchemaError("SCHEMA_HISTORY_OR_OBJECT_MISMATCH")
    if (
        c.execute("PRAGMA page_count").fetchone()[0]
        * c.execute("PRAGMA page_size").fetchone()[0]
        > 256 * 1024 * 1024
    ):
        raise SchemaError("DATABASE_LIMIT")
    if (
        c.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
        or c.execute("PRAGMA foreign_key_check").fetchone()
    ):
        raise SchemaError("DATABASE_INVALID")
    identities = c.execute(
        "SELECT Id,ProfileId FROM DayEditorWorkspace LIMIT 2"
    ).fetchall()
    if len(identities) != 1 or identities[0][0] != 1:
        raise SchemaError("PROFILE_INVALID")
    identity = identities[0][1]
    try:
        if not isinstance(identity, str) or str(UUID(identity)) != identity:
            raise ValueError()
    except (ValueError, TypeError, AttributeError) as error:
        raise SchemaError("PROFILE_INVALID") from error
    return schema, identity


def validate(c):
    """Strict current compatibility admission, never an archive authorization."""
    return _validate(c, SCHEMAS, exact_objects=True)


def validate_v1(c):
    """Frozen historical v1 semantics: actual DDL hash is checked by Manifest."""
    return _validate(c, (SCHEMA21,), exact_objects=False)


def dependencies(c):
    schema, identity = validate(c)
    targets = ("Employees", "AssignmentStaffingMembers", "DayDraftMembers")
    external = ("WeekendConsentRoster", "WeekendConsentSavedContext")
    objects = [r for r in schema_rows(c) if r[2] in targets or r[1] in external]
    if {r[1] for r in objects if r[1] in external} != set(external):
        raise SchemaError("DEPENDENCY_MISSING")
    return dict(
        schema_version=schema.version,
        profile_id=identity,
        tables={
            t: dict(
                columns=c.execute(f'PRAGMA table_info("{t}")').fetchall(),
                foreign_keys=c.execute(f'PRAGMA foreign_key_list("{t}")').fetchall(),
                indexes=c.execute(f'PRAGMA index_list("{t}")').fetchall(),
            )
            for t in targets
        },
        objects=objects,
        sequences=c.execute(
            "SELECT name,seq FROM sqlite_sequence ORDER BY name"
        ).fetchall(),
        external_triggers=list(external),
        migration_allowed=False,
    )
