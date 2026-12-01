import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture
def ctx(tmp_path, monkeypatch):
    monkeypatch.setenv("AIMAI_HOME", str(tmp_path))
    from app.core.context import AppContext
    c = AppContext.create(tmp_path)
    yield c
    c.db.close()
