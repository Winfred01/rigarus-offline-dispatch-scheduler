"""Developer-only patched lab bundle. Never changes host/default Runtime."""

import argparse
import ctypes
import hashlib
import io
import json
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import urllib.parse
import urllib.request
import zipfile
from contextlib import ExitStack
from pathlib import Path
from time import monotonic

# Direct invocation from tests/ still resolves the checked-out backend.
BACKEND = Path(__file__).absolute().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from rigarus_backend.backup_paths import ordinary, pin  # noqa: E402 - direct script bootstrap

ROOT = BACKEND.parent.parent
SOURCE = ROOT / "artifacts/sidecar/Rigarus.Sidecar"
LAB = ROOT / "artifacts/sqlite-lab-runtime"
FORMAT = "rigarus-sqlite-lab-runtime-v1"
VERSION = "3.54.1"
SOURCE_ID = (
    "2026-10-16 14:45:20 "
    "555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76"
)
URL = "https://www.sqlite.org/2026/sqlite-dll-win-x64-3540100.zip"
SIZE = 1450919
SHA3 = "c2d09c8babb9399277055c057c97a53f1ffd7c5f11d0c1f2118ffdfa39f2daa4"
DLL = "_internal/sqlite3.dll"
MANIFEST = "runtime-manifest.json"


def require(value, code):
    if not value:
        raise ValueError(code)


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "R0_DUPLICATE_JSON")
        result[key] = value
    return result


def read_record(path):
    with pin(path, immutable=True), path.open("rb") as stream:
        raw = stream.read(65537)
    require(len(raw) <= 65536, "R0_RECORD_LIMIT")
    return json.loads(raw, object_pairs_hook=unique)


def write_new(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    with pin(path, immutable=True):
        require(path.read_bytes() == raw, "R0_READBACK")


def fingerprint(catalog):
    return hashlib.sha256(canonical(catalog)).hexdigest()


def catalog(root, *, holds=None):
    """Finite, pinned ordinary files only; no traversal into junctions."""
    entries = {}
    total = 0
    visited = 0
    deadline = monotonic() + 30
    with ExitStack() as local:
        stack = holds if holds is not None else local
        for ancestor in reversed([root, *root.parents]):
            stack.enter_context(pin(ancestor, directory=True))
        todo = [root]
        while todo:
            folder = todo.pop()
            for path in folder.iterdir():
                visited += 1
                require(visited <= 1024 and monotonic() < deadline, "R0_BUNDLE_LIMIT")
                metadata = path.lstat()
                require(
                    not stat.S_ISLNK(metadata.st_mode)
                    and not getattr(metadata, "st_file_attributes", 0) & 0x400,
                    "R0_REPARSE",
                )
                relative = path.relative_to(root).as_posix()
                require(len(path.relative_to(root).parts) <= 16, "R0_DEPTH")
                if path.is_dir():
                    stack.enter_context(pin(path, directory=True))
                    todo.append(path)
                    continue
                ordinary(path)
                require(
                    path.suffix.lower()
                    in {".dll", ".exe", ".json", ".pyd", ".txt", ".zip"}
                    or path.name
                    in {
                        "INSTALLER",
                        "METADATA",
                        "RECORD",
                        "REQUESTED",
                        "WHEEL",
                        "LICENSE",
                    },
                    "R0_UNEXPECTED_DATA",
                )
                require(
                    path.suffix.lower() != ".zip"
                    or relative == "_internal/base_library.zip",
                    "R0_UNEXPECTED_DATA",
                )
                require(
                    path.suffix.lower() != ".json"
                    or relative == "_internal/rigarus-build.json",
                    "R0_UNEXPECTED_DATA",
                )
                require(
                    path.suffix.lower()
                    not in {
                        ".db",
                        ".sqlite",
                        ".sqlite3",
                        ".bak",
                        ".log",
                        ".docx",
                        ".xlsx",
                        ".pdf",
                        ".csv",
                    },
                    "R0_UNEXPECTED_DATA",
                )
                total += metadata.st_size
                require(total <= 256 * 1024 * 1024, "R0_BUNDLE_LIMIT")
                stack.enter_context(pin(path, immutable=True))
                with path.open("rb") as stream:
                    entries[relative] = dict(
                        size=metadata.st_size,
                        sha256=hashlib.file_digest(stream, "sha256").hexdigest(),
                    )
                require(path.stat().st_size == metadata.st_size, "R0_SOURCE_CHANGED")
    return entries


def check_source(source, commit, *, holds=None):
    require(re.fullmatch("[0-9a-f]{40}", commit), "R0_BUILD_UNKNOWN")
    require(
        {p.name for p in source.iterdir()} == {"Rigarus.Sidecar.exe", "_internal"},
        "R0_BUNDLE_ROOT",
    )
    before = catalog(source, holds=holds)
    require(DLL in before, "R0_SOURCE_DLL_MISSING")
    require(
        read_record(source / "_internal/rigarus-build.json")
        == dict(application_version="0.1.0", build_commit=commit),
        "R0_BUILD_MISMATCH",
    )
    return before


def archive_dll(raw):
    require(len(raw) == SIZE, "R0_ARCHIVE_SIZE")
    require(hashlib.sha3_256(raw).hexdigest() == SHA3, "R0_ARCHIVE_HASH")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        require(
            len(members) == 2
            and {item.filename for item in members} == {"sqlite3.dll", "sqlite3.def"},
            "R0_ARCHIVE_MEMBERS",
        )
        for item in members:
            require(
                not item.flag_bits & 1
                and not stat.S_ISLNK(item.external_attr >> 16)
                and item.file_size <= 8 * 1024 * 1024,
                "R0_ARCHIVE_UNSAFE",
            )
        payload = archive.read("sqlite3.dll")
    require(len(payload) >= 128 and payload[:2] == b"MZ", "R0_PE")
    offset = struct.unpack_from("<I", payload, 60)[0]
    require(
        offset <= len(payload) - 6
        and payload[offset : offset + 4] == b"PE" + bytes(2)
        and struct.unpack_from("<H", payload, offset + 4)[0] == 0x8664,
        "R0_AMD64_REQUIRED",
    )
    return payload


class PinnedRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, newurl):
        target = urllib.parse.urlparse(newurl)
        require(
            target.scheme == "https"
            and target.hostname in ("sqlite.org", "www.sqlite.org")
            and target.path == urllib.parse.urlparse(URL).path,
            "R0_DOWNLOAD_ORIGIN",
        )
        return super().redirect_request(
            request, response, code, message, headers, newurl
        )


