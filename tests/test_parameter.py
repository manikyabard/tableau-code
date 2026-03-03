"""Tests for the Parameter model."""
from pathlib import Path

from tabl import Workbook, ParamDataType, ParamDomainType


def test_parameter_list(sample_twb: Path):
    wb = Workbook(sample_twb)
    p = wb.get_parameter("Region Selector")
    assert p.datatype == ParamDataType.STRING
    assert p.domain_type == ParamDomainType.LIST
    members = p.list_members
    assert len(members) == 4
    values = [m["value"] for m in members]
    assert '"East"' in values


def test_parameter_range(sample_twb: Path):
    wb = Workbook(sample_twb)
    p = wb.get_parameter("Top N")
    assert p.datatype == ParamDataType.INTEGER
    assert p.domain_type == ParamDomainType.RANGE
    assert p.range_min == "5"
    assert p.range_max == "50"
    assert p.range_step == "5"
    assert p.current_value == "10"


def test_set_current_value(sample_twb: Path):
    wb = Workbook(sample_twb)
    p = wb.get_parameter("Top N")
    p.current_value = 25
    assert p.current_value == "25"


def test_set_list_members(sample_twb: Path):
    wb = Workbook(sample_twb)
    p = wb.get_parameter("Region Selector")
    p.set_list([
        {"value": "North", "alias": "Northern Region"},
        {"value": "South"},
    ])
    members = p.list_members
    assert len(members) == 2
    assert members[0]["value"] == "North"
    assert members[0]["alias"] == "Northern Region"


def test_set_range(sample_twb: Path):
    wb = Workbook(sample_twb)
    p = wb.get_parameter("Top N")
    p.set_range(1, 100, step=10)
    assert p.range_min == "1"
    assert p.range_max == "100"
    assert p.range_step == "10"
    assert p.domain_type == ParamDomainType.RANGE


def test_set_all_values(sample_twb: Path):
    wb = Workbook(sample_twb)
    p = wb.get_parameter("Region Selector")
    p.set_all_values()
    assert p.domain_type == ParamDomainType.ALL
    assert len(p.list_members) == 0


def test_add_parameter(sample_twb: Path):
    wb = Workbook(sample_twb)
    p = wb.add_parameter(
        name="Confidence",
        datatype=ParamDataType.REAL,
        current_value=0.95,
        caption="Confidence Level",
    )
    assert p.caption == "Confidence Level"
    assert p.current_value == "0.95"

    # Should be findable now
    found = wb.get_parameter("Confidence Level")
    assert found.caption == "Confidence Level"


def test_remove_parameter(sample_twb: Path):
    wb = Workbook(sample_twb)
    assert len(wb.parameters) == 2
    removed = wb.remove_parameter("Region Selector")
    assert removed
    assert len(wb.parameters) == 1


def test_parameter_roundtrip(sample_twb: Path, tmp_path: Path):
    wb = Workbook(sample_twb)
    wb.add_parameter(
        name="New Param",
        datatype=ParamDataType.STRING,
        current_value="hello",
        caption="New Param",
        domain_type=ParamDomainType.LIST,
    )
    wb.get_parameter("New Param").set_list(["a", "b", "c"])

    output = tmp_path / "param_test.twb"
    wb.save_as(output)

    wb2 = Workbook(output)
    p = wb2.get_parameter("New Param")
    assert p.domain_type == ParamDomainType.LIST
    assert len(p.list_members) == 3
