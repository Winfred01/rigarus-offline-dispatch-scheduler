"""One install/one drain per choice. Never poll renderer during timed input."""

import json
import pathlib
import re
import sqlite3
import sys
import tempfile
import time
import urllib.request
from contextlib import closing

from native_webview_observer import diagnostic_socket, owned_listener

INSTALL = r"""(() => {
 if(!window.__rigarusCausal){
  const o=window.__rigarusCausal={events:[],dropped:0,start:0};
  const state=t=>t?{value:t.value,index:t.selectedIndex,label:t.selectedOptions?.[0]?.label,
   active:document.activeElement?.id,disabled:t.disabled,options:Array.from(t.options).slice(0,120)
    .map(x=>({label:x.label,value:x.value,selected:x.selected,disabled:x.disabled}))}:null;
  o.state=state;
  for(const type of ['keydown','keyup','beforeinput','input','change','focusin','focusout'])
   document.addEventListener(type,e=>{
    if(e.target?.id!=='foreman-employee')return;
    if(o.events.length>=512){o.dropped++;return;}
    o.events.push({type:e.type,key:e.key??null,code:e.code??null,trusted:e.isTrusted,
     epoch:performance.timeOrigin+performance.now(),state:state(e.target)});
   },{capture:true,passive:true});
 }
 const o=window.__rigarusCausal;o.events=[];o.dropped=0;o.start=performance.timeOrigin+performance.now();
 return {epoch:o.start,state:o.state(document.getElementById('foreman-employee'))};
})()"""
DRAIN = r"""(() => {const o=window.__rigarusCausal;
 if(!o)throw Error('Owned observer missing');return {start:o.start,
 epoch:performance.timeOrigin+performance.now(),events:o.events.splice(0),dropped:o.dropped,
 state:o.state(document.getElementById('foreman-employee'))};})()"""


def fixture_root(raw):
    root = pathlib.Path(raw).resolve(strict=True)
    if root.parent != pathlib.Path(tempfile.gettempdir()).resolve() or not re.fullmatch(
        r"rigarus-tauri-smoke-[0-9a-f]{32}", root.name
    ):
        raise ValueError("Owned synthetic root required")
    fixture = json.loads((root / "choice-fixture.local.json").read_text())
    db = root / "data" / "rigarus.db"
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as connection:
        actual = connection.execute(
            "SELECT ProfileId FROM DayEditorWorkspace WHERE Id=1"
        ).fetchone()[0]
    if actual != fixture["proof"]["profile_id"]:
        raise ValueError("Synthetic database identity mismatch")
    return root


def wait_file(path, deadline, abort):
    while time.monotonic() < deadline:
        if path.is_file():
            return True
        if abort.is_file():
            return False
        time.sleep(0.02)  # File handshake only; never renderer/provider polling.
    raise TimeoutError("Bounded observer handshake")


def observe(worker, executable, port, raw_root, output):
    from websockets.sync.client import connect

    root = fixture_root(raw_root)
    executable = pathlib.Path(executable).resolve(strict=True)
    deadline = time.monotonic() + 110
    with pathlib.Path(output).open("x", encoding="utf8") as log:

        def emit(kind, value):
            log.write(
                json.dumps({"utc": time.time(), "kind": kind, "data": value}) + "\n"
            )
            log.flush()

        for number in (1, 2):
            request = root / f"causal-request-{number}.json"
            if not wait_file(request, deadline, root / "causal-aborted.json"):
                emit("stopped-after-worker-failure", {"next_choice": number})
                return
            target = json.loads(request.read_text())
            owner = owned_listener(worker, executable, port, "foreman-causal")
            if target["pid"] != owner["pid"]:
                raise ValueError("Exact choice/app owner mismatch")
            with urllib.request.urlopen(
                f"http://127.0.0.1:{port}/json/list", timeout=2
            ) as response:
                address = diagnostic_socket(response.read(262145), port)
            with connect(
                address, open_timeout=3, close_timeout=1, max_size=262144
            ) as socket:

                def evaluate(identity, script):
                    socket.send(
                        json.dumps(
                            {
                                "id": identity,
                                "method": "Runtime.evaluate",
                                "params": {"expression": script, "returnByValue": True},
                            }
                        )
                    )
                    answer = json.loads(socket.recv(timeout=3))
                    if answer.get("id") != identity or "error" in answer:
                        raise ValueError("Invalid observer response")
                    result = answer.get("result", {})
                    if "exceptionDetails" in result:
                        raise ValueError("Observer JavaScript error")
                    value = result.get("result", {}).get("value")
                    if not isinstance(value, dict):
                        raise ValueError("Missing observer result")
                    return value

                emit(
                    "installed",
                    {"choice": number, "owner": owner, **evaluate(1, INSTALL)},
                )
                (root / f"causal-ready-{number}.json").write_text("{}")
                # No CDP/provider calls at all until the timed selector has ended.
                if not wait_file(
                    root / f"causal-done-{number}.json",
                    deadline,
                    root / "causal-aborted.json",
                ):
                    raise RuntimeError("Worker ended before outcome capture")
                emit("drained", {"choice": number, **evaluate(2, DRAIN)})
                (root / f"causal-drained-{number}.json").write_text("{}")


if __name__ == "__main__":
    observe(int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5])
