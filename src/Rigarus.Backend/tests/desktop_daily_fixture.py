"""Shared real synthetic wire fixture for Rust/renderer contracts, never customer data."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_daily_evidence import EvidenceTests
from rigarus_backend.daily_evidence import read_profile


def main():
    f = EvidenceTests()
    f.setUp()
    try:
        f.legacy(half="FullDay")
        f.save(reviewed=True, notes="Synthetic Unicode — 已确认")
        print(
            json.dumps(
                dict(profile=read_profile(f.database), value=f.desktop()),
                ensure_ascii=True,
            )
        )
    finally:
        f.doCleanups()


if __name__ == "__main__":
    main()
