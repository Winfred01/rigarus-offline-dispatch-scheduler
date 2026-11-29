"""Local build provenance, never operator-supplied HTTP metadata."""

import json
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def build_commit():
    if getattr(sys, "frozen", False):
        value = json.loads(
            (Path(sys._MEIPASS) / "rigarus-build.json").read_text(encoding="utf-8")
        )
        if (
            set(value) != {"application_version", "build_commit"}
            or value["application_version"] != "0.1.0"
        ):
            raise ValueError("BUILD_IDENTITY_UNAVAILABLE")
        sha = value["build_commit"]
    else:
        sha = subprocess.run(
            [
                "git",
                "-C",
                str(Path(__file__).resolve().parents[3]),
                "rev-parse",
                "HEAD",
            ],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            check=True,
            text=True,
            timeout=3,
        ).stdout.strip()
    if not isinstance(sha, str) or not re.fullmatch("[a-f0-9]{40}", sha):
        raise ValueError("BUILD_IDENTITY_UNAVAILABLE")
    return sha
