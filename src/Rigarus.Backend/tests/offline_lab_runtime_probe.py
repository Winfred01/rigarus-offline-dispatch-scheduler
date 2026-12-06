"""Owned S2 runtime-only package probe. Does not create/adopt any Profile."""

import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path

from rigarus_backend.db_recovery_scope import unique


def probe(executable, expected_sha, expected_commit):
    executable = Path(executable).absolute()
    if executable.name != "Rigarus.Sidecar.exe" or executable.is_symlink():
        raise ValueError("Expected the owned, extracted sidecar image.")
    with executable.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_sha:
            raise ValueError("Package image identity mismatch.")
    observations = []
    for enabled, extra in (
        (True, []),
        (False, []),
        (True, ["--database", "refused.db"]),
    ):
        environment = os.environ.copy()
        environment["RIGARUS_S2_TEST"] = "1" if enabled else "0"
        # Only the exact image/arguments above, not caller-supplied commands.
        child = subprocess.Popen(
            [str(executable), "--offline-lab-runtime", *extra],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=environment,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        try:
            output, errors = child.communicate(timeout=10)
        except BaseException:
            # Only this retained, explicitly created process handle.
            if child.poll() is None:
                child.kill()
            child.communicate(timeout=10)
            raise
        if len(output) > 16384 or len(errors) > 16384:
            raise ValueError("Probe output limit.")
        report = json.loads(output, object_pairs_hook=unique) if not extra else None
        if extra:
            if child.returncode != 2 or output:
                raise ValueError("Unapproved path argument was accepted.")
        elif not enabled:
            if child.returncode != 2 or report["runtime_gate"] != "Blocked":
                raise ValueError("Default-closed mode failed.")
        else:
            if (
                errors
                or report["build_commit"] != expected_commit
                or report["evidence_layer"] != "PackagedSidecar"
                or report["process_id"] != child.pid
                or report["executable"]["sha256"] != expected_sha
                or report["database_opened"] != "MemoryOnly"
            ):
                raise ValueError("Package runtime identity not proven.")
            if child.returncode != (
                0 if report["runtime_gate"] == "PatchRecognizedOnly" else 2
            ):
                raise ValueError("Exit does not match runtime gate.")
        if report and any(
            report[key] is not False
            for key in (
                "migration_allowed",
                "preparation_allowed",
                "verified_quiescent",
                "lab_evidence_held",
            )
        ):
            raise ValueError("Preflight incorrectly granted authority.")
        observations.append(
            dict(
                enabled=enabled,
                rejected_path_argument=bool(extra),
                worker_pid=child.pid,
                worker_exit_code=child.returncode,
                owned_handle_exit_observed=True,
                report=report,
            )
        )
    return dict(
        format="rigarus-s2-runtime-probe-v1",
        executable_sha256=expected_sha,
        build_commit=expected_commit,
        observations=observations,
        qualification="RuntimePreflightOnly",
        maintenance_cases_executed=0,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sidecar", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--commit", required=True)
    args = parser.parse_args()
    print(
        json.dumps(probe(args.sidecar, args.sha256, args.commit), separators=(",", ":"))
    )
