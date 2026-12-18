"""Final-table SQL for fresh synthetic review only.

No migration runner, schema registration, version, or existing database access.
The only difference from the reviewed schema21 table definitions is the
nullability of HomeCrewId. The surrounding indexes and triggers are unchanged.
"""

NULLABLE_TABLES = (
    """CREATE TABLE Employees (
        Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
        Name TEXT NOT NULL CHECK (length(trim(Name)) BETWEEN 1 AND 100),
        HomeCrewId INTEGER REFERENCES Crews (Id) ON DELETE RESTRICT,
        SkillLevel INTEGER NOT NULL CHECK (typeof(SkillLevel) = 'integer' AND SkillLevel BETWEEN 1 AND 3),
        ForemanEligible INTEGER NOT NULL CHECK (ForemanEligible IN (0, 1)),
        Active INTEGER NOT NULL CHECK (Active IN (0, 1)),
        DriverStatus TEXT NOT NULL DEFAULT 'Unverified' CHECK (DriverStatus = 'Unverified')
    )""",
    """CREATE TABLE AssignmentStaffingMembers (
        ChangeId INTEGER NOT NULL REFERENCES AssignmentStaffingChanges(Id) ON DELETE RESTRICT,
        EmployeeId INTEGER NOT NULL REFERENCES Employees(Id) ON DELETE RESTRICT,
        EmployeeName TEXT NOT NULL,
        HomeCrewId INTEGER REFERENCES Crews(Id) ON DELETE RESTRICT,
        PRIMARY KEY (ChangeId, EmployeeId)
    )""",
    """CREATE TABLE DayDraftMembers (
        ChangeId INTEGER NOT NULL REFERENCES DayDraftChanges(Id) ON DELETE RESTRICT,
        EmployeeId INTEGER NOT NULL REFERENCES Employees(Id) ON DELETE RESTRICT,
        EmployeeName TEXT NOT NULL,
        HomeCrewId INTEGER REFERENCES Crews(Id) ON DELETE RESTRICT,
        PRIMARY KEY(ChangeId,EmployeeId)
    )""",
)
