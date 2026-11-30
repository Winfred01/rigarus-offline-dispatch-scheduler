"""New synthetic-lab authority and process admission, separate from Draft recovery."""

import ctypes
import hashlib
import json
import os
import re
import threading
from contextlib import contextmanager, ExitStack
from pathlib import Path
from uuid import UUID

from .backup_paths import ordinary, pin

_leases = {}
_mutex = threading.Lock()
FLAG = "RIGARUS_DATABASE_RECOVERY_TEST"


class RecoveryError(ValueError):
    pass


def require(ok, code="RECOVERY_BLOCKED"):
    if not ok:
        raise RecoveryError(code)


def uid(value):
    require(isinstance(value, str) and str(UUID(value)) == value, "INVALID_IDENTITY")
    return value


def sha(value):
    require(
        isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value), "INVALID_PROOF"
    )
    return value


def exact(value, keys):
    require(type(value) is dict and set(value) == set(keys), "INVALID_RECOVERY_RECORD")
    return value


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "DUPLICATE_RECOVERY_FIELD")
        obj[key] = value
    return obj


def read_json(path, limit=65536):
    with directories(path.parent), pin(path, immutable=True), path.open("rb") as f:
        raw = f.read(limit + 1)
    require(len(raw) <= limit, "RECOVERY_RECORD_LIMIT")
    return json.loads(
        raw, object_pairs_hook=unique, parse_constant=lambda _: require(False)
    )


@contextmanager
def directories(root):
    root = root.absolute()
    require(
        ".." not in root.parts and not str(root).startswith(("\\\\", "//")),
        "PATH_UNSAFE",
    )
    with ExitStack() as stack:
        for p in reversed([root, *root.parents]):
            stack.enter_context(pin(p, directory=True))
        yield


class Scope:
    """Paths derive only from fixed registry UUIDs, never renderer paths."""

    def __init__(self, root, *, commit, enabled):
        require(enabled is True, "SYNTHETIC_DATABASE_RECOVERY_CLOSED")
        self.root = Path(root).absolute()
        require(self.root.parent.name == "profiles", "UNREGISTERED_RECOVERY_ROOT")
        self.source_id = uid(self.root.name)
        self.lab = self.root.parent.parent
        with directories(self.lab):
            data = read_json(self.lab / "lab.json", 8192)
            exact(data, ("format", "lab_id", "build_commit", "synthetic_only", "roots"))
            require(
                data["format"] == "rigarus-synthetic-db-lab-v1"
                and data["synthetic_only"] is True
            )
            self.lab_id = uid(data["lab_id"])
            require(
                data["build_commit"] == commit and re.fullmatch("[a-f0-9]{40}", commit),
                "UNSUPPORTED_RECOVERY_BUILD",
            )
            self.commit = commit
            require(
                type(data["roots"]) is list and 2 <= len(data["roots"]) <= 4,
                "LAB_LIMIT",
            )
            self.roots = {}
            for row in data["roots"]:
                exact(row, ("root_id", "profile_id", "label"))
                key = uid(row["root_id"])
                require(
                    key not in self.roots and uid(row["profile_id"]), "INVALID_IDENTITY"
                )
                require(
                    isinstance(row["label"], str)
                    and re.fullmatch(r"Synthetic [A-Za-z0-9 _-]{1,40}", row["label"]),
                    "INVALID_LABEL",
                )
                self.roots[key] = row
            require(
                len({r["profile_id"] for r in self.roots.values()}) == len(self.roots),
                "DUPLICATE_LAB_LINEAGE",
            )
            require(self.source_id in self.roots, "UNREGISTERED_RECOVERY_ROOT")
            for key in self.roots:
                self.validate_root(key)

    def path(self, root_id):
        require(uid(root_id) in self.roots, "UNREGISTERED_RECOVERY_TARGET")
        return self.lab / "profiles" / root_id

    def db(self, root_id):
        return self.path(root_id) / "data" / "rigarus.db"

    def validate_root(self, root_id):
        root = self.path(root_id)
        with directories(root):
            marker = read_json(root / "synthetic-root.json", 2048)
            require(
                marker
                == dict(
                    format="rigarus-synthetic-db-root-v1",
                    lab_id=self.lab_id,
                    root_id=root_id,
                    original_profile_id=self.roots[root_id]["profile_id"],
                    synthetic_only=True,
                    fresh_fixture=True,
                ),
                "ROOT_CERTIFICATE_MISMATCH",
            )
            with pin(root / "data", directory=True):
                pass

    def clean_external(self, root_id):
        """Only registered fresh roots. Never searches any parent or D10 scene."""
        root = self.path(root_id)
        for p in (root / "attachments", root / "data" / "draft-recovery"):
            if p.exists() or p.is_symlink():
                with pin(p, directory=True):
                    require(
                        next(p.iterdir(), None) is None,
                        "EXTERNAL_RECOVERY_OR_ATTACHMENT_UNSUPPORTED",
                    )


class Lease:
    def __init__(self, root, *, maintenance=False):
        self.root = Path(root).absolute()
        self.maintenance = maintenance
        self.handle = None

    def __enter__(self):
        require(os.name == "nt", "NTFS_WINDOWS_REQUIRED")
        from ctypes import wintypes as w

        with directories(self.root):
            p = self.root / "database-access.guard"
            if p.exists():
                require(ordinary(p).st_size == 0, "UNKNOWN_ADMISSION_GUARD")
            api = ctypes.WinDLL("kernel32", use_last_error=True)
            api.CreateFileW.argtypes = [
                w.LPCWSTR,
                w.DWORD,
                w.DWORD,
                ctypes.c_void_p,
                w.DWORD,
                w.DWORD,
                w.HANDLE,
            ]
            api.CreateFileW.restype = w.HANDLE
            self.handle = api.CreateFileW(
                str(p), 0xC0000000, 0, None, 4, 0x200000, None
            )
            if self.handle == ctypes.c_void_p(-1).value:
                self.handle = None
                raise RecoveryError("PROFILE_IN_USE")
            self.api = api
            with _mutex:
                _leases[str(self.root)] = (os.getpid(), self.maintenance)
        return self

    def __exit__(self, *_):
        if self.handle is not None:
            from ctypes import wintypes as w

            self.api.CloseHandle.argtypes = [w.HANDLE]
            with _mutex:
                _leases.pop(str(self.root), None)
            self.api.CloseHandle(self.handle)
            self.handle = None


def registered_root(path):
    path = Path(path).absolute()
    if path.name != "rigarus.db" or path.parent.name != "data":
        return None
    root = path.parent.parent
    if root.parent.name == "profiles" and (root.parent.parent / "lab.json").exists():
        return root
    return None


def assert_write_admission(path):
    root = registered_root(path)
    if root is None:
        return
    with _mutex:
        lease = _leases.get(str(root))
    require(
        lease is not None and lease[0] == os.getpid(), "RECOVERY_ADMISSION_REQUIRED"
    )
    if not lease[1]:
        require(
            not (root / "db-recovery" / "current.json").exists(),
            "DATABASE_RECOVERY_REQUIRED",
        )


def assert_initialization_allowed(path):
    root = Path(path).absolute().parent.parent
    require(
        not (root / "db-recovery" / "current.json").exists(),
        "DATABASE_RECOVERY_REQUIRED",
    )
    if registered_root(path) is not None:
        require(Path(path).is_file(), "REGISTERED_DATABASE_MISSING")
        assert_write_admission(path)
