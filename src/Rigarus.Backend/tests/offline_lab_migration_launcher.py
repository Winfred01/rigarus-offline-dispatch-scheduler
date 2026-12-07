"""One owned packaged descriptor rehearsal, never a qualification runner."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from contextlib import ExitStack
from uuid import uuid4

import sqlite_lab_bundle as r0
from offline_lab_launcher import created
from rigarus_backend.offline_lab import physical, sealed_json
from rigarus_backend.offline_lab_migration import FORMAT

ROOT = Path(__file__).resolve().parents[3]
IMAGE = ROOT / "artifacts/sqlite-lab-runtime/Rigarus.Sidecar/Rigarus.Sidecar.exe"
EVIDENCE = ROOT / ".local/evidence/s3-descriptor"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def commit():
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    ).strip()


def prepare():
    """Call unchanged R0 validators on an already verified archive; no download."""
    source = ROOT / "artifacts/sidecar/Rigarus.Sidecar"
    destination = ROOT / "artifacts/sqlite-lab-runtime"
    archive = ROOT / ".local/approved-sqlite-runtime.zip"
    raw = archive.read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == "f436f53ad8f965af43f3817b42c99c0689e6787f6b7ace208fe38dab7ffc4971"
    )
    payload = r0.archive_dll(raw)
    assert (
        hashlib.sha256(payload).hexdigest()
        == "4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea"
    )
    current = commit()
    with ExitStack() as holds:
        before = r0.check_source(source, current, holds=holds)
        destination.mkdir()
        r0.write_new(destination / "sqlite-runtime.zip", raw)
        bundle = destination / "Rigarus.Sidecar"
        bundle.mkdir()
        for name in sorted(before):
            target = bundle / name
            target.parent.mkdir(parents=True, exist_ok=True)
            r0.write_new(
                target, payload if name == r0.DLL else (source / name).read_bytes()
            )
        expected = before | {
            r0.DLL: dict(size=len(payload), sha256=hashlib.sha256(payload).hexdigest())
        }
        assert r0.catalog(bundle) == expected and r0.catalog(source) == before
        record = dict(
            format=r0.FORMAT,
            lab_only=True,
            application_version="0.1.0",
            build_commit=current,
            sqlite_version=r0.VERSION,
            sqlite_source_id=r0.SOURCE_ID,
            official_url=r0.URL,
            archive_sha3_256=r0.SHA3,
            archive_sha256=hashlib.sha256(raw).hexdigest(),
            archive_size=r0.SIZE,
            original_catalog=before,
            lab_catalog=expected,
            migration_allowed=False,
            preparation_allowed=False,
            verified_quiescent=False,
        )
        r0.write_new(destination / r0.MANIFEST, r0.canonical(record))
    verified = r0.verify(source, destination, current)
    print(
        json.dumps(
            dict(
                prepared=True,
                exe_sha256=sha(IMAGE),
                source_commit=current,
                catalog_sha256=r0.fingerprint(verified["lab_catalog"]),
            )
        )
    )


def rehearse():
    # Durable single-use driver guard: never automatically start a second lab.
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    lab_id, request_id = str(uuid4()), str(uuid4())
    sealed_json(
        EVIDENCE / "single-rehearsal.json",
        dict(
            format=FORMAT, lab_id=lab_id, request_id=request_id, source_commit=commit()
        ),
    )
    r0.verify(
        ROOT / "artifacts/sidecar/Rigarus.Sidecar",
        ROOT / "artifacts/sqlite-lab-runtime",
        commit(),
    )
    container = EVIDENCE / lab_id
    container.mkdir()
    environment = {k: v for k, v in os.environ.items() if not k.startswith("RIGARUS_")}
    environment.update(
        RIGARUS_S3_DESCRIPTOR_TEST="1", RIGARUS_S3_LAB_ROOT=str(container)
    )
    worker = subprocess.Popen(
        [str(IMAGE), "--offline-lab-migration"],
        env=environment,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    child_created = created(worker.pid)
    init = dict(
        format=FORMAT,
        operation="ConstructDescriptor",
        lab_id=lab_id,
        constructor_id=str(uuid4()),
        request_id=request_id,
        container_id=physical(container, directory=True),
        parent_pid=os.getpid(),
        parent_created=created(os.getpid()),
        build_commit=commit(),
        exe_sha256=sha(IMAGE),
    )
    forced = False
    try:
        stdout, stderr = worker.communicate(
            (json.dumps(init) + "\n").encode(), timeout=40
        )
    except subprocess.TimeoutExpired:
        forced = True
        worker.kill()  # Only the retained exact process created above.
        stdout, stderr = worker.communicate(timeout=8)
    for name, raw in (("stdout.bin", stdout), ("stderr.bin", stderr)):
        with (EVIDENCE / (lab_id + "-" + name)).open("xb") as stream:
            stream.write(raw)
    observation = dict(
        format=FORMAT,
        original_request=init,
        worker_pid=worker.pid,
        worker_created=child_created,
        exit_code=worker.returncode,
        forced=forced,
        stdout_sha256=hashlib.sha256(stdout).hexdigest(),
        stderr_sha256=hashlib.sha256(stderr).hexdigest(),
        observed_process_exit=True,
    )
    sealed_json(EVIDENCE / (lab_id + "-observed-exit.json"), observation)
    assert len(stdout) <= 65536 and len(stderr) <= 65536 and not forced
    result = json.loads(stdout)
    print(json.dumps(dict(observation=observation, result=result)))
    assert (
        worker.returncode == 0
        and not stderr
        and result["outcome"] == "DescriptorObservedThenRolledBack"
    )
    assert (
        result["request_id"] == request_id
        and result["source_digest"] == result["final_digest"]
        and result["commit_count"] == 0
    )
    assert all(
        result[k] is False
        for k in ("migration_allowed", "preparation_allowed", "verified_quiescent")
    )
    r0.verify(
        ROOT / "artifacts/sidecar/Rigarus.Sidecar",
        ROOT / "artifacts/sqlite-lab-runtime",
        commit(),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "rehearse"))
    args = parser.parse_args()
    prepare() if args.action == "prepare" else rehearse()
