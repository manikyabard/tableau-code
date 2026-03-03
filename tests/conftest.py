"""Shared fixtures for tabl tests."""
import shutil
import tempfile
from pathlib import Path

import pytest

ASSETS = Path(__file__).parent / "assets"
SAMPLE_TWB = ASSETS / "sample.twb"


@pytest.fixture
def sample_twb(tmp_path: Path) -> Path:
    """Copy sample.twb to a temp directory so tests can modify it."""
    dest = tmp_path / "sample.twb"
    shutil.copy2(SAMPLE_TWB, dest)
    return dest


@pytest.fixture
def sample_twbx(tmp_path: Path) -> Path:
    """Create a .twbx (ZIP) from the sample .twb."""
    import zipfile
    twbx_path = tmp_path / "sample.twbx"
    with zipfile.ZipFile(str(twbx_path), "w") as zf:
        zf.write(str(SAMPLE_TWB), "sample.twb")
    return twbx_path
