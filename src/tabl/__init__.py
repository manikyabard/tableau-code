"""
tabl — Programmatic manipulation of Tableau Desktop workbook files.

Usage:
    from tabl import Workbook
    wb = Workbook("dashboard.twb")
    for ws in wb.worksheets:
        print(ws.name, ws.mark_type)
    wb.save_as("modified.twb")
"""
from tabl._version import __version__
from tabl.workbook import Workbook
from tabl.datasource import Datasource, Connection, Column
from tabl.parameter import Parameter
from tabl.worksheet import Worksheet, Pane, Encoding
from tabl.dashboard import Dashboard, Zone
from tabl.action import Action
from tabl.filter import Filter
from tabl._constants import (
    MarkType,
    ParamDomainType,
    ParamDataType,
    FieldRole,
    FieldType,
    ActionType,
    ActivationType,
    FilterClass,
    ZoneType,
    ZoneMode,
    EncodingType,
)
from tabl.exceptions import (
    TablError,
    WorkbookParseError,
    WorkbookVersionError,
    PackagingError,
    DatasourceNotFoundError,
    WorksheetNotFoundError,
    DashboardNotFoundError,
    ParameterNotFoundError,
    ZoneNotFoundError,
    ExtractDependencyError,
)

__all__ = [
    "__version__",
    "Workbook",
    "Datasource", "Connection", "Column",
    "Parameter",
    "Worksheet", "Pane", "Encoding",
    "Dashboard", "Zone",
    "Action",
    "Filter",
    "MarkType", "ParamDomainType", "ParamDataType",
    "FieldRole", "FieldType",
    "ActionType", "ActivationType",
    "FilterClass", "ZoneType", "ZoneMode", "EncodingType",
    "TablError", "WorkbookParseError", "WorkbookVersionError",
    "PackagingError", "DatasourceNotFoundError",
    "WorksheetNotFoundError", "DashboardNotFoundError",
    "ParameterNotFoundError", "ZoneNotFoundError",
    "ExtractDependencyError",
]