def open_archive(request):
    return urllib.request.build_opener(PinnedRedirect()).open(request, timeout=3)


def download(path):
    request = urllib.request.Request(URL, headers={"User-Agent": "Rigarus-R0-lab"})
    deadline = monotonic() + 30
    with open_archive(request) as response:
        final = urllib.parse.urlparse(response.url)
        require(
            final.scheme == "https"
            and final.hostname in ("sqlite.org", "www.sqlite.org")
            and final.path == urllib.parse.urlparse(URL).path,
            "R0_DOWNLOAD_ORIGIN",
        )
        with path.open("xb") as stream:
            total = 0
            while chunk := response.read(65536):
                total += len(chunk)
                require(total <= SIZE and monotonic() < deadline, "R0_DOWNLOAD_LIMIT")
                stream.write(chunk)
            stream.flush()
            os.fsync(stream.fileno())
    return path.read_bytes()


def build(source, destination, commit):
    require(os.environ.get("RIGARUS_SQLITE_LAB_BUILD") == "1", "R0_TEST_SCOPE_CLOSED")
    with ExitStack() as holds:
        before = check_source(source, commit, holds=holds)
        return _build_pinned(source, destination, commit, before)


def _build_pinned(source, destination, commit, before):
    require(
        shutil.disk_usage(destination.parent).free
        > sum(row["size"] for row in before.values()) + SIZE + 256 * 1024 * 1024,
        "R0_STORAGE_BUDGET",
    )
    destination.mkdir()  # No adoption, overwrite, retry or cleanup.
    raw = download(destination / "sqlite-runtime.zip")
    payload = archive_dll(raw)
    bundle = destination / "Rigarus.Sidecar"
    bundle.mkdir()
    for relative in sorted(before):
        if relative == DLL:
            continue
        target = bundle / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with pin(source / relative, immutable=True):
            write_new(target, (source / relative).read_bytes())
    write_new(bundle / DLL, payload)
    expected = before | {
        DLL: dict(size=len(payload), sha256=hashlib.sha256(payload).hexdigest())
    }
    require(catalog(bundle) == expected, "R0_COPY_MISMATCH")
    require(catalog(source) == before, "R0_DEFAULT_CHANGED")
    record = dict(
        format=FORMAT,
        lab_only=True,
        application_version="0.1.0",
        build_commit=commit,
        sqlite_version=VERSION,
        sqlite_source_id=SOURCE_ID,
        official_url=URL,
        archive_sha3_256=SHA3,
        archive_sha256=hashlib.sha256(raw).hexdigest(),
        archive_size=SIZE,
        original_catalog=before,
        lab_catalog=expected,
        migration_allowed=False,
        preparation_allowed=False,
        verified_quiescent=False,
    )
    write_new(destination / MANIFEST, canonical(record))
    return record


