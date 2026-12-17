"""Unregistered additive SQL candidate for isolated employee schema review.

This module has no executor or migration registration. It assumes the separately
qualified nullable Employees parent and an FK-enabled connection. It is not an
S3 descriptor or permission to upgrade any existing profile.
"""

CANDIDATE_DDL = (
    """CREATE TABLE EmployeeProfiles (
        EmployeeId INTEGER NOT NULL PRIMARY KEY REFERENCES Employees(Id) ON DELETE RESTRICT,
        Number TEXT,
        NumberKey TEXT UNIQUE,
        Revision INTEGER NOT NULL CHECK (typeof(Revision) = 'integer' AND Revision BETWEEN 1 AND 9007199254740991),
        NormalizerVersion TEXT NOT NULL CHECK (NormalizerVersion = 'employee-skills-nfc-casefold-v1'),
        CHECK ((Number IS NULL AND NumberKey IS NULL) OR
            (typeof(Number) = 'text' AND length(Number) BETWEEN 1 AND 64 AND instr(Number, char(0)) = 0
             AND typeof(NumberKey) = 'text' AND length(NumberKey) BETWEEN 1 AND 256 AND instr(NumberKey, char(0)) = 0))
    )""",
    """CREATE TABLE SkillTags (
        Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT CHECK (Id BETWEEN 1 AND 9007199254740991),
        Name TEXT NOT NULL CHECK (typeof(Name) = 'text' AND length(Name) BETWEEN 1 AND 64 AND instr(Name, char(0)) = 0),
        NameKey TEXT NOT NULL UNIQUE CHECK (typeof(NameKey) = 'text' AND length(NameKey) BETWEEN 1 AND 256 AND instr(NameKey, char(0)) = 0),
        Revision INTEGER NOT NULL CHECK (typeof(Revision) = 'integer' AND Revision BETWEEN 1 AND 9007199254740991),
        Active INTEGER NOT NULL CHECK (typeof(Active) = 'integer' AND Active IN (0, 1)),
        NormalizerVersion TEXT NOT NULL CHECK (NormalizerVersion = 'employee-skills-nfc-casefold-v1')
    )""",
    """CREATE TABLE EmployeeSkills (
        EmployeeId INTEGER NOT NULL REFERENCES Employees(Id) ON DELETE RESTRICT,
        SkillTagId INTEGER NOT NULL REFERENCES SkillTags(Id) ON DELETE RESTRICT,
        PRIMARY KEY (EmployeeId, SkillTagId)
    )""",
    "CREATE INDEX IX_EmployeeSkills_SkillTagId ON EmployeeSkills(SkillTagId, EmployeeId)",
    """CREATE TABLE SkillPresets (
        Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT CHECK (Id BETWEEN 1 AND 9007199254740991),
        Name TEXT NOT NULL CHECK (typeof(Name) = 'text' AND length(Name) BETWEEN 1 AND 64 AND instr(Name, char(0)) = 0),
        NameKey TEXT NOT NULL UNIQUE CHECK (typeof(NameKey) = 'text' AND length(NameKey) BETWEEN 1 AND 256 AND instr(NameKey, char(0)) = 0),
        Revision INTEGER NOT NULL CHECK (typeof(Revision) = 'integer' AND Revision BETWEEN 1 AND 9007199254740991),
        Active INTEGER NOT NULL CHECK (typeof(Active) = 'integer' AND Active IN (0, 1)),
        NormalizerVersion TEXT NOT NULL CHECK (NormalizerVersion = 'employee-skills-nfc-casefold-v1')
    )""",
    """CREATE TABLE SkillPresetMembers (
        PresetId INTEGER NOT NULL REFERENCES SkillPresets(Id) ON DELETE RESTRICT,
        SkillTagId INTEGER NOT NULL REFERENCES SkillTags(Id) ON DELETE RESTRICT,
        PRIMARY KEY (PresetId, SkillTagId)
    )""",
    "CREATE INDEX IX_SkillPresetMembers_SkillTagId ON SkillPresetMembers(SkillTagId, PresetId)",
    """CREATE TABLE EmployeeAudit (
        Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT CHECK (Id BETWEEN 1 AND 9007199254740991),
        EmployeeId INTEGER NOT NULL REFERENCES Employees(Id) ON DELETE RESTRICT,
        Revision INTEGER NOT NULL CHECK (typeof(Revision) = 'integer' AND Revision BETWEEN 1 AND 9007199254740991),
        RequestId TEXT UNIQUE CHECK (RequestId IS NULL OR (typeof(RequestId) = 'text' AND length(RequestId) = 36)),
        EventKind TEXT NOT NULL CHECK (typeof(EventKind) = 'text' AND length(EventKind) BETWEEN 1 AND 32),
        BeforeJson TEXT CHECK (BeforeJson IS NULL OR (typeof(BeforeJson) = 'text' AND json_valid(BeforeJson) AND length(CAST(BeforeJson AS BLOB)) <= 1048576)),
        AfterJson TEXT NOT NULL CHECK (typeof(AfterJson) = 'text' AND json_valid(AfterJson) AND length(CAST(AfterJson AS BLOB)) <= 1048576),
        NormalizerVersion TEXT NOT NULL CHECK (NormalizerVersion = 'employee-skills-nfc-casefold-v1'),
        RecordedAt TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
        UNIQUE (EmployeeId, Revision),
        CHECK ((EventKind = 'MigrationBaseline' AND Revision = 1 AND RequestId IS NULL AND BeforeJson IS NULL)
            OR (EventKind = 'Create' AND Revision = 1 AND RequestId IS NOT NULL AND BeforeJson IS NULL)
            OR (EventKind = 'Edit' AND Revision > 1 AND RequestId IS NOT NULL AND BeforeJson IS NOT NULL))
    )""",
    """CREATE TABLE SkillTagAudit (
        Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT CHECK (Id BETWEEN 1 AND 9007199254740991),
        SkillTagId INTEGER NOT NULL REFERENCES SkillTags(Id) ON DELETE RESTRICT,
        Revision INTEGER NOT NULL CHECK (typeof(Revision) = 'integer' AND Revision BETWEEN 1 AND 9007199254740991),
        RequestId TEXT CHECK (RequestId IS NULL OR (typeof(RequestId) = 'text' AND length(RequestId) = 36)),
        EventKind TEXT NOT NULL CHECK (typeof(EventKind) = 'text' AND length(EventKind) BETWEEN 1 AND 32),
        BeforeJson TEXT CHECK (BeforeJson IS NULL OR (typeof(BeforeJson) = 'text' AND json_valid(BeforeJson) AND length(CAST(BeforeJson AS BLOB)) <= 1048576)),
        AfterJson TEXT NOT NULL CHECK (typeof(AfterJson) = 'text' AND json_valid(AfterJson) AND length(CAST(AfterJson AS BLOB)) <= 1048576),
        NormalizerVersion TEXT NOT NULL CHECK (NormalizerVersion = 'employee-skills-nfc-casefold-v1'),
        RecordedAt TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
        UNIQUE (SkillTagId, Revision),
        CHECK ((EventKind = 'MigrationBaseline' AND RequestId IS NULL AND BeforeJson IS NULL)
            OR (EventKind <> 'MigrationBaseline' AND RequestId IS NOT NULL))
    )""",
    """CREATE TABLE SkillPresetAudit (
        Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT CHECK (Id BETWEEN 1 AND 9007199254740991),
        PresetId INTEGER NOT NULL REFERENCES SkillPresets(Id) ON DELETE RESTRICT,
        Revision INTEGER NOT NULL CHECK (typeof(Revision) = 'integer' AND Revision BETWEEN 1 AND 9007199254740991),
        RequestId TEXT CHECK (RequestId IS NULL OR (typeof(RequestId) = 'text' AND length(RequestId) = 36)),
        EventKind TEXT NOT NULL CHECK (typeof(EventKind) = 'text' AND length(EventKind) BETWEEN 1 AND 32),
        BeforeJson TEXT CHECK (BeforeJson IS NULL OR (typeof(BeforeJson) = 'text' AND json_valid(BeforeJson) AND length(CAST(BeforeJson AS BLOB)) <= 1048576)),
        AfterJson TEXT NOT NULL CHECK (typeof(AfterJson) = 'text' AND json_valid(AfterJson) AND length(CAST(AfterJson AS BLOB)) <= 1048576),
        NormalizerVersion TEXT NOT NULL CHECK (NormalizerVersion = 'employee-skills-nfc-casefold-v1'),
        RecordedAt TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
        UNIQUE (PresetId, Revision),
        CHECK ((EventKind = 'MigrationBaseline' AND RequestId IS NULL AND BeforeJson IS NULL)
            OR (EventKind <> 'MigrationBaseline' AND RequestId IS NOT NULL))
    )""",
    """CREATE TABLE EmployeeSaveReceipts (
        RequestId TEXT NOT NULL PRIMARY KEY CHECK (typeof(RequestId) = 'text' AND length(RequestId) = 36),
        ProfileId TEXT NOT NULL CHECK (typeof(ProfileId) = 'text' AND length(ProfileId) = 36),
        Operation TEXT NOT NULL CHECK (Operation = 'EmployeeSave'),
        DtoVersion TEXT NOT NULL CHECK (DtoVersion = 'employee-save-proposal-v1'),
        PayloadJson TEXT NOT NULL CHECK (typeof(PayloadJson) = 'text' AND json_valid(PayloadJson) AND length(CAST(PayloadJson AS BLOB)) <= 262144),
        PayloadSha TEXT NOT NULL CHECK (typeof(PayloadSha) = 'text' AND length(PayloadSha) = 64 AND PayloadSha NOT GLOB '*[^0-9a-f]*'),
        ResultJson TEXT NOT NULL CHECK (typeof(ResultJson) = 'text' AND json_valid(ResultJson) AND length(CAST(ResultJson AS BLOB)) <= 1048576),
        Outcome TEXT NOT NULL CHECK (Outcome IN ('Committed', 'Rejected')),
        RecordedAt TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
    ) WITHOUT ROWID""",
    *tuple(
        f"CREATE TRIGGER {table}_No{action.title()} BEFORE {action} ON {table} "
        "BEGIN SELECT RAISE(ABORT, 'Employee history is append-only.'); END"
        for table in (
            "EmployeeAudit",
            "SkillTagAudit",
            "SkillPresetAudit",
            "EmployeeSaveReceipts",
        )
        for action in ("UPDATE", "DELETE")
    ),
    """CREATE TRIGGER EmployeeAudit_NoReplace BEFORE INSERT ON EmployeeAudit
        WHEN EXISTS (SELECT 1 FROM EmployeeAudit WHERE Id = NEW.Id
            OR (EmployeeId = NEW.EmployeeId AND Revision = NEW.Revision)
            OR (NEW.RequestId IS NOT NULL AND RequestId = NEW.RequestId))
        BEGIN SELECT RAISE(ABORT, 'Employee history is append-only.'); END""",
    """CREATE TRIGGER SkillTagAudit_NoReplace BEFORE INSERT ON SkillTagAudit
        WHEN EXISTS (SELECT 1 FROM SkillTagAudit WHERE Id = NEW.Id
            OR (SkillTagId = NEW.SkillTagId AND Revision = NEW.Revision))
        BEGIN SELECT RAISE(ABORT, 'Employee history is append-only.'); END""",
    """CREATE TRIGGER SkillPresetAudit_NoReplace BEFORE INSERT ON SkillPresetAudit
        WHEN EXISTS (SELECT 1 FROM SkillPresetAudit WHERE Id = NEW.Id
            OR (PresetId = NEW.PresetId AND Revision = NEW.Revision))
        BEGIN SELECT RAISE(ABORT, 'Employee history is append-only.'); END""",
    """CREATE TRIGGER EmployeeSaveReceipts_NoReplace BEFORE INSERT ON EmployeeSaveReceipts
        WHEN EXISTS (SELECT 1 FROM EmployeeSaveReceipts WHERE RequestId = NEW.RequestId)
        BEGIN SELECT RAISE(ABORT, 'Employee history is append-only.'); END""",
    """CREATE TRIGGER EmployeeProfiles_NoReplace BEFORE INSERT ON EmployeeProfiles
        WHEN EXISTS (SELECT 1 FROM EmployeeProfiles WHERE EmployeeId = NEW.EmployeeId
            OR (NEW.NumberKey IS NOT NULL AND NumberKey = NEW.NumberKey))
        BEGIN SELECT RAISE(ABORT, 'Employee identity already exists.'); END""",
    """CREATE TRIGGER EmployeeProfiles_StableIdentity BEFORE UPDATE ON EmployeeProfiles
        WHEN NEW.EmployeeId <> OLD.EmployeeId OR EXISTS (
            SELECT 1 FROM EmployeeProfiles WHERE EmployeeId <> OLD.EmployeeId
            AND NEW.NumberKey IS NOT NULL AND NumberKey = NEW.NumberKey)
        BEGIN SELECT RAISE(ABORT, 'Employee identity conflicts.'); END""",
    """CREATE TRIGGER EmployeeProfiles_NoDelete BEFORE DELETE ON EmployeeProfiles
        BEGIN SELECT RAISE(ABORT, 'Employee identities cannot be deleted.'); END""",
    *tuple(
        f"CREATE TRIGGER {table}_NoReplace BEFORE INSERT ON {table} "
        f"WHEN EXISTS (SELECT 1 FROM {table} WHERE Id = NEW.Id OR NameKey = NEW.NameKey) "
        "BEGIN SELECT RAISE(ABORT, 'Catalogue identity already exists.'); END"
        for table in ("SkillTags", "SkillPresets")
    ),
    *tuple(
        f"CREATE TRIGGER {table}_StableIdentity BEFORE UPDATE ON {table} "
        f"WHEN NEW.Id <> OLD.Id OR EXISTS (SELECT 1 FROM {table} "
        "WHERE Id <> OLD.Id AND NameKey = NEW.NameKey) "
        "BEGIN SELECT RAISE(ABORT, 'Catalogue identity conflicts.'); END"
        for table in ("SkillTags", "SkillPresets")
    ),
)
