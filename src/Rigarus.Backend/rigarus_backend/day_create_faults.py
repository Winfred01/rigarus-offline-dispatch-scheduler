"""Fixed, process-only C2-B fault qualification. Never a production fault API."""

import contextvars
import hashlib
import json
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from threading import Event

from starlette.responses import JSONResponse
from uvicorn.protocols.http.h11_impl import H11Protocol

from .db_recovery_scope import directories, read_json, unique
from .day_editor_api import EditorSave
from .day_editor_store import prototype_scope, _create_result_matches
from .storage import connect

ACTIVE = contextvars.ContextVar("c2b_fault_active", default=None)


def canonical(request):
    return json.dumps(
        request.model_dump(mode="json"), sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def read_plan(database, root, instance):
    root = Path(root).absolute()
    profile = prototype_scope(database, root, instance)
    plan = read_json(root / "c2b-fault-plan.json", 65536)
    marker = read_json(root / "c2b-scope.json", 4096)
    if (
        not isinstance(plan, dict)
        or set(plan) != {"format", "mode", "fixture_id", "request"}
        or plan["format"] != "rigarus-c2b-fault-plan-v1"
        or plan["mode"]
        not in {"socket-loss", "proof-timeout", "busy-observe", "transaction-pause"}
        or plan["fixture_id"] != marker["fixture_id"]
        or not isinstance(plan["request"], dict)
        or "id" in plan["request"]
        or "expected_revision" in plan["request"]
    ):
        raise ValueError("C2B_FAULT_PLAN_INVALID")
    request = EditorSave.model_validate_json(json.dumps(plan["request"]), strict=True)
    if request.action != "Create" or str(request.profile_id) != profile:
        raise ValueError("C2B_FAULT_PROFILE_OR_ACTION")
    return root, plan, request


class FaultProtocol(H11Protocol):
    """Only selected by the explicit synthetic fault launcher."""

    def data_received(self, data):
        super().data_received(data)
        if self.scope is not None:
            # The scheduled ASGI task runs after this event-loop callback returns.
            self.scope["_c2b_owned_transport"] = self.transport


class CreateFaults:
    def __init__(self, app, database, root, instance):
        self.root, self.plan, self.request = read_plan(database, root, instance)
        self.app, self.database, self.instance = app, Path(database), instance
        self.payload_sha = hashlib.sha256(canonical(self.request)).hexdigest()
        self.plan_sha = hashlib.sha256(
            json.dumps(self.plan, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        self.wire_submit_posts = 0
        self.sqlite_failures = 0
        self.install_observers()

    def control(self, name):
        path = self.root / ("c2b-fault-" + name + ".json")
        if not path.exists():
            return False
        if read_json(path, 4096) != {
            "format": "rigarus-c2b-fault-control-v1",
            "plan_sha256": self.plan_sha,
        }:
            raise ValueError("C2B_FAULT_CONTROL_MISMATCH")
        return True

    def fired(self, name):
        path = self.root / ("c2b-fault-" + name + ".json")
        if not path.exists():
            return False
        value = read_json(path, 1048576)
        if (
            value.get("format") != "rigarus-c2b-fault-event-v1"
            or value.get("plan_sha256") != self.plan_sha
            or value.get("request_id") != str(self.request.request_id)
            or value.get("profile_id") != str(self.request.profile_id)
        ):
            raise ValueError("C2B_FAULT_EVENT_MISMATCH")
        return True

    def emit(self, name, **values):
        data = dict(
            format="rigarus-c2b-fault-event-v1",
            plan_sha256=self.plan_sha,
            profile_id=str(self.request.profile_id),
            request_id=str(self.request.request_id),
            payload_sha256=self.payload_sha,
            native_instance=self.instance,
            sidecar_pid=os.getpid(),
            monotonic_ns=time.monotonic_ns(),
            wire_submit_posts=self.wire_submit_posts,
            observed_submit_posts=self.app.state.c2b_posts,
            **values,
        )
        raw = json.dumps(data, ensure_ascii=True, sort_keys=True).encode()
        if len(raw) > 1048576:
            raise ValueError("C2B_FAULT_EVENT_LIMIT")
        with directories(self.root):
            path = self.root / ("c2b-fault-" + name + ".json")
            with path.open("xb+") as f:
                f.write(raw)
                f.flush()
                os.fsync(f.fileno())
                f.seek(0)
                if f.read() != raw:
                    raise OSError("C2B_FAULT_READBACK")

    def wait_release(self, seconds):
        deadline = time.monotonic() + seconds
        event = Event()
        while time.monotonic() < deadline:
            if self.control("release"):
                return
            event.wait(min(0.05, max(0, deadline - time.monotonic())))
        raise OSError("C2B_FAULT_CHECKPOINT_EXPIRED")

    def install_observers(self):
        # Dedicated test process only. Existing submit/hash/SQL context is not edited.
        from . import day_editor_store as store
        from . import day_editor_api as api

        original_apply, original_receipt = store.apply_request, store.receipt_in
        original_scope = api.prototype_scope

        def apply(c, path, request):
            row = original_apply(c, path, request)
            if (
                ACTIVE.get() is self
                and self.plan["mode"] == "transaction-pause"
                and self.control("arm")
                and not self.fired("transaction-open")
            ):
                if not c.in_transaction or row.get("outcome") == "Rejected":
                    raise OSError("C2B_FAULT_NOT_IN_BUSINESS_TRANSACTION")
                self.emit(
                    "transaction-open",
                    in_transaction=c.in_transaction,
                    record=row,
                    receipt_present=original_receipt(c, request.request_id) is not None,
                    connection_total_changes=c.total_changes,
                    checkpoint_seconds=20,
                )
                self.wait_release(20)
                raise OSError("C2B_FAULT_TRANSACTION_WAS_NOT_INTERRUPTED")
            return row

        def receipt(c, identity):
            if (
                ACTIVE.get() is self
                and self.plan["mode"] == "proof-timeout"
                and self.control("arm")
                and not self.fired("proof-timeout-entered")
            ):
                if not c.in_transaction:
                    raise OSError("C2B_FAULT_NO_READ_TRANSACTION")
                self.emit(
                    "proof-timeout-entered", in_transaction=True, checkpoint_seconds=75
                )
                self.wait_release(75)
                self.emit("proof-timeout-released", in_transaction=c.in_transaction)
            return original_receipt(c, identity)

        def scope(path, root, instance):
            started = time.monotonic()
            try:
                return original_scope(path, root, instance)
            except sqlite3.Error as e:
                if ACTIVE.get() is self and self.control("arm"):
                    self.sqlite_failures += 1
                    name = (
                        "sqlite-error"
                        if not self.fired("sqlite-error")
                        else "sqlite-error-"
                        + self.instance
                        + "-"
                        + str(self.sqlite_failures)
                    )
                    self.emit(
                        name,
                        stage="prototype_scope",
                        sqlite_errorcode=e.sqlite_errorcode,
                        sqlite_errorname=e.sqlite_errorname,
                        elapsed_ms=round((time.monotonic() - started) * 1000),
                    )
                raise

        # receipt_in is also used by submit; only the proof route gets this context.
        store.apply_request = apply
        self.original_receipt = original_receipt
        store.receipt_in = receipt
        api.prototype_scope = scope

    def committed_receipt(self):
        with closing(connect(self.database, read_only=True)) as c, c:
            c.execute("BEGIN")
            row = c.execute(
                "SELECT PayloadSha,ResultJson FROM DayEditorReceipts WHERE RequestId=?",
                (str(self.request.request_id),),
            ).fetchone()
            if row is None or row[0] != self.payload_sha:
                raise OSError("C2B_FAULT_NO_EXACT_COMMIT")
            result = json.loads(row[1], object_pairs_hook=unique)
            if result.get("outcome") != "Committed" or not _create_result_matches(
                self.request, result
            ):
                raise OSError("C2B_FAULT_INVALID_COMMIT")
            return dict(
                receipt_payload_sha256=row[0],
                receipt_result_json=row[1],
                independent_read_transaction=True,
            )

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            if scope["type"] == "lifespan":
                self.emit("shutdown-" + self.instance)
            return
        path = scope["path"]
        if scope["method"] != "POST" or path not in {
            "/day-editor/submit",
            "/day-editor/prototype/resolve-create",
        }:
            return await self.app(scope, receive, send)
        if path == "/day-editor/submit":
            self.wire_submit_posts += 1
        raw = bytearray()
        while True:
            message = await receive()
            if message["type"] != "http.request":
                return
            raw.extend(message.get("body", b""))
            if len(raw) > 64000:
                return await JSONResponse({}, 413)(scope, receive, send)
            if not message.get("more_body", False):
                break
        if json.loads(raw, object_pairs_hook=unique) != self.plan["request"]:
            return await JSONResponse({"detail": "C2B_FAULT_REQUEST_MISMATCH"}, 409)(
                scope, receive, send
            )
        received = False

        async def replay():
            nonlocal received
            if not received:
                received = True
                return {"type": "http.request", "body": bytes(raw), "more_body": False}
            return await receive()

        dropped = False

        async def observe_send(message):
            nonlocal dropped
            if (
                path == "/day-editor/submit"
                and message["type"] == "http.response.start"
                and self.plan["mode"] == "socket-loss"
                and self.control("arm")
                and not self.fired("socket-aborted")
            ):
                transport = scope.get("_c2b_owned_transport")
                if transport is None or transport.is_closing():
                    raise OSError("C2B_FAULT_NO_LIVE_TRANSPORT")
                proof = self.committed_receipt()
                self.emit("commit-before-abort", response_headers_forwarded=0, **proof)
                transport.abort()
                dropped = True
                self.emit(
                    "socket-aborted",
                    response_headers_forwarded=0,
                    transport_closing=transport.is_closing(),
                )
            if not dropped:
                await send(message)

        # Only matching proof calls may pause receipt lookup; submit must not.
        token = ACTIVE.set(
            self
            if path.endswith("/resolve-create")
            or self.plan["mode"] == "transaction-pause"
            else None
        )
        try:
            await self.app(scope, replay, observe_send)
        finally:
            ACTIVE.reset(token)
