"""Tests for the Dashboard and Zone models."""
from pathlib import Path

from tabl import Workbook, ZoneType


def test_dashboard_properties(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    assert db.name == "Sales Dashboard"
    assert db.width == 1200
    assert db.height == 800


def test_set_dashboard_size(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    db.set_size(1920, 1080)
    assert db.width == 1920
    assert db.height == 1080


def test_dashboard_rename(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    db.name = "Revenue Dashboard"
    assert db.name == "Revenue Dashboard"


def test_root_zone(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    root = db.root_zone
    assert root is not None
    assert root.id == 1
    assert root.zone_type == ZoneType.LAYOUT_BASIC


def test_all_zones(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    zones = db.all_zones
    # Root + title + 2 worksheets + filter + paramctrl = 6
    assert len(zones) == 6


def test_worksheet_zones(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    ws_zones = db.worksheet_zones
    names = [z.worksheet_name for z in ws_zones]
    assert "Sales Overview" in names
    assert "Region Map" in names


def test_find_zone_by_id(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    zone = db.find_zone(3)
    assert zone is not None
    assert zone.worksheet_name == "Sales Overview"


def test_find_zone_by_worksheet(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    zone = db.find_zone_by_worksheet("Region Map")
    assert zone is not None
    assert zone.id == 4


def test_zone_coordinates(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    zone = db.find_zone(3)
    assert zone.x == 0
    assert zone.y == 5000
    assert zone.w == 60000
    assert zone.h == 60000


def test_zone_resize(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    zone = db.find_zone(3)
    zone.set_size_pct(50.0, 70.0)
    assert zone.w == 50000
    assert zone.h == 70000


def test_zone_reposition(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    zone = db.find_zone(3)
    zone.set_position_pct(10.0, 15.0)
    assert zone.x == 10000
    assert zone.y == 15000


def test_add_child_zone(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    root = db.root_zone
    new_id = db.next_zone_id()
    new_zone = root.add_child_zone(
        zone_id=new_id,
        worksheet_name="New Sheet",
        x=0, y=90000, w=100000, h=10000,
    )
    assert new_zone.id == new_id
    assert new_zone.worksheet_name == "New Sheet"
    assert len(db.all_zones) == 7


def test_remove_child_zone(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    root = db.root_zone
    removed = root.remove_child_zone(4)  # Region Map zone
    assert removed
    assert db.find_zone(4) is None
    assert len(db.all_zones) == 5


def test_zone_type_filter(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    zone = db.find_zone(5)
    assert zone.zone_type == ZoneType.FILTER


def test_zone_type_paramctrl(sample_twb: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    zone = db.find_zone(6)
    assert zone.zone_type == ZoneType.PARAMCTRL


def test_dashboard_roundtrip(sample_twb: Path, tmp_path: Path):
    wb = Workbook(sample_twb)
    db = wb.get_dashboard("Sales Dashboard")
    db.set_size(1920, 1080)
    zone = db.find_zone_by_worksheet("Sales Overview")
    zone.set_size_pct(80.0, 90.0)

    output = tmp_path / "dash_test.twb"
    wb.save_as(output)

    wb2 = Workbook(output)
    db2 = wb2.get_dashboard("Sales Dashboard")
    assert db2.width == 1920
    assert db2.height == 1080
    zone2 = db2.find_zone_by_worksheet("Sales Overview")
    assert zone2.w == 80000
    assert zone2.h == 90000
