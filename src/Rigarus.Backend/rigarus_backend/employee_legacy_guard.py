"""Unregistered cooperative guard candidate for legacy scalar employee writes.

This is not authentication. Code able to alter SQLite schema or register the
reserved function can bypass it. A separately verified schema/profile and
dedicated connection are required. No installation or migration is provided.
"""

from . import employee_aggregate_store as store

FUNCTION = "rigarus_employee_save_permitted_v1"
GUARD_DDL = (
    f"""CREATE TRIGGER EmployeeCandidate_NoInsert BEFORE INSERT ON Employees
        WHEN {FUNCTION}() IS NOT 1
        BEGIN SELECT RAISE(ABORT, 'Employee aggregate save required.'); END""",
    f"""CREATE TRIGGER EmployeeCandidate_NoUpdate BEFORE UPDATE ON Employees
        WHEN {FUNCTION}() IS NOT 1
        BEGIN SELECT RAISE(ABORT, 'Employee aggregate save required.'); END""",
    """CREATE TRIGGER EmployeeCandidate_NoDelete BEFORE DELETE ON Employees
        BEGIN SELECT RAISE(ABORT, 'Employee identities cannot be deleted.'); END""",
    """CREATE TRIGGER EmployeeCandidate_NoReplace BEFORE INSERT ON Employees
        WHEN EXISTS (SELECT 1 FROM Employees WHERE Id = NEW.Id)
        BEGIN SELECT RAISE(ABORT, 'Employee identities cannot be replaced.'); END""",
    """CREATE TRIGGER EmployeeCandidate_NoIdentityChange BEFORE UPDATE ON Employees
        WHEN NEW.Id IS NOT OLD.Id
        BEGIN SELECT RAISE(ABORT, 'Employee identities cannot be changed.'); END""",
)
_NAMES = (
    "EmployeeCandidate_NoInsert",
    "EmployeeCandidate_NoUpdate",
    "EmployeeCandidate_NoDelete",
    "EmployeeCandidate_NoReplace",
    "EmployeeCandidate_NoIdentityChange",
)


def _check_guard(db):
    if not db.in_transaction:
        raise ValueError("EMPLOYEE_GUARD_TRANSACTION_REQUIRED")
    actual = dict(
        db.execute(
            "SELECT name, sql FROM sqlite_schema WHERE type='trigger' AND tbl_name='Employees' "
            "AND name IN (?, ?, ?, ?, ?)",
            _NAMES,
        )
    )
    if any(
        actual.get(name) != sql for name, sql in zip(_NAMES, GUARD_DDL, strict=True)
    ):
        raise ValueError("EMPLOYEE_GUARD_MISMATCH")


def save_guarded(db, verified_profile_id, request):
    """Run one aggregate save on a fresh, independently verified connection.

    The reserved callback remains disabled after return or failure. Close this
    connection after the call. Never change trusted_schema to make it work.
    """
    store._connection(db)
    functions = db.execute("PRAGMA function_list").fetchall()
    if any(row[0].casefold() == FUNCTION for row in functions):
        raise ValueError("EMPLOYEE_GUARD_FUNCTION_ALREADY_PRESENT")
    active = False

    def permitted():
        return int(active)

    db.create_function(FUNCTION, 0, permitted)
    try:
        active = True
        return store._save_employee(
            db, verified_profile_id, request, guard_check=_check_guard
        )
    finally:
        active = False
