"""Tests for .twb/.twbx file I/O and packaging."""
import zipfile
from pathlib import Path

import pytest

from tabl import Workbook
from tabl._packaging import inject_file_into_twbx


def test_twbx_contains_twb(sample_twbx: Path):
    with zipfile.ZipFile(str(sample_twbx)) as zf:
        names = zf.namelist()
        assert any(n.endswith(".twb") for n in names)


def test_load_and_save_twbx(sample_twbx: Path, tmp_path: Path):
    wb = Workbook(sample_twbx)
    output = tmp_path / "resaved.twbx"
    wb.save_as(output)
    assert output.exists()
    assert zipfile.is_zipfile(str(output))

    wb2 = Workbook(output)
    assert len(wb2.worksheets) == 2


def test_inject_file_into_twbx(sample_twbx: Path, tmp_path: Path):
    # Create a dummy file to inject
    dummy = tmp_path / "dummy.hyper"
    dummy.write_bytes(b"fake hyper data")

    inject_file_into_twbx(sample_twbx, dummy, "Data/extract.hyper")

    with zipfile.ZipFile(str(sample_twbx)) as zf:
        names = zf.namelist()
        assert "Data/extract.hyper" in names
        assert zf.read("Data/extract.hyper") == b"fake hyper data"


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        Workbook("/nonexistent/path.twb")
