"""Tests for the Filter model."""
from pathlib import Path

from tabl import Workbook, FilterClass


def test_categorical_filter(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    f = ws.filters[0]
    assert f.filter_class == FilterClass.CATEGORICAL
    assert "Region" in f.column


def test_included_values(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    f = ws.filters[0]
    values = f.included_values
    assert len(values) == 2
    assert '"East"' in values
    assert '"West"' in values


def test_set_included_values_single(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    f = ws.filters[0]
    f.set_included_values(['"Central"'])
    assert f.included_values == ['"Central"']


def test_set_included_values_multiple(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    f = ws.filters[0]
    f.set_included_values(['"East"', '"South"', '"West"'])
    values = f.included_values
    assert len(values) == 3


def test_get_filter_by_column(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    f = ws.get_filter("[federated.1abc].[none:Region:nk]")
    assert f is not None
    assert f.filter_class == FilterClass.CATEGORICAL
