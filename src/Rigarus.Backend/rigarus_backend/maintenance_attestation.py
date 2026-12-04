"""Partial C1 evidence. No producer of migration authority or clean WebView proof."""

import hashlib
import json
import os
import sqlite3
from contextlib import ExitStack, closing
from pathlib import Path
from time import monotonic
from typing import Annotated, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from .backup_paths import pin
from .compatibility import Scope, require
from .day_backup import logical_digest
from .db_recovery_scope import Lease, directories, unique

FORMAT = "rigarus-maintenance-observation-v1"
LIMIT = 16384
INSTANCE = str(uuid4())
Identity = Annotated[
    str, Field(pattern=r"^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$")
]
Origin = Literal[
    "http://tauri.localhost", "https://tauri.localhost", "tauri://localhost", "Unknown"
]


class Exact(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class Pending(Exact):
    kind: Literal["DayEditor", "DatabaseRecoveryHint"]
    profile_id: Identity | None
    request_id: Identity


class Observation(Exact):
    format: Literal["rigarus-maintenance-observation-v1"]
    profile_id: Identity
    claimed_store_id: Identity | None
    origin: Origin
    read_status: Literal["Observed", "Unreadable", "Changed", "Invalid"]
    coverage: Literal["KnownKeysOnly"]
    unknown_keys: bool
    pending: Annotated[list[Pending], Field(max_length=128)]


def parse(raw):
    require(isinstance(raw, str) and len(raw.encode("utf-8")) <= LIMIT, "C1_LIMIT")
    try:
        value = json.loads(
            raw,
            object_pairs_hook=unique,
            parse_constant=lambda _: require(False, "C1_INVALID_NUMBER"),
        )
    except RecursionError as error:
        raise ValueError("C1_JSON_DEPTH") from error
    return Observation.model_validate(value)


def fingerprint(observation):
    return hashlib.sha256(
        json.dumps(
            observation.model_dump(), sort_keys=True, separators=(",", ":")
        ).encode()
    ).hexdigest()


class Session:
    """A live backend-only reservation. Exported reports are never capabilities."""

    def __init__(self, root):
        require(os.environ.get("RIGARUS_C1_TEST") == "1", "C1_TEST_SCOPE_CLOSED")
        self.scope = Scope(root)
        self.session = str(uuid4())
        self.lease_id = str(uuid4())
        self.stack = None
        self.last = None
        self.used = False

    def __enter__(self):
        require(not self.used, "C1_SESSION_ALREADY_USED")
        self.used = True
        self.deadline = monotonic() + 30
        stack = ExitStack()
        try:
            stack.enter_context(directories(self.scope.root))
            lease = stack.enter_context(Lease(self.scope.root, maintenance=True))
            stack.enter_context(pin(self.scope.db))
            self.connection = stack.enter_context(
                closing(self.scope._connection(lease, reserve=True))
            )
            self.scope.external_state()
            state, _ = self.scope.state()
            require(state != "PreparationInterrupted", "C1_UNRESOLVED_PREPARATION")
            self.digest = logical_digest(self.connection, deadline=self.deadline)
            self.stack = stack
        except BaseException:
            stack.close()
            raise
        return self

    def __exit__(self, *_):
        stack, self.stack = self.stack, None
        self.last = None
        if stack is not None:
            stack.close()

    def inspect(self, raw):
        require(self.stack is not None, "C1_SESSION_CLOSED")
        require(monotonic() < self.deadline, "C1_SESSION_EXPIRED")
        observation = parse(raw)
        state, reason = "Unsupported", "WEBVIEW_AUTHORITY_UNAVAILABLE"
        if observation.profile_id != self.scope.profile or any(
            p.kind == "DayEditor" and p.profile_id != self.scope.profile
            for p in observation.pending
        ):
            state, reason = "Unknown/Mismatch", "PROFILE_MISMATCH"
        elif observation.read_status in ("Invalid", "Changed"):
            state, reason = "Unknown/Mismatch", "WEBVIEW_READ_UNCERTAIN"
        elif observation.pending:
            state, reason = "Pending/Active", "ORIGINAL_REQUEST_RETAINED"
        elif observation.read_status == "Unreadable":
            reason = "WEBVIEW_UNREADABLE"
        elif observation.unknown_keys:
            reason = "WEBVIEW_KEYS_UNSUPPORTED"
        self.scope.external_state()
        require(
            logical_digest(self.connection, deadline=self.deadline) == self.digest,
            "C1_SOURCE_CHANGED",
        )
        result = dict(
            format=FORMAT,
            state=state,
            reason=reason,
            profile_id=self.scope.profile,
            session_id=self.session,
            sidecar_instance=INSTANCE,
            lease_id=self.lease_id,
            backend_state="Reserved",
            evidence_scope="C0RegisteredBackendOnly",
            schema_version=21,
            logical_sha256=self.digest,
            input_sha256=fingerprint(observation),
            claimed_store_id=observation.claimed_store_id,
            claimed_origin=observation.origin,
            physical_store_verified=False,
            app_instance_verified=False,
            window_coverage="Unsupported",
            pending=[p.model_dump() for p in observation.pending],
            usable=False,
            report_lifetime="LiveSessionOnly",
            preparation_allowed=False,
            migration_allowed=False,
        )
        # Deep copy so a caller cannot mutate the private comparison state.
        self.last = json.loads(json.dumps(result))
        return result

    def recheck(self, previous, raw):
        require(self.stack is not None, "C1_SESSION_CLOSED")
        require(
            self.last is not None
            and previous == self.last
            and fingerprint(parse(raw)) == self.last["input_sha256"],
            "C1_STALE_OBSERVATION",
        )
        return self.inspect(raw)


def cli(database, raw):
    try:
        path = Path(database).absolute()
        session = Session(path.parent.parent)
        require(path == session.scope.db, "C1_DATABASE_PATH_MISMATCH")
        with session:
            result = session.inspect(raw)
        # No lease survives CLI return. This JSON must never be replayed as proof.
        result["report_lifetime"] = "Expired"
        result["backend_state"] = "Released"
        print(json.dumps(result, separators=(",", ":")))
        return 2  # All current WebView evidence is incomplete or blocking.
    except (ValueError, OSError, sqlite3.Error):
        print(
            json.dumps(
                dict(
                    format=FORMAT,
                    state="Unknown/Mismatch",
                    reason="C1_SOURCE_STATE_OR_OBSERVATION_UNAVAILABLE",
                    usable=False,
                    preparation_allowed=False,
                    migration_allowed=False,
                )
            )
        )
        return 2
