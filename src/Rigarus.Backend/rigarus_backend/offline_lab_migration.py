"""Fresh-only UNFROZEN descriptor rehearsal. Always rollback; never migrate users."""

import ctypes
import hashlib
import json
import os
import sqlite3
import sys
import threading
from contextlib import ExitStack, closing, contextmanager
from ctypes import wintypes as w
from pathlib import Path
from time import monotonic
from types import SimpleNamespace
from uuid import uuid4

from .backup_build import build_commit
from .backup_paths import ordinary, pin as immutable_pin
from .compatibility import create_synthetic_profile, require
from .daily_weekend_migration import CREATE_DAILY_WEEKEND
from .day_backup import logical_digest, verified_copy
from .db_recovery_io import Image, api
from .db_recovery_scope import Lease, canonical, exact, uid, unique
from .offline_lab import (
    LabOutput,
    LabPipe,
    Parent,
    image_identity,
    loaded_sqlite,
    physical,
    sealed_json,
    seed_lab,
)
from .schema_registry import SCHEMA21, schema_rows, validate

FORMAT = "rigarus-s3-descriptor-rehearsal-v1"
MIGRATION = "20261206020000_LabNullableHomeCrew"
CAPABILITY = "s3-lab-null-homecrew-v1"
VERSION = "3.54.1"
SOURCE_ID = (
    "2026-10-16 14:45:20 "
    "555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76"
)
DLL_SHA = "4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea"
PYD_SHA = "1f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2"
TABLES = ("Employees", "AssignmentStaffingMembers", "DayDraftMembers")
COLUMNS = (
    "Id,Name,HomeCrewId,SkillLevel,ForemanEligible,Active,DriverStatus",
    "rowid,ChangeId,EmployeeId,EmployeeName,HomeCrewId",
    "rowid,ChangeId,EmployeeId,EmployeeName,HomeCrewId",
)
CREATES = (
    """CREATE TABLE s3_new_Employees (
    Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    Name TEXT NOT NULL CHECK (length(trim(Name)) BETWEEN 1 AND 100),
    HomeCrewId INTEGER REFERENCES Crews (Id) ON DELETE RESTRICT,
    SkillLevel INTEGER NOT NULL CHECK (typeof(SkillLevel) = 'integer' AND SkillLevel BETWEEN 1 AND 3),
    ForemanEligible INTEGER NOT NULL CHECK (ForemanEligible IN (0, 1)),
    Active INTEGER NOT NULL CHECK (Active IN (0, 1)),
    DriverStatus TEXT NOT NULL DEFAULT 'Unverified' CHECK (DriverStatus = 'Unverified')
)""",
    """CREATE TABLE s3_new_AssignmentStaffingMembers (
    ChangeId INTEGER NOT NULL REFERENCES AssignmentStaffingChanges(Id) ON DELETE RESTRICT,
    EmployeeId INTEGER NOT NULL REFERENCES Employees(Id) ON DELETE RESTRICT,
    EmployeeName TEXT NOT NULL,
    HomeCrewId INTEGER REFERENCES Crews(Id) ON DELETE RESTRICT,
    PRIMARY KEY (ChangeId, EmployeeId)
)""",
    """CREATE TABLE s3_new_DayDraftMembers (
    ChangeId INTEGER NOT NULL REFERENCES DayDraftChanges(Id) ON DELETE RESTRICT,
    EmployeeId INTEGER NOT NULL REFERENCES Employees(Id) ON DELETE RESTRICT,
    EmployeeName TEXT NOT NULL,
    HomeCrewId INTEGER REFERENCES Crews(Id) ON DELETE RESTRICT,
    PRIMARY KEY(ChangeId,EmployeeId)
)""",
)
EXTERNAL = ("WeekendConsentRoster", "WeekendConsentSavedContext")
INDEXES = (
    "IX_Employees_HomeCrewId",
    "IX_AssignmentStaffingMembers_EmployeeId",
    "IX_DayDraftMembers_Employee",
)
MEMBER_GUARDS = tuple(f"{t}_No{a}" for t in TABLES[1:] for a in ("Update", "Delete"))


