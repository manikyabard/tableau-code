"""Tests for the Workbook class (top-level entry point)."""
from pathlib import Path

import pytest

from tabl import Workbook
from tabl.exceptions import (
    DashboardNotFoundError,
    DatasourceNotFoundError,
    ParameterNotFoundError,
    WorksheetNotFoundError,
)


def test_load_twb(sample_twb: Path):
    wb = Workbook(sample_twb)
    assert wb.version == "18.1"
    assert wb.source_platform == "win"


def test_load_twbx(sample_twbx: Path):
    wb = Workbook(sample_twbx)
    assert wb.version == "18.1"


def test_worksheets(sample_twb: Path):
    wb = Workbook(sample_twb)
    names = [ws.name for ws in wb.worksheets]
    assert "Sales Overview" in names
    assert "Region Map" in names
    assert len(wb.worksheets) == 2


def test_get_worksheet(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    assert ws.name == "Sales Overview"


def test_get_worksheet_not_found(sample_twb: Path):
    wb = Workbook(sample_twb)
    with pytest.raises(WorksheetNotFoundError):
        wb.get_worksheet("Nonexistent")


def test_dashboards(sample_twb: Path):
    wb = Workbook(sample_twb)
    assert len(wb.dashboards) == 1
    assert wb.dashboards[0].name == "Sales Dashboard"


def test_get_dashboard(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    assert db.name == "Sales Dashboard"


def test_get_dashboard_not_found(sample_twb: Path):
    wb = Workbook(sample_twb)
    with pytest.raises(DashboardNotFoundError):
        wb.get_dashboard("Nonexistent")


def test_datasources(sample_twb: Path):
    wb = Workbook(sample_twb)
    # Parameters + one real datasource
    assert len(wb.datasources) == 2


def test_get_datasource_by_caption(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    assert ds.caption == "Sample - Superstore"


def test_get_datasource_not_found(sample_twb: Path):
    wb = Workbook(sample_twb)
    with pytest.raises(DatasourceNotFoundError):
        wb.get_datasource("Nonexistent")


def test_parameters(sample_twb: Path):
    wb = Workbook(sample_twb)
    assert len(wb.parameters) == 2


def test_get_parameter(sample_twb: Path):
    wb = Workbook(sample_twb)
    p = wb.get_parameter("Region Selector")
    assert p.caption == "Region Selector"


def test_get_parameter_not_found(sample_twb: Path):
    wb = Workbook(sample_twb)
    with pytest.raises(ParameterNotFoundError):
        wb.get_parameter("Nonexistent")


def test_actions(sample_twb: Path):
    wb = Workbook(sample_twb)
    assert len(wb.actions) == 2


def test_save_twb(sample_twb: Path, tmp_path: Path):
    wb = Workbook(sample_twb)
    output = tmp_path / "output.twb"
    wb.save_as(output)
    assert output.exists()
    # Reload and verify
    wb2 = Workbook(output)
    assert len(wb2.worksheets) == 2


def test_save_twbx(sample_twbx: Path, tmp_path: Path):
    wb = Workbook(sample_twbx)
    output = tmp_path / "output.twbx"
    wb.save_as(output)
    assert output.exists()
    # Reload and verify
    wb2 = Workbook(output)
    assert len(wb2.worksheets) == 2


def test_repr(sample_twb: Path):
    wb = Workbook(sample_twb)
    r = repr(wb)
    assert "sample.twb" in r
    assert "worksheets=2" in r
    assert "dashboards=1" in r
    assert "parameters=2" in r


def test_swap_datasource_connection(sample_twb: Path, tmp_path: Path):
    wb = Workbook(sample_twb)
    wb.swap_datasource_connection(
        "Sample - Superstore",
        filename="new_data.xlsx",
    )
    ds = wb.get_datasource("Sample - Superstore")
    assert ds.connections[0].filename == "new_data.xlsx"

    output = tmp_path / "swapped.twb"
    wb.save_as(output)
    wb2 = Workbook(output)
    assert wb2.get_datasource("Sample - Superstore").connections[0].filename == "new_data.xlsx"
