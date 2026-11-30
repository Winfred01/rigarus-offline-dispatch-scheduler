"""Out-of-process local maintenance. No HTTP, renderer path or production mode."""

import json
import os
import sys
import threading
from pathlib import Path
from .backup_build import build_commit
from .db_recovery_scope import FLAG, exact, require, uid, unique
from .db_recovery import Engine, PROTOCOL, code


def disabled():
    return dict(
        protocol=PROTOCOL,
        enabled=False,
        synthetic_only=True,
        production_restore=False,
        disaster_recovery_complete=False,
        build_commit=build_commit(),
        source_root_id=None,
        targets=[],
        checkpoints=[],
        plan=None,
        job=None,
        error=None,
    )


def execute(database, request, *, cancel=None, hook=None):
    require(os.environ.get(FLAG) == "1", "SYNTHETIC_DATABASE_RECOVERY_CLOSED")
    database = Path(database).absolute()
    root = database.parent.parent
    require(
        database.name == "rigarus.db"
        and database.parent.name == "data"
        and Path(os.environ.get("RIGARUS_SMOKE_DATA_ROOT", "")).absolute() == root,
        "SMOKE_ROOT_MISMATCH",
    )
    exact(request, ("action", "input"))
    action = request["action"]
    value = request["input"]
    require(type(value) is dict, "INVALID_RECOVERY_INPUT")
    engine = Engine(root, enabled=True, cancel=cancel, hook=hook)
    if action == "context":
        exact(value, ())
        return engine.context()
    if action == "checkpoint":
        exact(value, ("request_id",))
        return engine.checkpoint(uid(value["request_id"]))
    if action == "prepare":
        exact(value, ("backup_id", "target_root_id"))
        return engine.prepare(uid(value["backup_id"]), uid(value["target_root_id"]))
    if action == "restore":
        exact(value, ("request_id", "plan", "confirmed"))
        return engine.restore(
            uid(value["request_id"]), value["plan"], value["confirmed"]
        )
    if action in ("status", "reconcile", "verify"):
        exact(value, ("request_id",))
        identifier = uid(value["request_id"])
        return {
            "status": engine.status,
            "reconcile": engine.reconcile,
            "verify": engine.verify_recovered,
        }[action](identifier)
    require(False, "UNSUPPORTED_RECOVERY_ACTION")


def main(database):
    result = None
    try:
        raw = sys.stdin.buffer.readline(8194)
        require(len(raw) <= 8192 and raw.endswith(b"\n"), "RECOVERY_INPUT_LIMIT")
        request = json.loads(raw, object_pairs_hook=unique)
        exact(request, ("action", "input"))
        cancel = threading.Event()
        if request["action"] in ("checkpoint", "restore", "reconcile"):

            def watch():
                try:
                    # Do not hold Python's buffered stdin lock across shutdown.
                    # The worker must exit normally while the native parent keeps
                    # its cancellation pipe open to retain the original request.
                    os.read(sys.stdin.fileno(), 16)
                finally:
                    cancel.set()

            threading.Thread(target=watch, daemon=True).start()
        hook = None
        if os.environ.get("RIGARUS_DATABASE_RECOVERY_FAULT_TEST") == "1" and request[
            "action"
        ] in ("restore", "reconcile"):
            from .db_recovery_faults import Faults

            hook = Faults(Path(database).parent.parent, request)
        result = execute(database, request, cancel=cancel, hook=hook)
    except Exception as e:
        result = disabled()
        result["error"] = code(e)
    output = json.dumps(result, separators=(",", ":"))
    if len(output.encode()) > 131072:
        result = disabled()
        result["error"] = "RECOVERY_RESPONSE_LIMIT"
        output = json.dumps(result)
    print(output, flush=True)
    return 0 if result["error"] is None else 2
