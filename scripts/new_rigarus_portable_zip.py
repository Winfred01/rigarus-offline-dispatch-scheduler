#!/usr/bin/env python3
"""#167: opt-in, file-only Windows portable ZIP staging (NOT a release).

Inputs must already be compiled. This script never builds, runs, installs,
uploads, migrates, or tests Rigarus. A valid ZIP is NOT Windows/offline UAT.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import sys
import zipfile

MAX_FILES = 2000
MAX_BYTES = 1_500_000_000
FORBIDDEN_PARTS = frozenset(
    (
        ".git",
        ".local",
        "data",
        "backups",
        "attachments",
        "imports",
        "exports",
        "logs",
        "__pycache__",
        "node_modules",
        ".venv",
        "diagnostics",
        "recovery",
        "pending",
        "receipts",
        "journals",
        "secrets",
    )
)
FORBIDDEN_SUFFIXES = (
    ".db",
    ".db-wal",
    ".db-shm",
    ".sqlite",
    ".sqlite3",
    ".sqlite-wal",
    ".sqlite-shm",
    ".sqlite3-wal",
    ".sqlite3-shm",
    ".bak",
    ".log",
    ".zip",
    ".7z",
    ".msi",
    ".msix",
    ".pem",
    ".p12",
    ".pfx",
    ".key",
    ".env",
    ".docx",
    ".xlsx",
    ".xls",
    ".csv",
    ".tsv",
    ".pdf",
    ".db-journal",
    ".sqlite-journal",
    ".sqlite3-journal",
)
FORBIDDEN_NAMES = frozenset(
    ("credentials.json", "secrets.json", "id_rsa", "id_ed25519")
)
PAYLOAD_NAME = "Rigarus Dispatch"
APP_NAME = "Rigarus Dispatch.exe"
SIDECAR_NAME = "Rigarus.Sidecar.exe"


def digest(path: Path) -> str:
    state = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            state.update(block)
    return state.hexdigest()


def guard_path(path: Path) -> None:
    """Reject existing reparse/links in any input/output ancestor."""
    for item in (path, *path.parents):
        try:
            mode = item.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(mode.st_mode) or (
            getattr(mode, "st_file_attributes", 0)
            & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
        ):
            raise ValueError("REPARSE_OR_LINK_NOT_ALLOWED")


def regular(path: Path) -> None:
    guard_path(path)
    if not path.is_file() or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("EXPECTED_REGULAR_FILE")
    if path.stat().st_nlink != 1:
        raise ValueError("HARDLINK_NOT_ALLOWED")


def pe_x64(path: Path) -> None:
    regular(path)
    with path.open("rb") as stream:
        head = stream.read(64)
        if len(head) != 64 or head[:2] != b"MZ":
            raise ValueError("NOT_WINDOWS_PE")
        offset = struct.unpack_from("<I", head, 60)[0]
        if offset < 64 or offset + 6 > path.stat().st_size:
            raise ValueError("INVALID_PE_OFFSET")
        stream.seek(offset)
        marker = stream.read(6)
        if marker[:4] != b"PE\x00\x00" or marker[4:6] != b"\x64\x86":
            raise ValueError("EXPECTED_PE_AMD64")


def safe_component(relative: Path) -> None:
    parts = relative.parts
    if (
        relative.is_absolute()
        or not parts
        or any(part in ("", ".", "..") for part in parts)
        or any(part.lower() in FORBIDDEN_PARTS for part in parts)
        or any(part.lower().endswith(FORBIDDEN_SUFFIXES) for part in parts)
        or any(
            part.lower() in FORBIDDEN_NAMES or part.lower().startswith(".env.")
            for part in parts
        )
        or any(
            part.endswith((".", " "))
            or any(c in '<>:"/\\|?*' or ord(c) < 32 for c in part)
            for part in parts
        )
        or any(
            re.fullmatch(
                r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³])",
                part.split(".", 1)[0],
                re.IGNORECASE,
            )
            for part in parts
        )
    ):
        raise ValueError("FORBIDDEN_PAYLOAD_PATH")


def files_in(directory: Path) -> list[tuple[Path, Path]]:
    guard_path(directory)
    if not directory.is_dir():
        raise ValueError("SOURCE_DIRECTORY_MISSING")
    results: list[tuple[Path, Path]] = []
    total = 0

    def walk_error(error):
        raise error

    for base, dirs, filenames in os.walk(
        directory, followlinks=False, onerror=walk_error
    ):
        parent = Path(base)
        guard_path(parent)
        for dirname in dirs:
            safe_component((parent / dirname).relative_to(directory))
            guard_path(parent / dirname)
        for filename in filenames:
            path = parent / filename
            relative = path.relative_to(directory)
            safe_component(relative)
            regular(path)
            total += path.stat().st_size
            results.append((path, relative))
            if len(results) > MAX_FILES or total > MAX_BYTES:
                raise ValueError("PACKAGE_INVENTORY_LIMIT")
    return sorted(results, key=lambda item: item[1].as_posix().casefold())


def no_case_collisions(paths: list[str]) -> None:
    seen: set[str] = set()
    directories: set[str] = set()
    prefixes: dict[str, str] = {}
    for name in paths:
        if "\\" in name or any(part in ("", ".", "..") for part in name.split("/")):
            raise ValueError("FORBIDDEN_PAYLOAD_PATH")
        safe_component(Path(name))
        folded = name.casefold()
        if folded in seen or folded in directories:
            raise ValueError("CASE_COLLISION")
        parts = name.split("/")
        for length in range(1, len(parts) + 1):
            prefix = "/".join(parts[:length])
            key = prefix.casefold()
            if key in prefixes and prefixes[key] != prefix:
                raise ValueError("CASE_COLLISION")
            prefixes[key] = prefix
            if length < len(parts):
                if key in seen:
                    raise ValueError("CASE_COLLISION")
                directories.add(key)
        seen.add(folded)


def read_version(repo: Path) -> str:
    path = repo / "src/Rigarus.Tauri/src-tauri/tauri.conf.json"
    regular(path)
    config = json.loads(path.read_text(encoding="utf-8"))
    version = config.get("version")
    bundle = config.get("bundle", {})
    if (
        not isinstance(version, str)
        or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version)
        or bundle.get("resources", {}).get(
            "../../../artifacts/sidecar/Rigarus.Sidecar/"
        )
        != "sidecar/"
        or bundle.get("windows", {}).get("webviewInstallMode", {}).get("type")
        != "offlineInstaller"
    ):
        raise ValueError("TAURI_PORTABLE_CONTRACT_CHANGED")
    return version


def instructions() -> dict[str, str]:
    return {
        "START-HERE.zh-CN.txt": (
            "Rigarus Dispatch — Windows x64 便携预览候选\n"
            "1. 解压整个 ZIP 到普通可写文件夹。不要直接在压缩包中运行 EXE。\n"
            "2. 双击 Rigarus Dispatch.exe；不需要安装 Python、Node.js 或 Rust。\n"
            "3. 电脑仍需已有 Microsoft Edge WebView2 Runtime。此 ZIP 不安装 WebView2；"
            "未安装的电脑不保证能运行，请勿绕过安全策略。\n"
            "4. 数据不保存在解压文件夹：程序默认使用当前用户的 LocalAppData/"
            "RigarusDispatch/data/rigarus.db。更新或移动 ZIP 文件夹不会自动移动用户数据。"
            "更新前请独立核实备份；不要覆盖或删除旧数据库。\n"
            "5. 仅供开发验收；员工无 Crew 保存、技能持久化、自动排班等未完成门槛"
            "不得据此宣称可用。未经批准不得使用客户真实数据或对外发布。\n"
        ),
        "START-HERE.en.txt": (
            "Rigarus Dispatch — Windows x64 portable preview candidate\n"
            "1. Extract the ENTIRE ZIP to a normal writable folder; do not run inside ZIP.\n"
            "2. Double-click Rigarus Dispatch.exe. No Python, Node.js or Rust is needed.\n"
            "3. Microsoft Edge WebView2 Runtime must already be present. This ZIP "
            "does NOT install it; never bypass device security policy.\n"
            "4. App data is separate from this folder: current user's LocalAppData/"
            "RigarusDispatch/data/rigarus.db. Moving or updating the ZIP folder "
            "does not move user data. Verify backups independently; do not delete "
            "or replace an existing database.\n"
            "5. Engineering candidate only: incomplete employee/skills storage and "
            "true scheduling remain gated. No real customer data or public release "
            "without separate authorization.\n"
        ),
    }


def verify_archive(archive: Path, expected: dict[str, tuple[int, str]]) -> None:
    with zipfile.ZipFile(archive) as zipped:
        entries = zipped.infolist()
        if any(item.is_dir() for item in entries):
            raise ValueError("ZIP_UNEXPECTED_DIRECTORY")
        if len(entries) != len(expected):
            raise ValueError("ZIP_ENTRY_COUNT")
        names = [item.filename for item in entries]
        no_case_collisions(names)
        if set(names) != set(expected):
            raise ValueError("ZIP_PATH_SET")
        for info in entries:
            if (
                not info.filename.startswith(PAYLOAD_NAME + "/")
                or "\\" in info.filename
                or any(part in (".", "..") for part in info.filename.split("/"))
                or info.file_size > MAX_BYTES
                or (info.external_attr >> 16) & 0o170000 == 0o120000
            ):
                raise ValueError("ZIP_UNSAFE_MEMBER")
            size, wanted = expected[info.filename]
            if info.file_size != size:
                raise ValueError("ZIP_MEMBER_SIZE")
            sha = hashlib.sha256()
            observed = 0
            with zipped.open(info) as stream:
                while block := stream.read(1024 * 1024):
                    observed += len(block)
                    if observed > size:
                        raise ValueError("ZIP_EXPANSION_MISMATCH")
                    sha.update(block)
            if observed != size or sha.hexdigest() != wanted:
                raise ValueError("ZIP_READBACK_MISMATCH")


def assemble(
    repo: Path,
    output: Path,
    source_commit: str,
    desktop_sha256: str,
    sidecar_sha256: str,
) -> dict:
    repo = repo.absolute()
    output = output.absolute()
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise ValueError("COMMIT_ID")
    for checksum in (desktop_sha256, sidecar_sha256):
        if not re.fullmatch(r"[0-9a-f]{64}", checksum):
            raise ValueError("INPUT_SHA256")
    guard_path(repo)
    guard_path(output)
    allowed_parent = repo / "artifacts/portable"
    if output.parent != allowed_parent or output.exists() or output.is_symlink():
        raise ValueError("NEW_IGNORED_OUTPUT_REQUIRED")
    if not (repo / ".git").exists():
        raise ValueError("REPOSITORY_CHECKOUT_REQUIRED")
    version = read_version(repo)
    app = repo / "src/Rigarus.Tauri/src-tauri/target/release/rigarus-dispatch.exe"
    sidecar = repo / "artifacts/sidecar/Rigarus.Sidecar"
    pe_x64(app)
    pe_x64(sidecar / SIDECAR_NAME)
    if digest(app) != desktop_sha256:
        raise ValueError("DESKTOP_EXE_SHA_MISMATCH")
    if digest(sidecar / SIDECAR_NAME) != sidecar_sha256:
        raise ValueError("SIDECAR_EXE_SHA_MISMATCH")
    entries = files_in(sidecar)
    names = [item[1].as_posix() for item in entries]
    no_case_collisions(names)
    if SIDECAR_NAME not in names or not any(
        name.startswith("_internal/") for name in names
    ):
        raise ValueError("INCOMPLETE_ONEDIR_SIDECAR")
    stamp = [
        path for path, relative in entries if relative.name == "rigarus-build.json"
    ]
    if len(stamp) != 1:
        raise ValueError("SIDECAR_STAMP_COUNT")
    stamp_bytes = stamp[0].read_bytes()
    stamp_sha256 = hashlib.sha256(stamp_bytes).hexdigest()
    stamp_json = json.loads(stamp_bytes.decode("utf-8", errors="strict"))
    if (
        stamp_json.get("build_commit") != source_commit
        or stamp_json.get("application_version") != version
    ):
        raise ValueError("SIDECAR_SOURCE_MISMATCH")
    total = sum(path.stat().st_size for path, _ in entries) + app.stat().st_size
    if total > MAX_BYTES:
        raise ValueError("PACKAGE_SIZE")
    snapshots = {
        relative.as_posix(): (path.stat().st_size, digest(path))
        for path, relative in entries
    }
    if (
        snapshots[SIDECAR_NAME][1] != sidecar_sha256
        or digest(app) != desktop_sha256
        or snapshots[stamp[0].relative_to(sidecar).as_posix()][1] != stamp_sha256
    ):
        raise ValueError("INPUT_CONTENT_CHANGED")
    app_snapshot = (app.stat().st_size, desktop_sha256)
    # Complete input validation before making the new output.
    guard_path(allowed_parent)
    allowed_parent.mkdir(parents=True, exist_ok=True)
    output.mkdir(exist_ok=False)
    payload = output / PAYLOAD_NAME
    payload.mkdir(exist_ok=False)
    shutil.copy2(app, payload / APP_NAME)
    if (
        (payload / APP_NAME).stat().st_size,
        digest(payload / APP_NAME),
    ) != app_snapshot:
        raise ValueError("STAGED_INPUT_MISMATCH")
    copied = payload / "sidecar"
    copied.mkdir()
    for path, relative in entries:
        target = copied / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        if (target.stat().st_size, digest(target)) != snapshots[relative.as_posix()]:
            raise ValueError("STAGED_INPUT_MISMATCH")
    for name, body in instructions().items():
        (payload / name).write_text(body, encoding="utf-8", newline="\n")
    inventory = []
    for path, relative in files_in(payload):
        inventory.append(
            {
                "path": relative.as_posix(),
                "size": path.stat().st_size,
                "sha256": digest(path),
            }
        )
    manifest = {
        "format": "rigarus-portable-staging-v1",
        "version": version,
        "source_commit_claim": source_commit,
        "desktop_binary_source_provenance": "NotCryptographicallyEstablished",
        "desktop_sha256": desktop_sha256,
        "sidecar_sha256": sidecar_sha256,
        "runtime_webview2_bundled": False,
        "release_authorized": False,
        "windows_native_acceptance": "NOT_RUN",
        "user_data": "LocalAppData/RigarusDispatch/data/rigarus.db",
        "files": inventory,
    }
    (payload / "portable-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    staged = files_in(payload)
    names = [p.as_posix() for _, p in staged]
    no_case_collisions(names)
    expected = {
        f"{PAYLOAD_NAME}/{relative.as_posix()}": (path.stat().st_size, digest(path))
        for path, relative in staged
    }
    zip_name = f"Rigarus-Dispatch-v{version}-Windows-x64-Portable.zip"
    archive = output / zip_name
    with zipfile.ZipFile(
        archive,
        mode="x",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=6,
        allowZip64=True,
    ) as zipped:
        for name in sorted(expected, key=str.casefold):
            source = payload / Path(name).relative_to(PAYLOAD_NAME)
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 0
            with (
                source.open("rb") as stream,
                zipped.open(info, "w", force_zip64=True) as dest,
            ):
                shutil.copyfileobj(stream, dest, 1024 * 1024)
    verify_archive(archive, expected)
    archive_sha = digest(archive)
    (output / "SHA256SUMS.txt").write_text(
        f"{archive_sha}  {zip_name}\n", encoding="ascii", newline="\n"
    )
    return {
        "status": "STATIC_PACKAGE_ONLY",
        "zip": zip_name,
        "zip_sha256": archive_sha,
        "files_verified": len(expected),
        "source_commit_claim": source_commit,
        "runtime_acceptance": "NOT_RUN",
        "public_release": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--assemble",
        action="store_true",
        help="Explicit opt-in; only stages already built files.",
    )
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Fresh direct child under repo artifacts/portable/",
    )
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--desktop-sha256", required=True)
    parser.add_argument("--sidecar-sha256", required=True)
    args = parser.parse_args()
    if not args.assemble:
        parser.error("PORTABLE_ASSEMBLY_NOT_AUTHORIZED_BY_DEFAULT")
    try:
        result = assemble(
            Path(__file__).resolve().parents[1],
            args.output,
            args.source_commit,
            args.desktop_sha256,
            args.sidecar_sha256,
        )
    except (OSError, ValueError, zipfile.BadZipFile, UnicodeError, KeyError) as exc:
        print(f"BLOCKED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
