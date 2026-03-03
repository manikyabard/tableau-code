"""Tests for Datasource, Connection, and Column models."""
from pathlib import Path

from tabl import Workbook, FieldRole, FieldType


def test_datasource_properties(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    assert ds.name == "federated.1abc"
    assert ds.caption == "Sample - Superstore"
    assert not ds.is_parameters


def test_parameters_datasource(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Parameters")
    assert ds.is_parameters


def test_connections(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    conns = ds.connections
    assert len(conns) == 1
    assert conns[0].class_name == "excel-direct"
    assert conns[0].filename == "superstore.xlsx"


def test_connection_setters(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    conn = ds.connections[0]
    conn.server = "newserver"
    conn.dbname = "newdb"
    conn.username = "newuser"
    conn.port = "5432"
    assert conn.server == "newserver"
    assert conn.dbname == "newdb"
    assert conn.username == "newuser"
    assert conn.port == "5432"


def test_columns(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    cols = ds.columns
    names = [c.name for c in cols]
    assert "[Category]" in names
    assert "[Sales]" in names
    assert "[Profit]" in names


def test_get_column(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    col = ds.get_column("[Sales]")
    assert col is not None
    assert col.datatype == "real"
    assert col.role == FieldRole.MEASURE
    assert col.field_type == FieldType.QUANTITATIVE


def test_get_column_without_brackets(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    col = ds.get_column("Sales")
    assert col is not None


def test_calculated_field(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    col = ds.get_column("[Calculation_001]")
    assert col is not None
    assert col.is_calculated
    assert col.formula == "SUM([Profit])/SUM([Sales])"
    assert col.caption == "Profit Ratio"


def test_add_calculated_field(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    col = ds.add_calculated_field(
        name="[Calculation_new]",
        formula="[Sales] * 2",
        datatype="real",
        role=FieldRole.MEASURE,
        field_type=FieldType.QUANTITATIVE,
        caption="Double Sales",
    )
    assert col.name == "[Calculation_new]"
    assert col.formula == "[Sales] * 2"
    assert col.caption == "Double Sales"

    # Verify it's in the datasource
    found = ds.get_column("[Calculation_new]")
    assert found is not None


def test_remove_column(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    assert ds.get_column("[Category]") is not None
    removed = ds.remove_column("[Category]")
    assert removed
    assert ds.get_column("[Category]") is None


def test_column_hidden(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    col = ds.get_column("[Category]")
    assert not col.hidden
    col.hidden = True
    assert col.hidden


def test_column_caption_setter(sample_twb: Path):
    wb = Workbook(sample_twb)
    ds = wb.get_datasource("Sample - Superstore")
    col = ds.get_column("[Category]")
    col.caption = "Product Category"
    assert col.caption == "Product Category"
