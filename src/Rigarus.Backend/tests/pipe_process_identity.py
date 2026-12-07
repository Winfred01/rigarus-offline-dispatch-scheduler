"""Test-only exact owned-process proof. No launch, guard, Pipe or backend import.

Serialized child facts are claims. Only OwnedChain's independent native reads
from the original Popen object may admit them. Native is injected in pure tests.
"""

from uuid import UUID

from launch_identity_p1 import exited_generation


class IdentityRefused(RuntimeError):
    pass


def require(value, reason):
    if not value:
        raise IdentityRefused(reason)


def digest(value, length):
    return (
        type(value) is str
        and len(value) == length
        and set(value) <= set("0123456789abcdef")
    )


def live(node):
    return (
        type(node) is dict
        and all(type(node.get(k)) is int and node[k] > 0 for k in ("pid", "created"))
        and digest(node.get("image_sha"), 64)
        and node.get("alive") is True
        and node.get("exit_code") is None
    )


def same(a, b):
    return (
        live(a)
        and live(b)
        and all(a[k] == b[k] for k in ("pid", "created", "image_sha"))
    )


def classify(attempt, launch, child, observed):
    """Complete pure contract; missing/contradictory facts never grant entry."""
    try:
        token = attempt["execution"]
        require(type(token) is str and str(UUID(token)) == token, "TOKEN_MISSING")
        require(child["execution"] == token, "TOKEN_MISMATCH")
        require(digest(attempt["source"], 40), "SOURCE_MISSING")
        require(child["source"] == attempt["source"], "SOURCE_MISMATCH")
        manifest = attempt["manifest"]
        require(
            type(manifest) is dict
            and set(manifest) == {"driver", "identity", "native", "original", "product"}
            and all(digest(v, 64) for v in manifest.values()),
            "MANIFEST_MISSING",
        )
        require(child["manifest"] == manifest, "MANIFEST_MISMATCH")
        require(digest(attempt["requested_sha"], 64), "REQUESTED_IMAGE_MISSING")
        require(digest(attempt["interpreter_sha"], 64), "INTERPRETER_IMAGE_MISSING")
        d, p, c = attempt["driver"], launch["popen"], child["self"]
        require(
            same(d, child["driver"]) and same(d, observed["driver"]),
            "DRIVER_GENERATION",
        )
        require(
            same(p, child["launcher"]) and same(p, observed["popen"]),
            "POPEN_GENERATION",
        )
        require(same(c, observed["child"]), "CHILD_GENERATION")
        require(
            type(launch["popen_pid"]) is int and p["pid"] == launch["popen_pid"],
            "POPEN_HANDLE_PID",
        )
        require(d["pid"] != p["pid"] and d["pid"] != c["pid"], "SELF_PARENT")
        require(d["created"] <= p["created"] <= c["created"], "GENERATION_ORDER")
        require(d["image_sha"] == attempt["interpreter_sha"], "DRIVER_IMAGE")
        require(c["image_sha"] == attempt["interpreter_sha"], "CHILD_IMAGE")
        require(p["image_sha"] == attempt["requested_sha"], "LAUNCHER_IMAGE")
        first, second = child["edges"], observed["edges"]
        require(
            first[str(d["pid"])] == second[str(d["pid"])]
            and type(first[str(d["pid"])]) is int,
            "ROOT_SNAPSHOT",
        )
        for edges in (first, second):
            require(
                type(edges[str(p["pid"])]) is int and edges[str(p["pid"])] == d["pid"],
                "LAUNCHER_PARENT",
            )
            expected = d["pid"] if c["pid"] == p["pid"] else p["pid"]
            require(
                type(edges[str(c["pid"])]) is int and edges[str(c["pid"])] == expected,
                "CHILD_PARENT",
            )
        require(
            type(child["ppid"]) is int and child["ppid"] == expected,
            "CHILD_REPORTED_PARENT",
        )
        if c["pid"] == p["pid"]:
            require(same(c, p), "DIRECT_HANDLE_GENERATION")
            return "PASS", "DIRECT"
        return "PASS", "EXACT_OWNED_VENV_REDIRECTOR"
    except IdentityRefused as error:
        return "FAIL", str(error)
    except (KeyError, TypeError, ValueError, AttributeError):
        return "INCONCLUSIVE", "MISSING_IDENTITY"


