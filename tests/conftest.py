import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)


@pytest.fixture(scope="session", autouse=True)
def feed() -> None:
    """Regenerate the feed once, so the tests never run against a stale file."""
    import make_feed

    make_feed.main()
