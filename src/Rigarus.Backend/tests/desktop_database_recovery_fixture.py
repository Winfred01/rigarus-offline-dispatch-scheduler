"""Bounded genuine Python contract for desktop tests; no retained data files."""

import json
import tempfile
import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db_recovery_fixture import lab
from rigarus_backend.backup_build import build_commit
from rigarus_backend.db_recovery import Engine

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        source, target = lab(Path(folder) / "lab", build_commit())
        engine = Engine(source, enabled=True)
        identifier = str(uuid4())
        checkpoint = engine.checkpoint(identifier)
        assert checkpoint["job"]["phase"] == "Committed", checkpoint
        prepared = engine.prepare(identifier, target.name)
        request = str(uuid4())
        result = engine.restore(request, prepared["plan"], True)
        assert result["job"]["phase"] == "Committed", result
        print(
            json.dumps(
                dict(
                    context=engine.context(),
                    prepared=prepared,
                    result=result,
                    request=request,
                )
            )
        )
