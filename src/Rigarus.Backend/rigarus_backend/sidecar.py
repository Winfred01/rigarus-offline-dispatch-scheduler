"""Windows desktop sidecar entry point. Standard input belongs to its parent."""

import argparse
import asyncio
import hmac
import json
import os
import re
import socket
import sqlite3
import sys
from pathlib import Path
from threading import Thread

import uvicorn
from starlette.responses import JSONResponse
from uvicorn.protocols.http.h11_impl import H11Protocol

from rigarus_backend.api import create_app
from rigarus_backend.restore_faults import RestoreFaults
from rigarus_backend.storage import UnsupportedDatabaseError, initialize_database


def private_api(app, token: bytes):
    async def authenticated(scope, receive, send):
        if scope["type"] == "http":
            headers = scope["headers"]
            authorization = [
                value for name, value in headers if name == b"authorization"
            ]
            host = [value for name, value in headers if name == b"host"]
            expected_host = f"127.0.0.1:{scope['server'][1]}".encode("ascii")
            if (
                host != [expected_host]
                or len(authorization) != 1
                or not hmac.compare_digest(authorization[0], b"Bearer " + token)
            ):
                await JSONResponse({"detail": "Unauthorized."}, status_code=401)(
                    scope, receive, send
                )
                return
        await app(scope, receive, send)

    return authenticated


async def serve(
    listener: socket.socket,
    database: Path,
    token: bytes,
    *,
    editor_test=False,
    draft_transaction_test=False,
    draft_restore_test=False,
    draft_restore_test_root=None,
    restore_fault_test=False,
    chain_fault_test=False,
    backup_test=False,
    c2b_instance=None,
    c2b_faults=False,
) -> bool:
    app = create_app(
        database,
        database_initialized=True,
        day_create_prototype=(Path(os.environ["RIGARUS_SMOKE_DATA_ROOT"]), c2b_instance)
        if c2b_instance
        else None,
        enable_day_editor_test_writes=editor_test,
        enable_draft_transaction_test_writes=draft_transaction_test,
        enable_draft_restore_test_writes=draft_restore_test,
        draft_restore_test_root=draft_restore_test_root,
        enable_safe_backup_test=backup_test,
        safe_backup_test_root=Path(os.environ["RIGARUS_SMOKE_DATA_ROOT"])
        if backup_test
        else None,
    )
    if restore_fault_test:
        app = RestoreFaults(
            app, database, draft_restore_test_root, restore_enabled=draft_restore_test
        )
    if chain_fault_test:
        from rigarus_backend.replanning_faults import ChainFaults

        app = ChainFaults(app, database, os.environ.get("RIGARUS_SMOKE_DATA_ROOT"))
    protocol = H11Protocol
    if c2b_faults:
        from rigarus_backend.day_create_faults import CreateFaults, FaultProtocol

        app = CreateFaults(
            app, database, os.environ["RIGARUS_SMOKE_DATA_ROOT"], c2b_instance
        )
        protocol = FaultProtocol
    app = private_api(app, token)
    config = uvicorn.Config(
        app,
        loop="asyncio",
        http=protocol,
        ws="none",
        lifespan="on",
        interface="asgi3",
        workers=1,
        access_log=False,
        log_level="critical",
        proxy_headers=False,
        timeout_graceful_shutdown=5,
    )
    server = uvicorn.Server(config)
    loop = asyncio.get_running_loop()

    def stop_on_parent_exit():
        # The parent owns the write end. Its close or exit delivers EOF.
        try:
            while sys.stdin.buffer.read(1):
                pass
        except OSError:
            pass
        try:
            loop.call_soon_threadsafe(setattr, server, "should_exit", True)
        except RuntimeError:
            pass  # The event loop already shut down.

    Thread(target=stop_on_parent_exit, daemon=True).start()
    task = asyncio.create_task(server.serve(sockets=[listener]))
    while not server.started and not task.done():
        await asyncio.sleep(0.02)
    if server.started and not server.should_exit:
        print(
            json.dumps({"event": "ready", "port": listener.getsockname()[1]}),
            flush=True,
        )
    await task
    return server.started or server.should_exit


