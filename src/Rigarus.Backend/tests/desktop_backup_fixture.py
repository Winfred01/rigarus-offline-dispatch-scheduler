"""Real schema/manifest response used by desktop contract regression; synthetic only."""

import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_safe_backup import SafeBackupTests

if __name__ == "__main__":
    fixture = SafeBackupTests()
    fixture.setUp()
    try:
        _, result = fixture.archive()
        print(
            json.dumps(
                dict(
                    context=fixture.manager.context(),
                    job=fixture.manager.status(result["request_id"], fixture.profile),
                    inspect=fixture.manager.inspect(
                        result["backup_id"], fixture.profile
                    ),
                    input=dict(
                        profile_id=fixture.profile,
                        request_id=result["request_id"],
                        kind="Create",
                        backup_id=None,
                    ),
                    verify_id=str(uuid.uuid4()),
                )
            )
        )
    finally:
        fixture.doCleanups()
