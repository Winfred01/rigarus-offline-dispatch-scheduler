"""Opt-in diagnostic reader for a proven owned synthetic WebView; no UI actions.

Uses already-installed websockets in the diagnostic host, not a runtime dependency.
Never enables a production endpoint, submits a form, dispatches an event, changes
an input or saves a business record. Raw output is local-only synthetic evidence.
"""

import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.parse
import urllib.request


SCRIPT = r"""(() => {
 if (!window.__rigarusChoiceObserver) {
  window.__rigarusChoiceObserver={events:[],dropped:0};
  for (const type of ['keydown','keyup','beforeinput','input','change','focusin','focusout'])
   document.addEventListener(type,e=>{
    if(e.target?.id!=='working-owner')return;
    const o=window.__rigarusChoiceObserver,t=e.target;
    if(o.events.length>=256){o.dropped++;return;}
    o.events.push({type:e.type,key:e.key??null,code:e.code??null,trusted:e.isTrusted,
     shift:e.shiftKey??null,ctrl:e.ctrlKey??null,alt:e.altKey??null,
     at:performance.now(),value:t.value,index:t.selectedIndex,label:t.selectedOptions?.[0]?.label??null,
     active:document.activeElement?.id??null});
   },{capture:true,passive:true});
 }
 const o=window.__rigarusChoiceObserver,t=document.getElementById('working-owner');
 return {events:o.events.splice(0),dropped:o.dropped,state:t?{value:t.value,index:t.selectedIndex,
  label:t.selectedOptions?.[0]?.label??null,options:t.options.length,disabled:t.disabled,
  optionEvidence:Array.from(t.options).slice(0,120).map(x=>({label:x.label,
    value:x.value,selected:x.selected,disabled:x.disabled})),
  active:document.activeElement?.id??null}:null};
})()"""


def diagnostic_socket(raw, port):
    if len(raw) > 262144:
        raise ValueError("Diagnostic target list budget")
    targets = [
        x
        for x in json.loads(raw)
        if x.get("type") == "page"
        and urllib.parse.urlparse(x.get("url", "")).hostname
        in ("tauri.localhost", "localhost")
    ]
    if len(targets) != 1:
        raise ValueError("Ambiguous or missing owned application page")
    address = targets[0]["webSocketDebuggerUrl"]
    parsed = urllib.parse.urlparse(address)
    if (
        parsed.scheme != "ws"
        or parsed.hostname not in ("127.0.0.1", "localhost")
        or parsed.port != port
        or parsed.username
        or parsed.password
        or not parsed.path.startswith("/devtools/page/")
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("Unexpected diagnostic WebSocket")
    return address


def owned_listener(worker, executable, port, target="working-owner"):
    # Read only the child launched by this exact verifier and its browser child.
    exe = str(executable).replace("'", "''")
    contracts = {
        "working-owner": ("Test-TauriProjectReopen.ps1", "SeededReadOnly"),
        "foreman-employee": ("Test-TauriForemanHome.ps1", "ObserveChoice"),
        "foreman-causal": ("Test-TauriForemanCausal.ps1", "RendererTracePort"),
    }
    verifier, mode = contracts[target]
    command = f"""$ErrorActionPreference='Stop';
    $worker=Get-CimInstance Win32_Process -Filter "ProcessId={worker}";
    if($worker.CommandLine -notmatch '{verifier}' -or $worker.CommandLine -notmatch '{mode}'){{throw 'Synthetic verifier contract missing'}};
    $apps=@(Get-CimInstance Win32_Process -Filter "ParentProcessId={worker} AND Name='rigarus-dispatch.exe'"|Where-Object {{$_.ExecutablePath -eq '{exe}'}});
    if($apps.Count -ne 1){{throw 'Owned app unavailable'}};
    $children=@(Get-CimInstance Win32_Process -Filter "ParentProcessId=$($apps[0].ProcessId) AND Name='msedgewebview2.exe'");
    $listeners=@(Get-NetTCPConnection -State Listen -LocalPort {port});
    if(-not $listeners.Count){{throw 'Owned listener not ready'}};
    foreach($l in $listeners){{if($l.LocalAddress -notin @('127.0.0.1','::1') -or $l.OwningProcess -notin $children.ProcessId){{throw 'Diagnostic listener scope mismatch'}}}};
    [pscustomobject]@{{pid=$apps[0].ProcessId;browser=@($children.ProcessId)}}|ConvertTo-Json -Compress"""
    env = {k: v for k, v in os.environ.items() if k.upper() != "PSMODULEPATH"}
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        timeout=6,
        env=env,
        creationflags=0x08000000,
    )
    if result.returncode:
        raise RuntimeError("Owned diagnostic listener unavailable")
    return json.loads(result.stdout)


def observe(worker, executable, port, output, target="working-owner"):
    if (
        target not in ("working-owner", "foreman-employee")
        or not 1024 <= port <= 65535
        or worker <= 0
    ):
        raise ValueError("Invalid diagnostic identity")
    from websockets.sync.client import connect

    executable = pathlib.Path(executable).resolve(strict=True)
    if executable.name != "rigarus-dispatch.exe":
        raise ValueError("Unexpected diagnostic executable")
    deadline = time.monotonic() + 100
    stop = pathlib.Path(str(output) + ".stop")
    with pathlib.Path(output).open("x", encoding="utf-8") as log:

        def emit(kind, data):
            log.write(
                json.dumps({"utc": time.time(), "kind": kind, "data": data}) + "\n"
            )
            log.flush()

        last_error = None
        while time.monotonic() < deadline and not stop.exists():
            try:
                owner = owned_listener(worker, executable, port, target)
                with urllib.request.urlopen(
                    f"http://127.0.0.1:{port}/json/list", timeout=2
                ) as response:
                    raw = response.read(262145)
                address = diagnostic_socket(raw, port)
                emit("attached", owner)
                with connect(
                    address, open_timeout=3, close_timeout=1, max_size=262144
                ) as socket:
                    request = 0
                    previous = None
                    while time.monotonic() < deadline and not stop.exists():
                        request += 1
                        socket.send(
                            json.dumps(
                                {
                                    "id": request,
                                    "method": "Runtime.evaluate",
                                    "params": {
                                        "expression": SCRIPT.replace(
                                            "working-owner", target
                                        ),
                                        "returnByValue": True,
                                    },
                                }
                            )
                        )
                        answer = json.loads(socket.recv(timeout=3))
                        if answer.get("id") != request or "error" in answer:
                            raise ValueError("Invalid diagnostic response")
                        result = answer.get("result", {})
                        if "exceptionDetails" in result:
                            raise ValueError("Diagnostic JavaScript failed")
                        value = result.get("result", {}).get("value")
                        if not isinstance(value, dict):
                            raise ValueError("Missing diagnostic value")
                        if value.get("events") or value.get("state") != previous:
                            emit("renderer", value)
                            previous = value.get("state")
                        time.sleep(0.1)
            except Exception as error:
                # Observer errors never turn a failed application into success.
                label = type(error).__name__
                if label != last_error:
                    emit("observation-unavailable", {"type": label})
                    last_error = label
                time.sleep(0.2)
        emit("bounded-stop", {})


if __name__ == "__main__":
    observe(
        int(sys.argv[1]),
        sys.argv[2],
        int(sys.argv[3]),
        sys.argv[4],
        sys.argv[5] if len(sys.argv) == 6 else "working-owner",
    )
