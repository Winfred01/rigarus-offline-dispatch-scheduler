"""Test-only read-only release binding. Never writes records or creates Guards.

Local JSON is NOT evidence of owner consent. Provisioning both fixed records
requires independent human freeze AND a later explicit owner run authorization.
Stage1 provides neither. No environment, CLI, URL or arbitrary-path input.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import stat

PLAN = "A-FULLPIPE-ONCE-31e6d76-v1"
OLD = {"a": "7470043735", "p1": "7470506689"}
OLD_HASHES = {
    "a": "f23138700c6451ece165554d2e43cfd102831019d1a579c4d698fa5077de906b",
    "p1": "742d6277dcc5a95591bf9160bcabcca90a2ed8cddadbc6efdf3e12114100c6dd",
}
IMAGES = {
    "launcher": "200d001707ed494066ef00e31e38330e32490c2a74a450ca5d66d2179396fd0e",
    "base": "d932e5e2f324d57f392e8fd063dcf6d0185be8a664c57c6d24e7762ed02c28ca",
}
SOURCE_FILES = {
    "driver": "tests/native_pipe_a.py",
    "authorization": "tests/native_pipe_a_authorization.py",
    "identity": "tests/pipe_process_identity.py",
    "native": "tests/launch_identity_p1.py",
    "original": "tests/test_offline_lab_output.py",
    "product": "rigarus_backend/offline_lab.py",
    **{
        name: "rigarus_backend/" + name + ".py"
        for name in (
            "__init__",
            "backup_build",
            "backup_paths",
            "compatibility",
            "day_backup",
            "db_recovery_io",
            "db_recovery_scope",
            "schema_registry",
        )
    },
}
SUPPORT_FILES = (
    "python313.dll",
    "DLLs/_ctypes.pyd",
    "DLLs/_sqlite3.pyd",
    "DLLs/sqlite3.dll",
    "Lib/subprocess.py",
    "Lib/threading.py",
    "Lib/queue.py",
    "Lib/ctypes/__init__.py",
    "Lib/unittest/case.py",
    "Lib/unittest/result.py",
    "Lib/pathlib/__init__.py",
    "Lib/argparse.py",
    "Lib/json/__init__.py",
    "venv/pyvenv.cfg",
)


class ReleaseRefused(RuntimeError):
    pass


def need(value, reason):
    if not value:
        raise ReleaseRefused(reason)


def exact(value, keys):
    need(type(value) is dict and set(value) == set(keys), "A_RELEASE_FIELDS")


def hex_digest(value, size=64):
    return (
        type(value) is str
        and len(value) == size
        and set(value) <= set("0123456789abcdef")
    )


def comment_id(value):
    return (
        type(value) is str
        and value.isascii()
        and value.isdecimal()
        and 10 <= len(value) <= 20
        and value[0] != "0"
        and value not in OLD.values()
    )


def pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "A_RELEASE_DUPLICATE_KEY")
        result[key] = value
    return result


def parse(raw):
    need(type(raw) is bytes and 0 < len(raw) <= 32768, "A_RELEASE_SIZE")
    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=pairs,
            parse_constant=lambda _: need(False, "A_RELEASE_NUMBER"),
        )
    except (UnicodeError, ValueError, RecursionError) as error:
        raise ReleaseRefused("A_RELEASE_JSON") from error


def ordinary(path, directory=False):
    info = path.lstat()
    need(
        not path.is_symlink() and not getattr(info, "st_file_attributes", 0) & 0x400,
        "A_RELEASE_REPARSE",
    )
    need(
        stat.S_ISDIR(info.st_mode)
        if directory
        else stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
        "A_RELEASE_FILE_TYPE",
    )
    return info


def read_fixed(path):
    try:
        for parent in reversed(path.parents):
            ordinary(parent, directory=True)
        before = ordinary(path)
        with path.open("rb") as stream:
            raw = stream.read(32769)
        after = ordinary(path)
        need(
            (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
            == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns),
            "A_RELEASE_FILE_CHANGED",
        )
        need(0 < len(raw) <= 32768 and len(raw) == after.st_size, "A_RELEASE_SIZE")
        return raw
    except (OSError, ValueError) as error:
        raise ReleaseRefused("A_P2_NATIVE_NOT_AUTHORIZED") from error


def common_root(repo):
    """Read Git metadata only; no Git child process needed to find the slot."""
    metadata = repo / ".git"
    if metadata.is_dir():
        ordinary(metadata, directory=True)
        return repo
    text = read_fixed(metadata).decode("utf-8").strip()
    need(text.startswith("gitdir: "), "A_RELEASE_GITDIR")
    gitdir = Path(text.removeprefix("gitdir: "))
    if not gitdir.is_absolute():
        gitdir = repo / gitdir
    common = read_fixed(gitdir / "commondir").decode("utf-8").strip()
    target = (gitdir / common).resolve()
    need(target.name == ".git", "A_RELEASE_COMMON_ROOT")
    ordinary(target, directory=True)
    return target.parent


def records(common):
    slot = common / ".local" / "a-native-approvals" / PLAN
    return read_fixed(slot / "freeze.json"), read_fixed(slot / "release.json")


def timestamp(value):
    need(
        type(value) is str and len(value) == 20 and value.endswith("Z"),
        "A_RELEASE_TIME",
    )
    try:
        result = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=timezone.utc
        )
    except ValueError as error:
        raise ReleaseRefused("A_RELEASE_TIME") from error
    return result


def authorize(freeze_raw, release_raw, measure, common, clock):
    """Pure when measure is a fake. Records alone never self-attest live state."""
    frozen, released = parse(freeze_raw), parse(release_raw)
    exact(
        frozen,
        (
            "format",
            "plan",
            "owner_freeze_comment",
            "source",
            "files",
            "images",
            "python_files",
            "old_guards",
        ),
    )
    exact(
        released,
        (
            "format",
            "plan",
            "owner_run_comment",
            "freeze_sha256",
            "not_before",
            "expires_at",
        ),
    )
    need(
        frozen["format"] == "rigarus-a-freeze-v1"
        and released["format"] == "rigarus-a-run-release-v1",
        "A_RELEASE_FORMAT",
    )
    need(frozen["plan"] == released["plan"] == PLAN, "A_RELEASE_PLAN")
    freeze_id, run_id = frozen["owner_freeze_comment"], released["owner_run_comment"]
    need(
        comment_id(freeze_id) and comment_id(run_id) and freeze_id != run_id,
        "A_RELEASE_OWNER_DECISIONS",
    )
    need(
        released["freeze_sha256"] == hashlib.sha256(freeze_raw).hexdigest(),
        "A_RELEASE_FREEZE_BYTES",
    )
    start, end = timestamp(released["not_before"]), timestamp(released["expires_at"])
    now = clock()
    need(
        now.tzinfo is timezone.utc
        and start <= now < end
        and 0 < (end - start).total_seconds() <= 3600,
        "A_RELEASE_WINDOW",
    )
    need(hex_digest(frozen["source"], 40), "A_RELEASE_SOURCE")
    exact(frozen["files"], SOURCE_FILES)
    exact(frozen["python_files"], SUPPORT_FILES)
    need(
        all(
            hex_digest(v)
            for v in (*frozen["files"].values(), *frozen["python_files"].values())
        ),
        "A_RELEASE_HASH",
    )
    need(
        frozen["images"] == IMAGES and frozen["old_guards"] == OLD_HASHES,
        "A_RELEASE_FROZEN_IDENTITIES",
    )
    facts = measure()  # No native/environment measurement before valid release.
    exact(
        facts,
        (
            "source",
            "files",
            "images",
            "python_files",
            "old_guards",
            "same_original_python",
            "platform",
            "windows",
            "python",
            "bits",
            "admin",
            "optimize",
            "clean_python_env",
        ),
    )
    need(
        facts["source"] == frozen["source"] and facts["files"] == frozen["files"],
        "A_RELEASE_SOURCE_DRIFT",
    )
    need(
        facts["images"] == IMAGES and facts["python_files"] == frozen["python_files"],
        "A_RELEASE_PYTHON_DRIFT",
    )
    need(
        facts["old_guards"] == OLD_HASHES and facts["same_original_python"] is True,
        "A_RELEASE_OLD_EVIDENCE",
    )
    need(
        facts["platform"] == "win32"
        and facts["windows"] == (10, 0, 26200)
        and facts["python"] == (3, 13, 7)
        and type(facts["bits"]) is int
        and facts["bits"] == 64
        and facts["admin"] is False
        and type(facts["optimize"]) is int
        and facts["optimize"] == 0
        and facts["clean_python_env"] is True,
        "A_RELEASE_ENVIRONMENT",
    )
    after = clock()
    need(
        now <= after and (end - after).total_seconds() >= 8,
        "A_RELEASE_WINDOW_EXHAUSTED",
    )
    return dict(
        approval=run_id,
        source=frozen["source"],
        manifest={
            k: frozen["files"][k]
            for k in ("driver", "identity", "native", "original", "product")
        },
        requested_sha=IMAGES["launcher"],
        interpreter_sha=IMAGES["base"],
        root=common / ".local" / ("experiment-a-" + run_id),
        old_guard_sha=OLD_HASHES["a"],
        p1_guard_sha=OLD_HASHES["p1"],
    )


def measure(repo, common, git_source, executable, base_executable, runtime):
    """Only called after records validate. Reads fixed source/artifact files."""

    def sha(path):
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()

    backend = repo / "src" / "Rigarus.Backend"
    images = {"launcher": sha(executable), "base": sha(base_executable)}
    files = {k: sha(backend / relative) for k, relative in SOURCE_FILES.items()}
    base = base_executable.parent
    support = {
        k: sha(
            executable.parent.parent / "pyvenv.cfg"
            if k == "venv/pyvenv.cfg"
            else base / k
        )
        for k in SUPPORT_FILES
    }
    old_a = common / ".local" / ("experiment-a-" + OLD["a"]) / "attempt.json"
    old_p1 = common / ".local" / ("experiment-a-p1-" + OLD["p1"]) / "attempt.json"
    originals = {"a": sha(old_a), "p1": sha(old_p1)}
    need(originals == OLD_HASHES, "A_RELEASE_OLD_EVIDENCE")
    old = parse(read_fixed(old_a))
    return dict(
        source=git_source(),
        files=files,
        images=images,
        python_files=support,
        old_guards=originals,
        same_original_python=Path(old["python_path"]).resolve() == executable.resolve(),
        **runtime(),
    )