def sha(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def request(raw):
    require(type(raw) is bytes and len(raw) < 16384, "S3_INPUT_LIMIT")
    value = json.loads(
        raw,
        object_pairs_hook=unique,
        parse_constant=lambda _: require(False, "S3_INVALID_NUMBER"),
    )
    exact(
        value,
        (
            "format",
            "operation",
            "lab_id",
            "constructor_id",
            "request_id",
            "container_id",
            "parent_pid",
            "parent_created",
            "build_commit",
            "exe_sha256",
        ),
    )
    require(
        value["format"] == FORMAT and value["operation"] == "ConstructDescriptor",
        "S3_OPERATION_CLOSED",
    )
    for key in ("lab_id", "constructor_id", "request_id"):
        uid(value[key])
    require(
        type(value["parent_pid"]) is int and type(value["parent_created"]) is int,
        "S3_PARENT_INVALID",
    )
    return value


def plan(objects):
    """Only exact21-owned definitions, after strict validate; no user SQL."""
    by_name = {r[1]: r for r in objects}
    definitions = INDEXES + MEMBER_GUARDS + EXTERNAL
    require(
        all(n in by_name and by_name[n][3] for n in definitions),
        "S3_DEPENDENCY_MISSING",
    )
    for name in EXTERNAL:
        source = next(
            s
            for s in CREATE_DAILY_WEEKEND
            if s.startswith("CREATE TRIGGER " + name + " ")
        )
        require(by_name[name][3] == source, "S3_EXTERNAL_SQL_CHANGED")
    steps = [f'DROP TRIGGER "{n}"' for n in EXTERNAL] + list(CREATES)
    steps += [
        f"INSERT INTO s3_new_{t} ({c}) SELECT {c} FROM {t}"
        for t, c in zip(TABLES, COLUMNS, strict=True)
    ]
    for t in (*TABLES[1:], TABLES[0]):
        steps += [f'DROP TABLE "{t}"', f'ALTER TABLE "s3_new_{t}" RENAME TO "{t}"']
    steps += [by_name[n][3] for n in definitions]
    # Explicit checked sequence restoration and parameterized marker are part
    # of this fixed plan, not an arbitrary callback or executable request field.
    return dict(
        statements=steps,
        sequence_restore="exact original Employees existence/value; no max(Id) reset",
        sequence_sql=[
            "DELETE FROM sqlite_sequence WHERE name='Employees'",
            "INSERT INTO sqlite_sequence(name,seq) VALUES('Employees',?)",
        ],
        marker_sql="INSERT INTO __EFMigrationsHistory(MigrationId,ProductVersion) VALUES(?,?)",
        marker_values=[MIGRATION, "Rigarus 0.1.0"],
    )


class _IdentityObservation:
    """Bounded inert telemetry; never a replacement for an admission predicate."""

    def __init__(self, *, continuity=False):
        self.data = {}
        self.continuity = continuity

    def start(self, phase, begin_observed, reserved):
        try:
            self.data = dict(
                format="rigarus-s3-identity-observation-v1",
                phase=phase,
                begin_observed=begin_observed,
                transaction="ConfirmedActive" if reserved else "NotEvaluated",
                conditions=dict(
                    Container="NotEvaluated",
                    Source="NotEvaluated",
                    DBPath="NotEvaluated",
                ),
                first_failed=None,
                native_state="Blocked",
                comparison_includes_size=not self.continuity,
            )
            if self.continuity:
                self.data["pin_samples"] = []
        except Exception:
            self.data = {}

    def failed(self, role, *, ordinal=None, stable="Unknown", size="Unknown"):
        try:
            if self.data and self.data["first_failed"] is None:
                self.data["first_failed"] = dict(
                    role=role,
                    ancestor_ordinal=ordinal,
                    stable_identity_match=stable,
                    mutable_size_match=size,
                )
        except Exception:
            pass  # Diagnostic loss never substitutes for admission or an error.

    def evaluate(self, role, operation):
        try:
            value = operation()  # Exactly one original predicate evaluation.
        except Exception:
            self.failed(role)
            self.note(role, "Error")
            raise
        self.note(role, value)
        if not value:
            self.failed(role)
        return value

    def note(self, role, value):
        try:
            self.data["conditions"][role] = value
        except Exception:
            pass

    def sample(self, role, ordinal, before, current, path_match):
        # Only equality booleans, no paths, IDs, sizes or handle values. Keep
        # bounded per-check observations even when Size alone changes.
        if self.continuity:
            samples = self.data["pin_samples"]
            require(len(samples) < 64, "S3_OBSERVATION_LIMIT")
            samples.append(
                dict(
                    role=role,
                    ancestor_ordinal=ordinal,
                    legacy_full_equal=before == current,
                    stable_identity_match=_stable(before) == _stable(current),
                    mutable_size_match=before["size"] == current["size"],
                    path_binding_match=path_match,
                )
            )


def _stable(value):
    require(
        type(value) is dict and set(value) == {"volume", "file_id", "size"},
        "S3_IDENTITY_METADATA",
    )
    for key, bits in (("volume", 32), ("file_id", 64), ("size", 64)):
        require(
            type(value[key]) is int and 0 <= value[key] < 2**bits,
            "S3_IDENTITY_METADATA",
        )
    return value["volume"], value["file_id"]


def _identity_matches(container_held, source_held, db, db_id, observation):
    try:
        return (
            observation.evaluate("Container", container_held)
            and observation.evaluate("Source", source_held)
            and observation.evaluate("DBPath", lambda: physical(db) == db_id)
        )
    except Exception as error:
        _attach_identity(error, observation)
        raise


def _attach_identity(error, observation):
    try:
        error.s3_identity_observation = observation.data
    except Exception:
        pass


@contextmanager
def pins(path, *, observation=None, role=None, continuity=False):
    """S3-private real-read/no-delete identity pins; no S2 environment spoofing."""
    require(os.name == "nt", "S3_WINDOWS_REQUIRED")
    require(type(continuity) is bool, "S3_IDENTITY_MODE")
    k = api()
    held = []
    active = True
    owner = os.getpid(), threading.get_ident()
    with ExitStack() as stack:
        for part in reversed([path, *path.parents]):
            directory = part != path or part.is_dir()
            before = ordinary(part, directory)
            h = k.CreateFileW(
                str(part),
                0x80000000,
                3,
                None,
                3,
                0x200000 | (0x2000000 if directory else 0),
                None,
            )
            require(h and h != ctypes.c_void_p(-1).value, "S3_PIN_UNAVAILABLE")
            stack.callback(k.CloseHandle, h)
            identity = Image.file_id(SimpleNamespace(k=k, handle=h))
            if continuity:
                _stable(identity)
            require(
                physical(part, directory=directory) == [before.st_dev, before.st_ino],
                "S3_PIN_CHANGED",
            )
            held.append((h, identity, part, directory, [before.st_dev, before.st_ino]))

        def matches(h, identity, part, directory, path_id, ordinal):
            name = (
                ("Database" if role == "Source" else "Container")
                if ordinal == len(held) - 1
                else role + "Ancestor"
                if role
                else None
            )
            try:
                current = Image.file_id(SimpleNamespace(k=k, handle=h))
                path_match = "NotEvaluated"
                if continuity:
                    _stable(current)
                    if _stable(current) == _stable(identity):
                        path_match = physical(part, directory=directory) == path_id
            except Exception:
                if observation is not None:
                    observation.failed(name, ordinal=ordinal)
                raise
            # Preserve the exact historical/default full comparison. Only the
            # constructor's two explicit continuity pins use stable identity;
            # Size is observed separately and content is independently checked.
            matched = (
                _stable(current) == _stable(identity) and path_match is True
                if continuity
                else current == identity
            )
            if continuity and observation is not None:
                observation.sample(name, ordinal, identity, current, path_match)
            if not matched and observation is not None:
                try:
                    observation.failed(
                        name,
                        ordinal=ordinal,
                        stable=(current["volume"], current["file_id"])
                        == (identity["volume"], identity["file_id"]),
                        size=current["size"] == identity["size"],
                    )
                except Exception:
                    pass
            return matched

        def check_held():
            require(
                active and owner == (os.getpid(), threading.get_ident()),
                "S3_PIN_OWNER_OR_CLOSED",
            )
            return all(matches(*entry, i) for i, entry in enumerate(held))

        try:
            yield check_held
        finally:
            active = False


@contextmanager
def _owner(session, original):
    """S3-only live process generation, thread/session and original-request tie."""
    k = api()
    k.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    k.OpenProcess.restype = w.HANDLE
    k.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
    k.GetProcessId.argtypes = [w.HANDLE]
    k.GetProcessId.restype = w.DWORD
    k.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
    pid, thread, request_sha = os.getpid(), threading.get_ident(), sha(original)
    uid(session)
    handle = k.OpenProcess(0x100000 | 0x1000, False, pid)
    require(bool(handle), "S3_OWNER_UNAVAILABLE")
    active = True

    def generation():
        times = [w.FILETIME() for _ in range(4)]
        require(
            k.GetProcessTimes(handle, *[ctypes.byref(t) for t in times]),
            "S3_OWNER_UNAVAILABLE",
        )
        return (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime

    try:
        created = generation()

        def check(current_session, current_original):
            require(
                active
                and (pid, thread) == (os.getpid(), threading.get_ident())
                and session == current_session
                and request_sha == sha(current_original)
                and k.GetProcessId(handle) == pid
                and k.WaitForSingleObject(handle, 0) == 258
                and generation() == created,
                "S3_OWNER_LOST",
            )

        check(session, original)
        yield check
    finally:
        active = False
        require(bool(k.CloseHandle(handle)), "S3_OWNER_CLOSE_UNKNOWN")


class _Content:
    """Exact constructor-issued inventory; immutable records stay read-pinned.

    This is not a permission or a substitute for the source's full SQL digest.
    Only fixed constructor call sites can issue/seal outputs; no caller callback.
    """

    OUTPUTS = {
        "started.json": "BaselineDigest",
        "safety.sqlite": "SafetyPoint",
        "safety.json": "SafetyPoint",
        "candidate.json": "CandidateVerify",
        "result.json": "FinalObservation",
    }
    PHASES = (
        "PreBegin",
        "PostBegin",
        "BaselineDigest",
        "SafetyPoint",
        "Rebuild",
        "CandidateVerify",
        "RollbackVerify",
        "PostRollbackRead",
        "FinalObservation",
    )

    def __init__(self, container, root, folder, holds):
        self.container, self.root, self.folder, self.holds = (
            container,
            root,
            folder,
            holds,
        )
        self.outputs, self.sealed = set(), {}

    def issue(self, name, phase):
        require(
            name in self.OUTPUTS
            and self.OUTPUTS[name] == phase
            and name not in self.outputs,
            "S3_OUTPUT_STAGE",
        )
        self.outputs.add(name)

    def seal(self, path, *, expected_sha=None):
        require(path not in self.sealed, "S3_CONTENT_ALREADY_SEALED")
        self.holds.enter_context(immutable_pin(path, immutable=True))
        value = image_identity(path)
        require(
            expected_sha is None or value["sha256"] == expected_sha,
            "S3_CONTENT_READBACK",
        )
        self.sealed[path] = value

    def check(self, phase):
        require(phase in self.PHASES, "S3_CONTENT_STAGE")
        require(
            {p.name for p in self.container.iterdir()}
            == {"profile", "descriptor", "lab-registration.json"}
            and {p.name for p in self.root.iterdir()}
            == {"data", "c0-synthetic-profile.json", "database-access.guard"}
            and {p.name for p in (self.root / "data").iterdir()}
            <= {"rigarus.db", "rigarus.db-wal", "rigarus.db-shm"}
            and {p.name for p in self.folder.iterdir()} == self.outputs,
            "S3_UNKNOWN_FILE",
        )
        for name in self.outputs:
            require(
                self.PHASES.index(self.OUTPUTS[name]) <= self.PHASES.index(phase),
                "S3_OUTPUT_STAGE",
            )
        if self.PHASES.index(phase) >= self.PHASES.index("SafetyPoint"):
            require("started.json" in self.outputs, "S3_STARTED_CONTENT_MISSING")
        if phase in self.PHASES[4:]:
            require(
                {"started.json", "safety.sqlite", "safety.json"} <= self.outputs,
                "S3_SAFETY_CONTENT_MISSING",
            )
            require(
                all(
                    self.folder / name in self.sealed
                    for name in ("started.json", "safety.sqlite", "safety.json")
                ),
                "S3_SAFETY_CONTENT_UNSEALED",
            )
        for child in (self.root / "data").iterdir():
            physical(child)  # ordinary type, reparse and link refusal, not just names.
        for path, expected in self.sealed.items():
            require(image_identity(path) == expected, "S3_CONTENT_CHANGED")


def _source_unchanged(c, profile, baseline, deadline, check):
    check()
    require(monotonic() < deadline, "S3_SESSION_EXPIRED")
    schema, found = validate(c)
    require(
        schema is SCHEMA21
        and found == profile
        and logical_digest(c, deadline=deadline, check=check) == baseline,
        "S3_SOURCE_CHANGED_BEFORE_REBUILD",
    )


def snapshot(c):
    """Full business values including sqlite_sequence, plus member hidden rowids."""
    result = {}
    for (name,) in c.execute(
        "SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name"
    ):
        cols = "rowid,*" if name in TABLES[1:] else "*"
        result[name] = sorted(
            repr(tuple(r)) for r in c.execute(f'SELECT {cols} FROM "{name}"')
        )
    return result


def metadata(c):
    return {
        t: dict(
            columns=c.execute(f'PRAGMA table_xinfo("{t}")').fetchall(),
            foreign_keys=c.execute(f'PRAGMA foreign_key_list("{t}")').fetchall(),
            indexes=c.execute(f'PRAGMA index_list("{t}")').fetchall(),
        )
        for t in TABLES
    }


def runtime():
    import _sqlite3

    require(getattr(sys, "frozen", False), "S3_PACKAGED_ONLY")
    with closing(sqlite3.connect(":memory:")) as c:
        version, source = c.execute(
            "SELECT sqlite_version(),sqlite_source_id()"
        ).fetchone()
    dll_version, dll_source, dll = loaded_sqlite()
    extension = image_identity(_sqlite3.__file__)
    require(
        version == dll_version == sqlite3.sqlite_version == VERSION
        and source == dll_source == SOURCE_ID,
        "S3_RUNTIME_IDENTITY",
    )
    require(
        dll["sha256"] == DLL_SHA and extension["sha256"] == PYD_SHA,
        "S3_RUNTIME_MODULE_HASH",
    )
    return dict(
        sqlite_version=version,
        source_id=source,
        dll=dll,
        pyd=extension,
        exe=image_identity(sys.executable),
        build_commit=build_commit(),
    )


def construct(init, rt, parent):
    container = Path(os.environ["RIGARUS_S3_LAB_ROOT"]).absolute()
    require(
        container.name == init["lab_id"] and container.parent.name == "s3-descriptor",
        "S3_CONTAINER_NAME",
    )
    require(
        physical(container, directory=True) == init["container_id"]
        and not list(container.iterdir()),
        "S3_NOT_EMPTY_CONSTRUCTOR",
    )
    require(
        init["build_commit"] == rt["build_commit"]
        and init["exe_sha256"] == rt["exe"]["sha256"],
        "S3_BUILD_MISMATCH",
    )
    root, folder = container / "profile", container / "descriptor"
    folder.mkdir()
    observation = _IdentityObservation(continuity=True)
    with pins(
        container, observation=observation, role="Container", continuity=True
    ) as container_held:
        profile = create_synthetic_profile(root)
        # Only initializer and fixed seed write before the formal baseline.
        keeper, witness = seed_lab(root / "data/rigarus.db")
        with (
            Lease(root, maintenance=True) as lease,
            pins(
                root / "data/rigarus.db",
                observation=observation,
                role="Source",
                continuity=True,
            ) as source_held,
            pins(folder),
            ExitStack() as output_pins,
            closing(keeper),
        ):
            db = root / "data/rigarus.db"
            db_id = physical(db)
            lease_id = Image.file_id(SimpleNamespace(k=lease.api, handle=lease.handle))
            deadline = monotonic() + 30
            session = str(uuid4())
            owner_check = output_pins.enter_context(_owner(session, init))
            content = _Content(container, root, folder, output_pins)
            content.seal(root / "c0-synthetic-profile.json")

            def record(path, value):
                sealed_json(path, value)
                if path.parent == folder:
                    content.issue(path.name, phase)
                content.seal(path, expected_sha=sha(value))

            record(
                container / "lab-registration.json",
                dict(
                    format=FORMAT,
                    original=init,
                    profile_id=profile,
                    db_id=db_id,
                    runtime=rt,
                    wal=witness,
                ),
            )
            c = sqlite3.connect(
                db.as_uri() + "?mode=rw", uri=True, timeout=1, isolation_level=None
            )
            with closing(c):
                reserved = False
                begin_observed = False
                phase = "PreBegin"
                c.set_progress_handler(lambda: int(monotonic() >= deadline), 1000)

                def check():
                    observation.start(phase, begin_observed, reserved)
                    parent.check()
                    owner_check(session, init)
                    if reserved:
                        require(
                            c.in_transaction
                            and c.execute("PRAGMA foreign_keys").fetchone() == (0,)
                            and c.execute("PRAGMA query_only").fetchone() == (0,),
                            "S3_RESERVATION_LOST",
                        )
                    require(monotonic() < deadline, "S3_SESSION_EXPIRED")
                    content.check(phase)
                    try:
                        require(
                            _identity_matches(
                                container_held, source_held, db, db_id, observation
                            ),
                            "S3_IDENTITY_LOST",
                        )
                    except Exception as error:
                        _attach_identity(error, observation)
                        raise
                    require(
                        lease.handle
                        and Image.file_id(
                            SimpleNamespace(k=lease.api, handle=lease.handle)
                        )
                        == lease_id,
                        "S3_LEASE_LOST",
                    )

                for pragma, expected in (
                    ("foreign_keys=OFF", 0),
                    ("query_only=OFF", 0),
                    ("ignore_check_constraints=OFF", 0),
                    ("writable_schema=OFF", 0),
                    ("synchronous=FULL", 2),
                ):
                    require(not c.in_transaction, "S3_POLICY_IN_TRANSACTION")
                    c.execute("PRAGMA " + pragma)
                    require(
                        c.execute("PRAGMA " + pragma.split("=")[0]).fetchone()
                        == (expected,),
                        "S3_POLICY_READBACK",
                    )
                require(
                    c.execute("PRAGMA journal_mode").fetchone() == ("wal",),
                    "S3_WAL_REQUIRED",
                )
                check()
                c.execute("BEGIN IMMEDIATE")
                reserved = True
                begin_observed = True
                phase = "PostBegin"
                try:
                    check()
                    require(
                        c.in_transaction
                        and c.execute("PRAGMA foreign_keys").fetchone() == (0,),
                        "S3_RESERVATION",
                    )
                    old_schema, found = validate(c)
                    require(
                        found == profile and old_schema is SCHEMA21,
                        "S3_SOURCE_IDENTITY",
                    )
                    phase = "BaselineDigest"
                    baseline = logical_digest(c, deadline=deadline, check=check)
                    require(baseline == witness["baseline_digest"], "S3_SOURCE_CHANGED")
                    before, objects, before_meta = (
                        snapshot(c),
                        schema_rows(c),
                        metadata(c),
                    )
                    steps = plan(objects)
                    original_seq = c.execute(
                        "SELECT seq FROM sqlite_sequence WHERE name='Employees'"
                    ).fetchall()
                    record(
                        folder / "started.json",
                        dict(
                            format=FORMAT,
                            session_id=session,
                            request_id=init["request_id"],
                            profile_id=profile,
                            source_digest=baseline,
                            plan_sha256=sha(steps),
                        ),
                    )
                    phase = "SafetyPoint"
                    safety = folder / "safety.sqlite"
                    with safety.open("xb") as creator:
                        created = os.fstat(creator.fileno())
                        output_pins.enter_context(pins(safety))
                        content.issue("safety.sqlite", phase)
                        require(
                            physical(safety) == [created.st_dev, created.st_ino],
                            "S3_SAFETY_IDENTITY",
                        )
                    with (
                        closing(
                            sqlite3.connect(
                                db.as_uri() + "?mode=ro", uri=True, timeout=1
                            )
                        ) as reader,
                        closing(sqlite3.connect(safety)) as target,
                    ):
                        reader.execute("PRAGMA foreign_keys=ON")
                        reader.execute("PRAGMA query_only=ON")
                        reader.execute("BEGIN")
                        require(
                            verified_copy(
                                reader, target, deadline=deadline, check=check
                            )
                            == baseline,
                            "S3_SAFETY_COPY",
                        )
                    with safety.open("rb+") as stream:
                        os.fsync(stream.fileno())
                        safety_sha = hashlib.file_digest(stream, "sha256").hexdigest()
                    with closing(
                        sqlite3.connect(
                            safety.as_uri() + "?mode=ro&immutable=1", uri=True
                        )
                    ) as verifier:
                        require(
                            validate(verifier)[1] == profile
                            and logical_digest(verifier, deadline=deadline, check=check)
                            == baseline,
                            "S3_SAFETY_VERIFY",
                        )
                    content.seal(safety, expected_sha=safety_sha)
                    record(
                        folder / "safety.json",
                        dict(
                            sha256=safety_sha,
                            logical_sha256=baseline,
                            request_id=init["request_id"],
                        ),
                    )
                    _source_unchanged(c, profile, baseline, deadline, check)
                    # Exact one construction, no COMMIT or automatic retry.
                    phase = "Rebuild"
                    for position, statement in enumerate(steps["statements"]):
                        check()
                        c.execute(statement)
                        if position == 7:
                            for t in TABLES:
                                selected = "rowid,*" if t in TABLES[1:] else "*"
                                copied = sorted(
                                    repr(tuple(r))
                                    for r in c.execute(
                                        f'SELECT {selected} FROM "s3_new_{t}"'
                                    )
                                )
                                require(copied == before[t], "S3_COPY_MISMATCH")
                    c.execute(steps["sequence_sql"][0])
                    if original_seq:
                        require(len(original_seq) == 1, "S3_SEQUENCE_DUPLICATE")
                        c.execute(steps["sequence_sql"][1], original_seq[0])
                    c.execute(steps["marker_sql"], steps["marker_values"])
                    phase = "CandidateVerify"
                    check()
                    after_objects, after_meta, candidate_rows = (
                        schema_rows(c),
                        metadata(c),
                        snapshot(c),
                    )
                    require(set(before) == set(candidate_rows), "S3_TABLES_CHANGED")
                    for t in before:
                        if t != "__EFMigrationsHistory":
                            require(
                                before[t] == candidate_rows[t],
                                "S3_ORIGINAL_ROWS_CHANGED",
                            )
                    require(
                        candidate_rows["__EFMigrationsHistory"]
                        == sorted(
                            before["__EFMigrationsHistory"]
                            + [repr(tuple(steps["marker_values"]))]
                        ),
                        "S3_HISTORY_DIFF",
                    )
                    old_map = {(r[0], r[1]): r for r in objects}
                    new_map = {(r[0], r[1]): r for r in after_objects}
                    require(old_map.keys() == new_map.keys(), "S3_OBJECT_SET_CHANGED")
                    for key in old_map:
                        if key not in {("table", t) for t in TABLES}:
                            require(
                                old_map[key] == new_map[key],
                                "S3_UNEXPECTED_OBJECT_CHANGE",
                            )
                    for t in TABLES:
                        expected = [list(row) for row in before_meta[t]["columns"]]
                        for row in expected:
                            if row[1] == "HomeCrewId":
                                row[3] = 0
                        require(
                            expected == [list(row) for row in after_meta[t]["columns"]],
                            "S3_NULLABILITY_DIFF",
                        )
                        require(
                            before_meta[t]["foreign_keys"]
                            == after_meta[t]["foreign_keys"]
                            and before_meta[t]["indexes"] == after_meta[t]["indexes"],
                            "S3_CONSTRAINT_DIFF",
                        )
                    require(
                        c.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
                        and not c.execute("PRAGMA foreign_key_check").fetchall(),
                        "S3_CANDIDATE_INVALID",
                    )
                    candidate = dict(
                        format=FORMAT,
                        status="UNFROZEN",
                        schema_label="N-unfrozen",
                        migration_id=MIGRATION,
                        application_version="0.1.0",
                        minimum_reader_capability=CAPABILITY,
                        source_schema_sha256=SCHEMA21.sha256,
                        target_schema_sha256=hashlib.sha256(
                            repr(after_objects).encode()
                        ).hexdigest(),
                        ordered_plan_sha256=sha(steps),
                        history=[
                            r[0]
                            for r in c.execute(
                                "SELECT MigrationId FROM __EFMigrationsHistory ORDER BY MigrationId"
                            )
                        ],
                        objects=after_objects,
                        target_metadata=after_meta,
                        plan=steps,
                        migration_allowed=False,
                        preparation_allowed=False,
                        verified_quiescent=False,
                    )
                    record(folder / "candidate.json", json.loads(json.dumps(candidate)))
                    candidate_sha = image_identity(folder / "candidate.json")["sha256"]
                    proposed_digest = logical_digest(c, deadline=deadline, check=check)
                finally:
                    if c.in_transaction:
                        c.execute("ROLLBACK")
                    reserved = False
                c.execute("PRAGMA foreign_keys=ON")
                require(
                    c.execute("PRAGMA foreign_keys").fetchone() == (1,), "S3_FK_RESTORE"
                )
                phase = "RollbackVerify"
                require(
                    logical_digest(c, deadline=deadline, check=check) == baseline
                    and snapshot(c) == before
                    and validate(c)[1] == profile,
                    "S3_ROLLBACK_MISMATCH",
                )
                c.close()
                phase = "PostRollbackRead"
                with closing(
                    sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=1)
                ) as audit:
                    audit.set_progress_handler(
                        lambda: int(monotonic() >= deadline), 1000
                    )
                    audit.execute("PRAGMA foreign_keys=ON")
                    audit.execute("PRAGMA query_only=ON")
                    audit.execute("BEGIN")
                    require(
                        validate(audit)[1] == profile
                        and logical_digest(audit, deadline=deadline, check=check)
                        == baseline
                        and snapshot(audit) == before,
                        "S3_INDEPENDENT_ROLLBACK_AUDIT",
                    )
                phase = "FinalObservation"
                check()
                result = dict(
                    format=FORMAT,
                    request_id=init["request_id"],
                    session_id=session,
                    profile_id=profile,
                    db_id=db_id,
                    outcome="DescriptorObservedThenRolledBack",
                    descriptor_status="UNFROZEN",
                    candidate_sha256=candidate_sha,
                    source_digest=baseline,
                    final_digest=baseline,
                    proposed_digest=proposed_digest,
                    safety_sha256=safety_sha,
                    plan_sha256=sha(steps),
                    target_schema_sha256=candidate["target_schema_sha256"],
                    runtime=rt,
                    commit_count=0,
                    original_data_preserved=True,
                    migration_allowed=False,
                    preparation_allowed=False,
                    verified_quiescent=False,
                )
                record(folder / "result.json", result)
                check()
                return result


def cli():
    try:
        require(
            os.environ.get("RIGARUS_S3_DESCRIPTOR_TEST") == "1",
            "S3_DESCRIPTOR_DISABLED",
        )
        stop = threading.Event()
        pipe = LabPipe(stop)
        init = request(pipe.line(monotonic() + 5))
        rt = runtime()
        parent = Parent(init["parent_pid"], init["parent_created"])
        try:
            result = construct(init, rt, parent)
        finally:
            parent.close()
        code = 0
    except (
        ValueError,
        OSError,
        sqlite3.Error,
        KeyError,
        TypeError,
        RecursionError,
    ) as error:
        # Finite codes only; no payload/path or implied rollback claim on error.
        import re

        message = str(error)
        result = dict(
            format=FORMAT,
            outcome="Blocked",
            reason=message
            if re.fullmatch("[A-Z][A-Z0-9_]{1,80}", message)
            else "S3_SOURCE_OR_RESULT_UNPROVEN",
            migration_allowed=False,
            preparation_allowed=False,
            verified_quiescent=False,
        )
        observed = getattr(error, "s3_identity_observation", None)
        if type(observed) is dict and observed:
            result["identity_observation"] = observed
        code = 2
    output = LabOutput()
    try:
        output.send(canonical(result) + b"\n", monotonic() + 1)
    except (ValueError, OSError, sqlite3.Error):
        code = 2
    finally:
        if not output.close():
            code = 2
    return code
