"""Tests for the Action model."""
from pathlib import Path

from tabl import Workbook, ActionType, ActivationType


def test_actions_list(sample_twb: Path):
    wb = Workbook(sample_twb)
    assert len(wb.actions) == 2


def test_filter_action(sample_twb: Path):
    wb = Workbook(sample_twb)
    action = wb.actions[0]
    assert action.name == "Filter by Region"
    assert action.action_type == ActionType.FILTER
    assert action.activation == ActivationType.SELECT
    assert "Region Map" in action.source_worksheets
    assert "Sales Detail" in action.target_worksheets
    assert action.source_dashboard == "Sales Dashboard"


def test_url_action(sample_twb: Path):
    wb = Workbook(sample_twb)
    action = wb.actions[1]
    assert action.name == "Open Website"
    assert action.action_type == ActionType.URL
    assert action.activation == ActivationType.MENU
    assert action.url == "https://example.com"


def test_url_setter(sample_twb: Path):
    wb = Workbook(sample_twb)
    action = wb.actions[1]
    action.url = "https://newsite.com"
    assert action.url == "https://newsite.com"


def test_activation_setter(sample_twb: Path):
    wb = Workbook(sample_twb)
    action = wb.actions[0]
    action.activation = ActivationType.HOVER
    assert action.activation == ActivationType.HOVER


def test_add_action(sample_twb: Path):
    wb = Workbook(sample_twb)
    action = wb.add_action(
        name="Highlight Category",
        action_type=ActionType.HIGHLIGHT,
        activation=ActivationType.HOVER,
        source_worksheet="Sales Overview",
        source_dashboard="Sales Dashboard",
        target_worksheets=["Region Map"],
        target_dashboard="Sales Dashboard",
    )
    assert action.name == "Highlight Category"
    assert action.action_type == ActionType.HIGHLIGHT
    assert len(wb.actions) == 3


def test_add_url_action(sample_twb: Path):
    wb = Workbook(sample_twb)
    action = wb.add_action(
        name="Visit Portal",
        action_type=ActionType.URL,
        activation=ActivationType.MENU,
        source_worksheet="Sales Overview",
        source_dashboard="Sales Dashboard",
        url="https://portal.example.com/<Customer>",
    )
    assert action.url == "https://portal.example.com/<Customer>"


def test_remove_action(sample_twb: Path):
    wb = Workbook(sample_twb)
    assert len(wb.actions) == 2
    removed = wb.remove_action("Filter by Region")
    assert removed
    assert len(wb.actions) == 1


def test_set_source(sample_twb: Path):
    wb = Workbook(sample_twb)
    action = wb.actions[0]
    action.set_source("New Sheet", "New Dashboard")
    assert action.source_worksheets == ["New Sheet"]
    assert action.source_dashboard == "New Dashboard"


def test_clear_and_add_targets(sample_twb: Path):
    wb = Workbook(sample_twb)
    action = wb.actions[0]
    action.clear_targets()
    assert len(action.target_worksheets) == 0
    action.add_target("Sheet A", "Dashboard 1")
    action.add_target("Sheet B", "Dashboard 1")
    assert len(action.target_worksheets) == 2


def test_action_roundtrip(sample_twb: Path, tmp_path: Path):
    wb = Workbook(sample_twb)
    wb.add_action(
        name="New Filter",
        action_type=ActionType.FILTER,
        source_worksheet="Sales Overview",
        source_dashboard="Sales Dashboard",
        target_worksheets=["Region Map"],
        target_dashboard="Sales Dashboard",
    )

    output = tmp_path / "action_test.twb"
    wb.save_as(output)

    wb2 = Workbook(output)
    assert len(wb2.actions) == 3
    names = [a.name for a in wb2.actions]
    assert "New Filter" in names