class OwnedChain:
    """Parent-only live handle owner. Never construct from a child JSON handle."""

    def __init__(self, api, driver_pid, expected_interpreter):
        self.api, self.handles = api, {}
        self.process = None
        self.handles["driver"] = api.open(driver_pid)
        self.driver = api.info(self.handles["driver"])
        require(live(self.driver) and self.driver["pid"] == driver_pid, "DRIVER_HANDLE")
        require(self.driver["image_sha"] == expected_interpreter, "DRIVER_IMAGE")
        self.launch = None
        self.child = None
        self.proof = None
        self.observed = None
        self.closed = False
        self.admission_attempted = self.exit_attempted = False

    def register(self, process, expected_launcher):
        require(self.process is None and not self.closed, "POPEN_ALREADY_REGISTERED")
        # This is the actual Popen object supplied by the parent, never JSON.
        require(not process._handle.closed, "POPEN_HANDLE_CLOSED")
        self.process = process
        self.handles["popen"] = int(process._handle)
        popen = self.api.info(self.handles["popen"])
        require(live(popen) and popen["pid"] == process.pid, "POPEN_HANDLE_PID")
        require(popen["image_sha"] == expected_launcher, "LAUNCHER_IMAGE")
        self.launch = dict(popen=popen, popen_pid=process.pid)
        return self.launch

    def admit(self, attempt, child):
        require(
            not self.closed
            and self.launch is not None
            and not self.admission_attempted,
            "CHAIN_STATE",
        )
        self.admission_attempted = True
        require(attempt["driver"] == self.driver, "DRIVER_ANCHOR_CHANGED")
        require(live(child.get("self")), "CHILD_IDENTITY_MISSING")
        pid = child["self"]["pid"]
        require(pid != self.driver["pid"], "SELF_PARENT")
        self.handles["child"] = (
            self.handles["popen"] if pid == self.process.pid else self.api.open(pid)
        )
        # Two independent parent reads around its native snapshot. Retain every
        # handle through completion. Child's snapshot/handle fields are not trusted.
        before = {k: self.api.info(h) for k, h in self.handles.items()}
        edges = self.api.edges({n["pid"] for n in before.values()})
        after = {k: self.api.info(h) for k, h in self.handles.items()}
        require(
            all(same(before[k], after[k]) for k in before), "LIVE_GENERATION_CHANGED"
        )
        observed = after | dict(edges={str(k): v for k, v in edges.items()})
        outcome, reason = classify(attempt, self.launch, child, observed)
        require(outcome == "PASS", outcome + ":" + reason)
        self.child = after["child"]
        self.observed = observed
        self.proof = dict(
            execution=attempt["execution"], source=attempt["source"], topology=reason
        )
        return self.proof

    def finish(self, deadline, clock):
        require(
            self.proof is not None and not self.closed and not self.exit_attempted,
            "NO_LIVE_PROOF",
        )
        self.exit_attempted = True
        remaining = deadline - clock()
        require(remaining > 0, "EXIT_DEADLINE")
        waited = self.process.wait(timeout=min(8, remaining))
        # Do not use info(): image hash was established while alive. Only the
        # SAME retained handles may establish final generation/exit/residual facts.
        child = self.api.state(self.handles["child"])
        popen = self.api.state(self.handles["popen"])
        require(exited_generation(self.child, child), "CHILD_EXIT_UNPROVEN")
        require(exited_generation(self.launch["popen"], popen), "POPEN_EXIT_UNPROVEN")
        require(
            type(waited) is int and waited == popen["exit_code"], "WAIT_EXIT_MISMATCH"
        )
        return dict(
            child_exit=child["exit_code"], popen_exit=waited, owned_live_residual=0
        )

    def close(self):
        require(not self.closed, "CHAIN_ALREADY_CLOSED")
        self.closed = True  # Revokes proof even if CloseHandle fails.
        self.proof = None
        try:
            self.api.close()
            query_ok = bool(self.api.closed) and all(v is True for v in self.api.closed)
        except OSError:
            query_ok = False
        popen_ok = self.process is None
        if self.process is not None:
            try:
                # No process exit inference: record the actual Close invocation.
                if not self.process._handle.closed:
                    self.process._handle.Close()
                    popen_ok = self.process._handle.closed is True
            except (OSError, AttributeError):
                popen_ok = False
        return dict(query_handles_closed=query_ok, popen_handle_closed=popen_ok)


def admitted_action(chain, attempt, child, release):
    """Parent release only after independent native admission; mockable boundary."""
    proof = chain.admit(attempt, child)
    release(proof)
    return proof


def terminal_complete(exit_observed, parent_close, child_close):
    try:
        return (
            type(exit_observed["child_exit"]) is int
            and type(exit_observed["popen_exit"]) is int
            and type(exit_observed["owned_live_residual"]) is int
            and exit_observed["owned_live_residual"] == 0
            and all(
                parent_close[k] is True
                for k in ("query_handles_closed", "popen_handle_closed")
            )
            and type(child_close) is list
            and len(child_close) == 3
            and all(v is True for v in child_close)
        )
    except (KeyError, TypeError):
        return False
