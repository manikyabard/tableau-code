"""Workbook — the top-level entry point for loading and manipulating Tableau files."""
from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence

from lxml import etree

from tabl._constants import (
    ActionType,
    ActivationType,
    FieldRole,
    FieldType,
    ParamDataType,
    ParamDomainType,
)
from tabl._packaging import load, save_twb, save_twbx
from tabl._xml_helpers import get_or_create
from tabl.action import Action, create_action
from tabl.dashboard import Dashboard
from tabl.datasource import Datasource
from tabl.exceptions import (
    DashboardNotFoundError,
    DatasourceNotFoundError,
    ParameterNotFoundError,
    WorksheetNotFoundError,
)
from tabl.parameter import Parameter, ParamValue, create_parameter
from tabl.worksheet import Worksheet


class Workbook:
    """
    Main entry point for working with Tableau workbooks.

    Usage:
        wb = Workbook("path/to/workbook.twb")   # or .twbx
        for ws in wb.worksheets:
            print(ws.name, ws.mark_type)
        wb.save()
    """

    def __init__(self, path: str | Path) -> None:
        self._original_path = Path(path)
        self._tree, self._twb_path, self._is_twbx = load(path)
        self._root = self._tree.getroot()

    # --- File I/O ---

    def save(self) -> None:
        """Save back to the original file."""
        self.save_as(self._original_path)

    def save_as(self, path: str | Path) -> None:
        """Save to a new path. Extension determines format (.twb or .twbx)."""
        path = Path(path)
        if path.suffix == ".twbx" and self._is_twbx:
            save_twbx(self._tree, self._twb_path, path)
        else:
            save_twb(self._tree, path)

    @property
    def xml_tree(self) -> etree._ElementTree:
        """Escape hatch: access the raw lxml tree for advanced manipulation."""
        return self._tree

    @property
    def source_platform(self) -> str:
        return self._root.get("source-platform", "")

    @property
    def version(self) -> str:
        return self._root.get("version", "")

    # --- Datasources ---

    @property
    def datasources(self) -> list[Datasource]:
        ds_el = self._root.find("datasources")
        if ds_el is None:
            return []
        return [Datasource(d) for d in ds_el.findall("datasource")]

    def get_datasource(self, name_or_caption: str) -> Datasource:
        """Get a datasource by internal name or caption."""
        for ds in self.datasources:
            if ds.name == name_or_caption or ds.caption == name_or_caption:
                return ds
        raise DatasourceNotFoundError(f"Datasource not found: {name_or_caption!r}")

    @property
    def _parameters_datasource(self) -> Optional[Datasource]:
        for ds in self.datasources:
            if ds.is_parameters:
                return ds
        return None

    def _get_or_create_parameters_ds(self) -> etree._Element:
        """Get or create the Parameters datasource XML element."""
        ds_el = get_or_create(self._root, "datasources")
        for d in ds_el.findall("datasource"):
            if d.get("name") == "Parameters":
                return d
        param_ds = etree.SubElement(ds_el, "datasource", {
            "name": "Parameters",
            "hasconnection": "false",
            "inline": "true",
        })
        return param_ds

    def swap_datasource_connection(
        self,
        datasource_name: str,
        server: Optional[str] = None,
        dbname: Optional[str] = None,
        username: Optional[str] = None,
        port: Optional[str] = None,
        filename: Optional[str] = None,
        schema: Optional[str] = None,
    ) -> None:
        """Update connection properties on a datasource."""
        ds = self.get_datasource(datasource_name)
        for conn in ds.connections:
            if server is not None:
                conn.server = server
            if dbname is not None:
                conn.dbname = dbname
            if username is not None:
                conn.username = username
            if port is not None:
                conn.port = port
            if filename is not None:
                conn.filename = filename
            if schema is not None:
                conn.schema = schema

    # --- Parameters ---

    @property
    def parameters(self) -> list[Parameter]:
        ds = self._parameters_datasource
        if ds is None:
            return []
        return [Parameter(c) for c in ds.xml_element.findall("column")
                if c.get("param-domain-type") is not None]

    def get_parameter(self, name_or_caption: str) -> Parameter:
        """Get a parameter by name or caption."""
        for p in self.parameters:
            if p.name == name_or_caption or p.caption == name_or_caption:
                return p
            # Also check without brackets
            if p.name.strip("[]") == name_or_caption:
                return p
        raise ParameterNotFoundError(f"Parameter not found: {name_or_caption!r}")

    def add_parameter(
        self,
        name: str,
        datatype: ParamDataType,
        current_value: ParamValue,
        caption: Optional[str] = None,
        domain_type: ParamDomainType = ParamDomainType.ALL,
    ) -> Parameter:
        """Create a new parameter in the workbook."""
        parent = self._get_or_create_parameters_ds()
        return create_parameter(
            parent, name, datatype, current_value,
            caption=caption or name, domain_type=domain_type,
        )

    def remove_parameter(self, name_or_caption: str) -> bool:
        """Remove a parameter. Returns True if found and removed."""
        param = self.get_parameter(name_or_caption)
        parent = param.xml_element.getparent()
        if parent is not None:
            parent.remove(param.xml_element)
            return True
        return False

    # --- Worksheets ---

    @property
    def worksheets(self) -> list[Worksheet]:
        ws_el = self._root.find("worksheets")
        if ws_el is None:
            return []
        return [Worksheet(w) for w in ws_el.findall("worksheet")]

    def get_worksheet(self, name: str) -> Worksheet:
        for ws in self.worksheets:
            if ws.name == name:
                return ws
        raise WorksheetNotFoundError(f"Worksheet not found: {name!r}")

    # --- Dashboards ---

    @property
    def dashboards(self) -> list[Dashboard]:
        db_el = self._root.find("dashboards")
        if db_el is None:
            return []
        return [Dashboard(d) for d in db_el.findall("dashboard")]

    def get_dashboard(self, name: str) -> Dashboard:
        for db in self.dashboards:
            if db.name == name:
                return db
        raise DashboardNotFoundError(f"Dashboard not found: {name!r}")

    # --- Actions ---

    @property
    def actions(self) -> list[Action]:
        act_el = self._root.find("actions")
        if act_el is None:
            return []
        return [Action(a) for a in act_el.findall("action")]

    def add_action(
        self,
        name: str,
        action_type: ActionType,
        activation: ActivationType = ActivationType.SELECT,
        source_worksheet: Optional[str] = None,
        source_dashboard: Optional[str] = None,
        target_worksheets: Optional[Sequence[str]] = None,
        target_dashboard: Optional[str] = None,
        url: Optional[str] = None,
    ) -> Action:
        """Create a new action in the workbook."""
        actions_el = get_or_create(self._root, "actions")
        return create_action(
            actions_el, name, action_type, activation,
            source_worksheet, source_dashboard,
            target_worksheets, target_dashboard, url,
        )

    def remove_action(self, name: str) -> bool:
        """Remove an action by name/caption. Returns True if found."""
        for action in self.actions:
            if action.name == name:
                parent = action.xml_element.getparent()
                if parent is not None:
                    parent.remove(action.xml_element)
                    return True
        return False

    # --- Calculated fields (convenience) ---

    def add_calculated_field(
        self,
        datasource_name: str,
        name: str,
        formula: str,
        datatype: str = "string",
        role: FieldRole = FieldRole.DIMENSION,
        field_type: FieldType = FieldType.NOMINAL,
        caption: Optional[str] = None,
    ):
        """Add a calculated field to a specific datasource."""
        ds = self.get_datasource(datasource_name)
        return ds.add_calculated_field(name, formula, datatype, role, field_type, caption)

    def __repr__(self) -> str:
        return (
            f"Workbook({self._original_path.name!r}, "
            f"worksheets={len(self.worksheets)}, "
            f"dashboards={len(self.dashboards)}, "
            f"parameters={len(self.parameters)})"
        )
