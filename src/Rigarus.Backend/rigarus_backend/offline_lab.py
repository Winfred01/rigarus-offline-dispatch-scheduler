"""S2 runtime preflight only. No Profile construction or maintenance authority."""

import ctypes
import hashlib
import json
import os
import platform
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import _sqlite3

from .backup_build import build_commit
from .backup_paths import ordinary
from .compatibility import require

FORMAT = "rigarus-offline-lab-runtime-v1"
REFERENCE = "https://www.sqlite.org/wal.html"


def patched_wal_runtime(version):
    """Official WAL-reset fixes, not a general SQLite security certification."""
    require(
        isinstance(version, str) and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version),
        "S2_RUNTIME_VERSION_UNKNOWN",
    )
    parts = tuple(map(int, version.split(".")))
    return (
        parts >= (3, 51, 3)
        or (3, 50, 7) <= parts < (3, 51, 0)
        or (3, 44, 6) <= parts < (3, 45, 0)
    )


def image_identity(path):
    path = Path(path)
    before = ordinary(path)
    require(0 < before.st_size <= 64 * 1024 * 1024, "S2_IMAGE_LIMIT")
    with path.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    after = ordinary(path)
    require(
        (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
        == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns),
        "S2_IMAGE_CHANGED",
    )
    return dict(name=path.name, size=after.st_size, sha256=sha)


def loaded_sqlite():
    """Inspect this process only; never load/switch/install another Runtime."""
    require(os.name == "nt", "S2_WINDOWS_RUNTIME_REQUIRED")
    from ctypes import wintypes as w

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel.GetCurrentProcess.restype = w.HANDLE
    psapi.EnumProcessModules.argtypes = [
        w.HANDLE,
        ctypes.POINTER(w.HMODULE),
        w.DWORD,
        ctypes.POINTER(w.DWORD),
    ]
    kernel.GetModuleFileNameW.argtypes = [w.HMODULE, w.LPWSTR, w.DWORD]
    modules = (w.HMODULE * 512)()
    needed = w.DWORD()
    require(
        psapi.EnumProcessModules(
            kernel.GetCurrentProcess(),
            modules,
            ctypes.sizeof(modules),
            ctypes.byref(needed),
        )
        and needed.value <= ctypes.sizeof(modules),
        "S2_MODULE_INVENTORY_UNKNOWN",
    )
    matches = []
    for handle in modules[: needed.value // ctypes.sizeof(w.HMODULE)]:
        buffer = ctypes.create_unicode_buffer(32768)
        length = kernel.GetModuleFileNameW(handle, buffer, len(buffer))
        require(0 < length < len(buffer), "S2_MODULE_PATH_UNKNOWN")
        path = Path(buffer.value)
        if path.name.lower() == "sqlite3.dll":
            matches.append((handle, path))
    require(len(matches) == 1, "S2_SQLITE_MODULE_AMBIGUOUS")
    handle, path = matches[0]
    # Passing the already-loaded handle does not call LoadLibrary.
    library = ctypes.CDLL(str(path), handle=handle)
    library.sqlite3_libversion.restype = ctypes.c_char_p
    library.sqlite3_sourceid.restype = ctypes.c_char_p
    return (
        library.sqlite3_libversion().decode("ascii"),
        library.sqlite3_sourceid().decode("ascii"),
        image_identity(path),
    )


def runtime_report():
    require(os.environ.get("RIGARUS_S2_TEST") == "1", "S2_TEST_SCOPE_CLOSED")
    # No disk database, Profile, URI, SQL or path comes from a caller.
    with closing(sqlite3.connect(":memory:")) as connection:
        version, source = connection.execute(
            "SELECT sqlite_version(), sqlite_source_id()"
        ).fetchone()
    dll_version, dll_source, dll = loaded_sqlite()
    require(
        version == sqlite3.sqlite_version == dll_version and source == dll_source,
        "S2_RUNTIME_BINDING_MISMATCH",
    )
    require(
        re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d [a-f0-9]{40,64}", source),
        "S2_SOURCE_ID_UNKNOWN",
    )
    patched = patched_wal_runtime(version)
    return dict(
        format=FORMAT,
        scope="FreshOfflineLabOnly",
        component="RuntimePreflightOnly",
        evidence_layer="PackagedSidecar"
        if getattr(sys, "frozen", False)
        else "SourcePython",
        build_commit=build_commit(),
        application_version="0.1.0",
        process_id=os.getpid(),
        windows_version=platform.version(),
        machine=platform.machine(),
        sqlite_version=version,
        sqlite_source_id=source,
        sqlite_module=dll,
        sqlite_extension=image_identity(_sqlite3.__file__),
        executable=image_identity(sys.executable),
        wal_reset_patch="RecognizedPatchedVersion" if patched else "BlockedUnpatched",
        runtime_gate="PatchRecognizedOnly" if patched else "Blocked",
        reference=REFERENCE,
        database_opened="MemoryOnly",
        profile_created=False,
        held_session_created=False,
        lab_evidence_held=False,
        physical_store_verified=False,
        preparation_allowed=False,
        migration_allowed=False,
        verified_quiescent=False,
    )


def cli():
    try:
        report = runtime_report()
        print(json.dumps(report, separators=(",", ":")))
        return 0 if report["runtime_gate"] == "PatchRecognizedOnly" else 2
    except (OSError, ValueError, sqlite3.Error, AttributeError, UnicodeError):
        # No raw path, payload, exception chain, or inferred positive state.
        print(
            json.dumps(
                dict(
                    format=FORMAT,
                    scope="FreshOfflineLabOnly",
                    component="RuntimePreflightOnly",
                    runtime_gate="Blocked",
                    reason="S2_RUNTIME_OR_SCOPE_UNPROVEN",
                    preparation_allowed=False,
                    migration_allowed=False,
                    verified_quiescent=False,
                    lab_evidence_held=False,
                ),
                separators=(",", ":"),
            )
        )
        return 2
