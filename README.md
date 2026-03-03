# tabl

Programmatic manipulation of Tableau Desktop workbook files (`.twb`, `.twbx`) in Python.

No existing Python library provides structured APIs for manipulating Tableau dashboard layouts, visualizations, worksheets, actions, or formatting. `tabl` fills that gap — it wraps `lxml` to give you Pythonic access to the full XML structure of Tableau workbooks.

## Installation

```bash
pip install -e .

# With extract support (DataFrame <-> .hyper via pantab):
pip install -e ".[extract]"

# With dev tools (pytest, ruff, mypy):
pip install -e ".[dev]"
```

### Conda environment (recommended)

```bash
conda create -n tabl python=3.11 -y
conda activate tabl
pip install -e ".[dev,extract]"
```

## Quick Start

```python
from tabl import Workbook, MarkType, ParamDataType

wb = Workbook("dashboard.twb")  # or .twbx

# Inspect the workbook
print(wb)
# Workbook('dashboard.twb', worksheets=3, dashboards=1, parameters=2)

for ws in wb.worksheets:
    print(f"  {ws.name}: {ws.mark_type.value}")

wb.save_as("modified.twb")
```

## Usage

### Parameters

```python
from tabl import Workbook, ParamDataType, ParamDomainType

wb = Workbook("report.twb")

# Read parameters
for p in wb.parameters:
    print(f"{p.caption}: {p.current_value} ({p.domain_type.value})")

# Update a parameter value
p = wb.get_parameter("Date Start")
p.current_value = "2025-01-01"

# Update list members
region = wb.get_parameter("Region Filter")
region.set_list([
    {"value": "US-East", "alias": "East Coast"},
    {"value": "US-West", "alias": "West Coast"},
])

# Update range
top_n = wb.get_parameter("Top N")
top_n.set_range(1, 100, step=5)

# Create a new parameter
wb.add_parameter(
    name="Confidence Level",
    datatype=ParamDataType.REAL,
    current_value=0.95,
    caption="Confidence Level",
    domain_type=ParamDomainType.RANGE,
)

wb.save()
```

### Worksheets

```python
from tabl import Workbook, MarkType, EncodingType

wb = Workbook("viz.twb")
ws = wb.get_worksheet("Sales Overview")

# Change mark type
ws.mark_type = MarkType.LINE

# Read shelves
print(f"Rows: {ws.rows}")
print(f"Cols: {ws.cols}")
print(f"Row fields: {ws.row_fields}")

# Modify encodings
pane = ws.primary_pane
pane.set_encoding(EncodingType.COLOR, "[federated.xxx].[none:Region:nk]")
pane.remove_encoding(EncodingType.SIZE)

# Read filters
for f in ws.filters:
    print(f"{f.column}: {f.included_values}")

wb.save()
```

### Dashboards

```python
from tabl import Workbook, ZoneType

wb = Workbook("dashboard.twb")
db = wb.get_dashboard("Executive Summary")

# Resize the dashboard
db.set_size(1920, 1080)

# Inspect the zone tree
for zone in db.all_zones:
    ws = zone.worksheet_name or f"({zone.zone_type.value})"
    print(f"Zone {zone.id}: {ws} @ ({zone.x},{zone.y}) {zone.w}x{zone.h}")

# Resize and reposition a worksheet zone
zone = db.find_zone_by_worksheet("Sales Chart")
zone.set_size_pct(60.0, 80.0)    # 60% width, 80% height
zone.set_position_pct(5.0, 10.0) # 5% from left, 10% from top

# Add a new zone
root = db.root_zone
new_zone = root.add_child_zone(
    zone_id=db.next_zone_id(),
    worksheet_name="KPI Summary",
    x=0, y=0, w=50000, h=20000,  # 50% wide, 20% tall
)

# Remove a zone
root.remove_child_zone(zone_id=5)

wb.save()
```

### Actions

```python
from tabl import Workbook, ActionType, ActivationType

wb = Workbook("interactive.twb")

# List actions
for a in wb.actions:
    print(f"{a.name}: {a.action_type.value} on {a.activation.value}")

# Add a filter action
wb.add_action(
    name="Filter by Region",
    action_type=ActionType.FILTER,
    activation=ActivationType.SELECT,
    source_worksheet="Region Map",
    source_dashboard="Main",
    target_worksheets=["Sales Detail", "Product Mix"],
    target_dashboard="Main",
)

# Add a URL action
wb.add_action(
    name="Open Portal",
    action_type=ActionType.URL,
    activation=ActivationType.MENU,
    source_worksheet="Customer List",
    source_dashboard="Main",
    url="https://portal.example.com/customer/<Customer ID>",
)

# Remove an action
wb.remove_action("Old Highlight")

wb.save()
```

### Datasources & Calculated Fields

```python
from tabl import Workbook, FieldRole, FieldType

wb = Workbook("report.twb")

# Swap datasource connection (e.g., point to a different database)
wb.swap_datasource_connection(
    "Sales Data",
    server="new-server.database.com",
    dbname="production_sales",
    username="report_user",
)

# Add a calculated field
ds = wb.get_datasource("Sales Data")
ds.add_calculated_field(
    name="[Profit Margin]",
    formula="SUM([Profit]) / SUM([Sales])",
    datatype="real",
    role=FieldRole.MEASURE,
    field_type=FieldType.QUANTITATIVE,
    caption="Profit Margin",
)

# Inspect columns
for col in ds.columns:
    calc = " (calculated)" if col.is_calculated else ""
    print(f"  {col.name}: {col.datatype} {col.role.value}{calc}")

wb.save()
```

