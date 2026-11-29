"""Opt-in, exact synthetic-profile response faults; no HTTP control or SQL writes."""

import asyncio
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from time import time
from uuid import UUID

from starlette.responses import JSONResponse

from . import storage

MODES = {
    "none",
    "delay3",
    "delay15",
    "timeout65",
    "error500",
    "wrong_profile",
    "wrong_work",
    "wrong_review",
    "missing",
    "input_hash",
    "proposal_hash",
    "date",
    "employee",
    "rig",
    "validation",
    "oversize",
    "cache_expired",
}


class ChainFaults:
    def __init__(self, app, database, root, *, sleep=asyncio.sleep):
        if not root:
            raise ValueError("Synthetic chain faults need a separate smoke root.")
        self.root = Path(root).resolve()
        self.database = Path(database).resolve()
        if self.database != self.root / "data" / "rigarus.db":
            raise ValueError("Synthetic chain fault database does not match root.")
        self.app, self.sleep = app, sleep
        self.plan()  # Refuse an invalid launch, not merely the first operation.
        self.folder = self.root / "data" / "chain-fault-state"
        self.folder.mkdir(exist_ok=True)

    def plan(self):
        with (self.root / "data" / "chain-fault.json").open("rb") as f:
            raw = f.read(4097)
        if len(raw) > 4096:
            raise ValueError("Synthetic manifest too large.")
        p = json.loads(raw)
        if (
            set(p) != {"format", "synthetic_only", "profile_id", "case_id", "mode"}
            or p["format"] != "rigarus-chain-fault-v1"
            or p["synthetic_only"] is not True
            or p["mode"] not in MODES
            or str(UUID(p["profile_id"])) != p["profile_id"]
            or str(UUID(p["case_id"])) != p["case_id"]
        ):
            raise ValueError("Invalid synthetic chain manifest.")
        with closing(storage.connect(self.database, read_only=True)) as c:
            if (
                c.execute(
                    "SELECT ProfileId FROM DayEditorWorkspace WHERE Id=1"
                ).fetchone()[0]
                != p["profile_id"]
            ):
                raise ValueError("Synthetic chain identity mismatch.")
        return p

    def event(self, case, phase):
        path = self.folder / "events.jsonl"
        if path.exists() and path.stat().st_size > 128_000:
            raise ValueError("Synthetic event budget exhausted.")
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(dict(case_id=case, phase=phase, utc=time())) + "\n")
            f.flush()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] not in {
            "/chain-preview/preview",
            "/chain-preview/freshness",
        }:
            return await self.app(scope, receive, send)
        try:
            p = self.plan()
            self.event(p["case_id"], "request_received")
            if p["mode"] == "none":
                return await self.app(scope, receive, send)
            try:
                with (self.folder / (p["case_id"] + ".claim")).open("x") as f:
                    f.write(p["mode"])
                    f.flush()
                    os.fsync(f.fileno())
            except FileExistsError:
                return await self.app(scope, receive, send)
            if p["mode"] == "error500":
                return await JSONResponse({"detail": "Synthetic controlled500"}, 500)(
                    scope, receive, send
                )
            messages, total = [], 0

            async def capture(m):
                nonlocal total
                total += len(m.get("body", b""))
                if total > 4_000_000:
                    raise ValueError("Synthetic capture limit.")
                messages.append(m)

            await self.app(scope, receive, capture)
            self.event(p["case_id"], "real_handler_completed")
            mode = p["mode"]
            if mode in {"delay3", "delay15", "timeout65"}:
                await self.sleep({"delay3": 3, "delay15": 15, "timeout65": 65}[mode])
                self.event(p["case_id"], "delayed_response_released")
                for m in messages:
                    await send(m)
                return
            value = json.loads(b"".join(m.get("body", b"") for m in messages))
            # Deliberately AFTER the real server's integrity seal. Never alter SQL.
            if mode == "wrong_profile":
                value["database_identity"] = "00000000-0000-4000-8000-000000000001"
            elif mode == "wrong_work":
                value["work_info"][0]["work_item_id"] = 999999
            elif mode == "wrong_review":
                value["review_id"] = "00000000-0000-4000-8000-000000000002"
            elif mode == "missing":
                value.pop("options", None)
            elif mode == "input_hash":
                value["input_fingerprint"] = "0" * 64
            elif mode == "proposal_hash":
                value["options"][0]["proposal_fingerprint"] = "0" * 64
            elif mode == "date":
                value["options"][0]["plans"][0]["proposed"][0]["local_date"] = (
                    "2026-11-01"
                )
            elif mode == "employee":
                value["options"][0]["plans"][0]["proposed"][0]["employee_ids"] = [
                    999999
                ]
            elif mode == "rig":
                value["options"][0]["plans"][0]["proposed"][0]["rig"][
                    "actual_rig_id"
                ] = 999999
            elif mode == "validation":
                value["validation_status"] = "Passed"
            elif mode == "oversize":
                value["padding"] = "x" * 4_000_001
            elif mode == "cache_expired":
                value["status"] = "Stale"
            self.event(p["case_id"], "outgoing_fault_" + mode)
            return await JSONResponse(value)(scope, receive, send)
        except (ValueError, KeyError, TypeError, IndexError, OSError, sqlite3.Error):
            return await JSONResponse(
                {"detail": "Synthetic chain fault unavailable."}, 503
            )(scope, receive, send)
