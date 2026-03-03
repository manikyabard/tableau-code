"""Tests for the Worksheet model."""
from pathlib import Path

from tabl import Workbook, MarkType, EncodingType


def test_worksheet_name(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    assert ws.name == "Sales Overview"


def test_worksheet_rename(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    ws.name = "Revenue Overview"
    assert ws.name == "Revenue Overview"


def test_mark_type(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    assert ws.mark_type == MarkType.BAR


def test_mark_type_setter(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    ws.mark_type = MarkType.LINE
    assert ws.mark_type == MarkType.LINE


def test_rows_cols(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    assert "[sum:Sales:qk]" in ws.rows
    assert "[none:Category:nk]" in ws.cols


def test_rows_setter(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    ws.rows = "[federated.1abc].[sum:Profit:qk]"
    assert ws.rows == "[federated.1abc].[sum:Profit:qk]"


def test_row_fields(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    fields = ws.row_fields
    assert len(fields) == 1
    assert fields[0].field == "sum:Sales:qk"
    assert fields[0].datasource == "federated.1abc"


def test_panes(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    panes = ws.panes
    assert len(panes) == 1


def test_primary_pane(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    pane = ws.primary_pane
    assert pane is not None
    assert pane.mark_type == MarkType.BAR


def test_encodings(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    pane = ws.primary_pane
    encs = pane.encodings
    types = [e.encoding_type for e in encs]
    assert EncodingType.COLOR in types
    assert EncodingType.SIZE in types
    assert EncodingType.TOOLTIP in types


def test_get_encoding(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    pane = ws.primary_pane
    color = pane.get_encoding(EncodingType.COLOR)
    assert color is not None
    assert "Category" in color.column


def test_set_encoding(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    pane = ws.primary_pane
    pane.set_encoding(EncodingType.COLOR, "[federated.1abc].[none:Region:nk]")
    color = pane.get_encoding(EncodingType.COLOR)
    assert "Region" in color.column


def test_remove_encoding(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    pane = ws.primary_pane
    pane.remove_encoding(EncodingType.SIZE)
    assert pane.get_encoding(EncodingType.SIZE) is None


def test_filters(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    filters = ws.filters
    assert len(filters) == 1
    assert "Region" in filters[0].column


def test_datasource_names(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Sales Overview")
    assert "federated.1abc" in ws.datasource_names


def test_map_worksheet(sample_twb: Path):
    wb = Workbook(sample_twb)
    ws = wb.get_worksheet("Region Map")
    assert ws.mark_type == MarkType.MAP
