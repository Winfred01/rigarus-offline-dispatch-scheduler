"""One new-owned junction refusal; no existing directory or ACL changes."""

import json
import subprocess

from offline_lab_launcher import CREATE_NO_WINDOW, EVIDENCE, OwnedLab
from rigarus_backend.offline_lab import physical, sealed_json


def qualification():
    lab = OwnedLab()
    target = EVIDENCE / ("s2-empty-target-" + lab.lab)
    target.mkdir()
    assert lab.root.parent == EVIDENCE and not list(lab.root.iterdir())
    lab.root.rmdir()  # Only the exclusive empty directory just created above.
    completed = subprocess.run(
        ["cmd.exe", "/d", "/c", "mklink", "/J", str(lab.root), str(target)],
        capture_output=True,
        text=True,
        timeout=3,
        creationflags=CREATE_NO_WINDOW,
    )
    if completed.returncode != 0:
        result = dict(
            status="BLOCKED",
            reason="OrdinaryUserJunctionUnavailable",
            exit_code=completed.returncode,
        )
    else:
        # The launcher's usual path check also refuses this junction. To test
        # the worker independently, provide the expected target FileId as an
        # untrusted bootstrap claim; the worker must reject physical traversal.
        from unittest.mock import patch

        real = physical

        def bootstrap_identity(path, *, directory=False):
            return (
                real(target, directory=True)
                if path == lab.root
                else real(path, directory=directory)
            )

        with patch("offline_lab_launcher.physical", side_effect=bootstrap_identity):
            refused = lab.start()
        assert refused["kind"] == "Refused" and refused["reason"] == "PATH_UNSAFE"
        observed = lab.observe_exit()
        assert observed["exit_code"] == 2 and not list(target.iterdir())
        result = dict(
            status="PASS",
            lab_id=lab.lab,
            refusal=refused,
            observed_exit=observed,
            target_unchanged_empty=True,
            admin_or_policy_changes=False,
        )
    sealed_json(EVIDENCE / (lab.lab + "-junction.json"), result)
    print(json.dumps(result), flush=True)
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(qualification())