def _ordinary_main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", required=True, type=Path)
    parser.add_argument("--synthetic-day-editor", action="store_true")
    parser.add_argument("--synthetic-draft-transactions", action="store_true")
    parser.add_argument("--synthetic-draft-restores", action="store_true")
    parser.add_argument("--synthetic-restore-faults", action="store_true")
    parser.add_argument("--synthetic-chain-faults", action="store_true")
    parser.add_argument("--synthetic-safe-backup", action="store_true")
    parser.add_argument("--synthetic-database-recovery", action="store_true")
    parser.add_argument("--synthetic-c2b-instance")
    parser.add_argument("--synthetic-c2b-faults", action="store_true")
    arguments = parser.parse_args()
    if arguments.synthetic_c2b_faults and not (
        arguments.synthetic_c2b_instance and arguments.synthetic_day_editor
    ):
        parser.error("C2B faults require the separate owned Create prototype.")
    if arguments.synthetic_c2b_faults and any(
        (
            arguments.synthetic_draft_transactions,
            arguments.synthetic_draft_restores,
            arguments.synthetic_restore_faults,
            arguments.synthetic_chain_faults,
            arguments.synthetic_safe_backup,
            arguments.synthetic_database_recovery,
        )
    ):
        parser.error("C2B fault qualification cannot combine unrelated writer modes.")
    if arguments.synthetic_restore_faults and not arguments.synthetic_draft_restores:
        parser.error("Synthetic faults require the separate Restore test gate.")
    if (
        arguments.synthetic_day_editor
        or arguments.synthetic_draft_transactions
        or arguments.synthetic_draft_restores
        or arguments.synthetic_chain_faults
        or arguments.synthetic_safe_backup
        or arguments.synthetic_database_recovery
        or arguments.synthetic_c2b_instance
    ):
        root = os.environ.get("RIGARUS_SMOKE_DATA_ROOT", "")
        if (
            not root
            or arguments.database.resolve()
            != (Path(root) / "data" / "rigarus.db").resolve()
        ):
            parser.error(
                "Synthetic day editor requires its separate smoke-root database."
            )

    # Pass the per-launch secret over the pipe, not via command line or logs.
    token = sys.stdin.buffer.readline(66).rstrip(b"\r\n")
    if not re.fullmatch(rb"[a-f0-9]{64}", token):
        print("Start the local service from the Rigarus desktop app.", file=sys.stderr)
        return 2

    try:
        if arguments.synthetic_c2b_instance:
            from rigarus_backend.day_editor_store import prototype_scope

            prototype_scope(
                arguments.database, Path(root), arguments.synthetic_c2b_instance
            )
        else:
            initialize_database(arguments.database)
    except UnsupportedDatabaseError:
        print(
            "This database needs a compatible version of Rigarus. Verify the selected database.",
            file=sys.stderr,
        )
        return 1
    except (OSError, sqlite3.Error):
        print(
            "Unable to open the local database. Check folder permissions and close other Rigarus windows.",
            file=sys.stderr,
        )
        return 1

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            if sys.platform == "win32":
                listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            listener.bind(("127.0.0.1", 0))
            if asyncio.run(
                serve(
                    listener,
                    arguments.database,
                    token,
                    editor_test=arguments.synthetic_day_editor,
                    draft_transaction_test=arguments.synthetic_draft_transactions,
                    draft_restore_test=arguments.synthetic_draft_restores,
                    draft_restore_test_root=os.environ.get("RIGARUS_SMOKE_DATA_ROOT")
                    if arguments.synthetic_draft_restores
                    else None,
                    restore_fault_test=arguments.synthetic_restore_faults,
                    chain_fault_test=arguments.synthetic_chain_faults,
                    backup_test=arguments.synthetic_safe_backup,
                    c2b_instance=arguments.synthetic_c2b_instance,
                    c2b_faults=arguments.synthetic_c2b_faults,
                )
            ):
                return 0
    except (OSError, ValueError, TypeError, KeyError):
        pass
    print(
        "Unable to start the local service. Reopen Rigarus to retry.", file=sys.stderr
    )
    return 1


def main() -> int:
    if "--offline-lab-migration" in sys.argv[1:]:
        parser = argparse.ArgumentParser()
        parser.add_argument("--offline-lab-migration", action="store_true")
        parser.parse_args()
        from rigarus_backend.offline_lab_migration import cli as descriptor_cli

        return descriptor_cli()
    if "--offline-lab-worker" in sys.argv[1:]:
        parser = argparse.ArgumentParser()
        parser.add_argument("--offline-lab-worker", action="store_true")
        parser.parse_args()
        from rigarus_backend.offline_lab import worker_cli

        return worker_cli()
    if "--offline-lab-runtime" in sys.argv[1:]:
        parser = argparse.ArgumentParser()
        parser.add_argument("--offline-lab-runtime", action="store_true")
        parser.parse_args()
        from rigarus_backend.offline_lab import cli as runtime_preflight

        return runtime_preflight()
    if "--maintenance-attestation" in sys.argv[1:]:
        parser = argparse.ArgumentParser()
        parser.add_argument("--maintenance-attestation", action="store_true")
        parser.add_argument("--database", required=True, type=Path)
        parser.add_argument("--observation-json", required=True)
        args = parser.parse_args()
        from rigarus_backend.maintenance_attestation import cli

        return cli(args.database, args.observation_json)
    if "--compatibility-foundation" in sys.argv[1:]:
        parser = argparse.ArgumentParser()
        parser.add_argument("--compatibility-foundation", action="store_true")
        parser.add_argument("--database", required=True, type=Path)
        parser.add_argument(
            "--action", choices=("status", "capture", "verify"), default="status"
        )
        parser.add_argument("--request-id")
        args = parser.parse_args()
        from rigarus_backend.compatibility import cli

        return cli(args.database, args.action, args.request_id)
    # Maintenance never enters normal initialization or starts an HTTP listener.
    if "--database-maintenance" in sys.argv[1:]:
        parser = argparse.ArgumentParser()
        parser.add_argument("--database", required=True, type=Path)
        parser.add_argument("--database-maintenance", action="store_true")
        args = parser.parse_args()
        from rigarus_backend.db_recovery_cli import main as maintenance_main

        return maintenance_main(args.database)
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--database", type=Path)
    args, _ = parser.parse_known_args()
    if args.database is None:
        return _ordinary_main()
    try:
        from rigarus_backend.db_recovery import admission

        enabled = (
            "--synthetic-database-recovery" in sys.argv[1:]
            and os.environ.get("RIGARUS_DATABASE_RECOVERY_TEST") == "1"
        )
        if (
            enabled
            and args.database.absolute()
            != (
                Path(os.environ.get("RIGARUS_SMOKE_DATA_ROOT", "")) / "data/rigarus.db"
            ).absolute()
        ):
            raise ValueError("SMOKE_ROOT_MISMATCH")
        with admission(args.database, enabled=enabled):
            return _ordinary_main()
    except (ValueError, OSError, sqlite3.Error):
        print(
            "Database recovery requires attention. No database initialization was performed.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
