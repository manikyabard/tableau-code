"""Custom exception hierarchy for tabl."""


class TablError(Exception):
    """Base exception for all tabl errors."""


class WorkbookParseError(TablError):
    """Failed to parse workbook XML."""


class WorkbookVersionError(TablError):
    """Workbook version is not supported."""


class PackagingError(TablError):
    """Error during .twbx packaging/unpackaging."""


class DatasourceNotFoundError(TablError):
    """Datasource not found in workbook."""


class WorksheetNotFoundError(TablError):
    """Worksheet not found in workbook."""


class DashboardNotFoundError(TablError):
    """Dashboard not found in workbook."""


class ParameterNotFoundError(TablError):
    """Parameter not found in workbook."""


class ZoneNotFoundError(TablError):
    """Dashboard zone not found."""


class ExtractDependencyError(TablError):
    """Missing optional dependency for extract operations."""