### Extract Integration

Requires `pip install tabl[extract]` (installs `pantab` and `pandas`).

```python
import pandas as pd
from tabl.extract import (
    dataframe_to_hyper,
    hyper_to_dataframe,
    refresh_extract_from_dataframe,
)

# Create a .hyper file from a DataFrame
df = pd.read_csv("sales_data.csv")
dataframe_to_hyper(df, "output/sales.hyper", table="Extract")

# Read a .hyper file back
df = hyper_to_dataframe("output/sales.hyper", table="Extract")

# Replace the extract inside a .twbx
refresh_extract_from_dataframe(
    "dashboard.twbx",
    df,
    hyper_filename="Data/Extract.hyper",
    table="Extract",
)
```

### Dashboard Templating

A common workflow — load a template workbook, customize it for different clients, and save copies:

```python
from tabl import Workbook

template = Workbook("template.twbx")

# Swap to client's data
template.swap_datasource_connection(
    "Sales Data",
    server="client-b.database.com",
    dbname="client_b_sales",
)

# Customize
db = template.get_dashboard("Executive Summary")
db.name = "Client B - Executive Summary"
db.set_size(1920, 1080)

# Update parameters
p = template.get_parameter("Client Name")
p.current_value = "Client B"

template.save_as("deliverables/client_b_report.twbx")
```

### Raw XML Access

For anything the structured API doesn't cover, use the escape hatch:

```python
from lxml import etree
from tabl import Workbook

wb = Workbook("complex.twb")

# Access the raw lxml tree
tree = wb.xml_tree
root = tree.getroot()

# Do any lxml manipulation you want
for tooltip in root.iter("customized-tooltip"):
    print(etree.tostring(tooltip, pretty_print=True).decode())

wb.save()
```

## API Reference

### Core Classes

| Class | Description |
|-------|-------------|
| `Workbook` | Entry point — load/save `.twb`/`.twbx`, access all components |
| `Datasource` | Data connection with columns and calculated fields |
| `Connection` | Database/file connection properties |
| `Column` | Field definition (name, datatype, role, formula) |
| `Parameter` | Workbook parameter (all/list/range domains) |
| `Worksheet` | Visualization sheet (mark type, shelves, encodings, filters) |
| `Pane` | Single visualization layer within a worksheet |
| `Encoding` | Visual encoding (color, size, shape, text, tooltip) |
| `Dashboard` | Dashboard layout container |
| `Zone` | Layout zone in the dashboard zone tree |
| `Action` | Dashboard action (filter, highlight, URL, parameter, set) |
| `Filter` | Worksheet filter (categorical, quantitative, relative-date) |

### Enums

| Enum | Values |
|------|--------|
| `MarkType` | `AUTOMATIC`, `BAR`, `LINE`, `AREA`, `SQUARE`, `CIRCLE`, `SHAPE`, `TEXT`, `MAP`, `PIE`, `GANTT_BAR`, `POLYGON`, `DENSITY` |
| `EncodingType` | `COLOR`, `SIZE`, `SHAPE`, `TEXT`, `TOOLTIP`, `LOD`, `PATH` |
| `ZoneType` | `LAYOUT_BASIC`, `LAYOUT_FLOW`, `WORKSHEET`, `FILTER`, `PARAMCTRL`, `TITLE`, `TEXT`, `BITMAP`, `COLOR`, `EMPTY` |
| `ActionType` | `FILTER`, `HIGHLIGHT`, `URL`, `GO_TO_SHEET`, `PARAMETER`, `SET` |
| `ActivationType` | `HOVER`, `SELECT`, `MENU` |
| `ParamDataType` | `STRING`, `INTEGER`, `REAL`, `BOOLEAN`, `DATE`, `DATETIME` |
| `ParamDomainType` | `ALL`, `LIST`, `RANGE` |
| `FilterClass` | `CATEGORICAL`, `QUANTITATIVE`, `RELATIVE_DATE` |
| `FieldRole` | `DIMENSION`, `MEASURE` |
| `FieldType` | `ORDINAL`, `NOMINAL`, `QUANTITATIVE` |

## Architecture

`tabl` uses thin wrappers over `lxml` elements. Each model class (Datasource, Worksheet, Zone, etc.) holds a reference to the underlying XML element. Property setters mutate the XML directly — no separate sync layer.

```
Workbook (workbook.py)
  ├── Datasource[] (datasource.py)
  │     ├── Connection[]
  │     └── Column[]
  ├── Parameter[] (parameter.py)
  ├── Worksheet[] (worksheet.py)
  │     ├── Pane[]
  │     │     ├── Encoding[]
  │     │     └── MarkType
  │     └── Filter[]
  ├── Dashboard[] (dashboard.py)
  │     └── Zone (tree)
  └── Action[] (action.py)
```

## Existing Ecosystem

| Library | What it covers | What `tabl` adds |
|---------|---------------|-----------------|
| `tableauhyperapi` | .hyper extract files (SQL) | — |
| `pantab` | DataFrame ↔ .hyper | Wraps pantab in `tabl.extract` |
| `tableaudocumentapi` | Connections, field metadata | Full worksheet/dashboard/action manipulation |
| `tableau_tools` | Parameters, filters, REST API | Dashboard layout zones, mark types, encodings |
| `tableauserverclient` | Tableau Server REST API | — (local Desktop files only) |

## Development

```bash
conda activate tabl
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Lint
ruff check src/ tests/

# Type check
mypy src/tabl/
```

## License

MIT