def verify(source, destination, commit):
    record = read_record(destination / MANIFEST)
    keys = {
        "format",
        "lab_only",
        "application_version",
        "build_commit",
        "sqlite_version",
        "sqlite_source_id",
        "official_url",
        "archive_sha3_256",
        "archive_sha256",
        "archive_size",
        "original_catalog",
        "lab_catalog",
        "migration_allowed",
        "preparation_allowed",
        "verified_quiescent",
    }
    require(
        set(record) == keys
        and record["format"] == FORMAT
        and record["lab_only"] is True
        and record["application_version"] == "0.1.0"
        and record["build_commit"] == commit
        and record["sqlite_version"] == VERSION
        and record["sqlite_source_id"] == SOURCE_ID
        and record["official_url"] == URL
        and record["archive_sha3_256"] == SHA3
        and type(record["archive_size"]) is int
        and record["archive_size"] == SIZE
        and all(
            record[key] is False
            for key in (
                "migration_allowed",
                "preparation_allowed",
                "verified_quiescent",
            )
        ),
        "R0_MANIFEST",
    )
    with pin(destination, directory=True):
        require(
            {p.name for p in destination.iterdir()}
            == {"Rigarus.Sidecar", "sqlite-runtime.zip", MANIFEST},
            "R0_UNKNOWN_LAB_FILES",
        )
        with pin(destination / "sqlite-runtime.zip", immutable=True):
            with (destination / "sqlite-runtime.zip").open("rb") as stream:
                raw = stream.read(SIZE + 1)
        payload = archive_dll(raw)
        require(
            hashlib.sha256(raw).hexdigest() == record["archive_sha256"],
            "R0_ARCHIVE_HASH",
        )
        before = check_source(source, commit)
        require(
            canonical(before) == canonical(record["original_catalog"]),
            "R0_DEFAULT_CHANGED",
        )
        expected = before | {
            DLL: dict(size=len(payload), sha256=hashlib.sha256(payload).hexdigest())
        }
        require(
            canonical(record["lab_catalog"]) == canonical(expected)
            and catalog(destination / "Rigarus.Sidecar") == expected,
            "R0_LAB_CHANGED",
        )
    return record


def check_package(record):
    import offline_lab_runtime_probe
    import unittest

    bundle = LAB / "Rigarus.Sidecar"
    executable = bundle / "Rigarus.Sidecar.exe"
    sha = record["lab_catalog"]["Rigarus.Sidecar.exe"]["sha256"]
    result = offline_lab_runtime_probe.probe(executable, sha, record["build_commit"])
    measured = result["observations"][0]["report"]
    require(
        measured["runtime_gate"] == "PatchRecognizedOnly"
        and measured["sqlite_version"] == VERSION
        and measured["sqlite_source_id"] == SOURCE_ID
        and measured["sqlite_module"]["sha256"] == record["lab_catalog"][DLL]["sha256"],
        "R0_LOADED_RUNTIME_MISMATCH",
    )
    print(json.dumps(result, separators=(",", ":")), flush=True)
    os.environ["RIGARUS_SIDECAR_TEST_EXE"] = str(executable)
    suite = unittest.defaultTestLoader.loadTestsFromName("test_sidecar.SidecarTests")
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


def check_source_runtime(record):
    require(
        "sqlite3" not in sys.modules and "_sqlite3" not in sys.modules,
        "R0_SQLITE_ALREADY_LOADED",
    )
    library = ctypes.CDLL(str(LAB / "Rigarus.Sidecar" / DLL))
    # Keep the native reference until the driver exits; never touch host DLLs.
    require(library._handle, "R0_RUNTIME_LOAD_FAILED")
    bind_source_children()
    from rigarus_backend.offline_lab import runtime_report
    import unittest

    os.environ["RIGARUS_S2_TEST"] = "1"
    measured = runtime_report()
    require(
        measured["sqlite_version"] == VERSION
        and measured["sqlite_source_id"] == SOURCE_ID
        and measured["sqlite_module"]["sha256"] == record["lab_catalog"][DLL]["sha256"],
        "R0_SOURCE_BINDING_MISMATCH",
    )
    print(json.dumps(measured, separators=(",", ":")), flush=True)
    suite = unittest.TestSuite()
    for name in (
        "test_offline_lab",
        "test_compatibility",
        "test_maintenance_attestation",
        "test_safe_backup",
        "test_safe_backup_api",
    ):
        suite.addTests(unittest.defaultTestLoader.loadTestsFromName(name))
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


def bind_source_children():
    # This test driver only: no host setting and no unrelated import roots.
    os.environ["PYTHONPATH"] = str(BACKEND)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("build", "verify", "check-package", "check-source")
    )
    args = parser.parse_args()
    require(os.name == "nt", "R0_WINDOWS_REQUIRED")
    require(os.environ.get("RIGARUS_SQLITE_LAB_BUILD") == "1", "R0_TEST_SCOPE_CLOSED")
    commit = subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=True,
        timeout=3,
        creationflags=subprocess.CREATE_NO_WINDOW,
    ).stdout.strip()
    if args.action == "build":
        record = build(SOURCE, LAB, commit)
    else:
        record = verify(SOURCE, LAB, commit)
    if args.action == "check-package":
        return 0 if check_package(record) else 2
    if args.action == "check-source":
        return 0 if check_source_runtime(record) else 2
    print(
        json.dumps(
            dict(
                format=FORMAT,
                build_commit=commit,
                lab_only=True,
                sqlite_version=VERSION,
                original_catalog_sha256=fingerprint(record["original_catalog"]),
                lab_catalog_sha256=fingerprint(record["lab_catalog"]),
                archive_sha256=record["archive_sha256"],
                dll_sha256=record["lab_catalog"][DLL]["sha256"],
                migration_allowed=False,
                preparation_allowed=False,
                verified_quiescent=False,
            ),
            separators=(",", ":"),
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
