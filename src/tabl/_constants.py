"""Enums and constants for Tableau workbook structures."""
from enum import Enum

# Zone coordinate system: Tableau uses 0-100000 scale where 100000 = 100%
ZONE_SCALE = 100_000


class MarkType(str, Enum):
    AUTOMATIC = "Automatic"
    BAR = "Bar"
    LINE = "Line"
    AREA = "Area"
    SQUARE = "Square"
    CIRCLE = "Circle"
    SHAPE = "Shape"
    TEXT = "Text"
    MAP = "Map"
    PIE = "Pie"
    GANTT_BAR = "Gantt Bar"
    POLYGON = "Polygon"
    DENSITY = "Density"


class ParamDomainType(str, Enum):
    ALL = "all"
    LIST = "list"
    RANGE = "range"


class ParamDataType(str, Enum):
    STRING = "string"
    INTEGER = "integer"
    REAL = "real"
    BOOLEAN = "boolean"
    DATE = "date"
    DATETIME = "datetime"


class FieldRole(str, Enum):
    DIMENSION = "dimension"
    MEASURE = "measure"


class FieldType(str, Enum):
    ORDINAL = "ordinal"
    NOMINAL = "nominal"
    QUANTITATIVE = "quantitative"


class ActionType(str, Enum):
    FILTER = "filter"
    HIGHLIGHT = "highlight"
    URL = "url"
    GO_TO_SHEET = "goto-sheet"
    PARAMETER = "param"
    SET = "set"


class ActivationType(str, Enum):
    HOVER = "hover"
    SELECT = "select"
    MENU = "menu"


class FilterClass(str, Enum):
    CATEGORICAL = "categorical"
    QUANTITATIVE = "quantitative"
    RELATIVE_DATE = "relative-date"


class ZoneType(str, Enum):
    LAYOUT_BASIC = "layout-basic"
    LAYOUT_FLOW = "layout-flow"
    WORKSHEET = ""
    FILTER = "filter"
    PARAMCTRL = "paramctrl"
    TITLE = "title"
    TEXT = "text"
    BITMAP = "bitmap"
    COLOR = "color"
    SIZE = "size"
    SHAPE = "shape"
    EMPTY = "empty"


class ZoneMode(str, Enum):
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"


class EncodingType(str, Enum):
    COLOR = "color"
    SIZE = "size"
    SHAPE = "shape"
    TEXT = "text"
    TOOLTIP = "tooltip"
    LOD = "lod"
    PATH = "path"
