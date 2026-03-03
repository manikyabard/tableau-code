"""Datasource, Connection, and Column models."""
from __future__ import annotations

from typing import Optional

from lxml import etree

from tabl._constants import FieldRole, FieldType
from tabl._xml_helpers import find_all, get_or_create


class Connection:
    """Wraps a <connection> XML element inside a datasource."""

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def class_name(self) -> str:
        """Connection class: 'mysql', 'postgres', 'hyper', 'excel-direct', etc."""
        return self._xml.get("class", "")

    @property
    def server(self) -> str:
        return self._xml.get("server", "")

    @server.setter
    def server(self, value: str) -> None:
        self._xml.set("server", value)

    @property
    def port(self) -> str:
        return self._xml.get("port", "")

    @port.setter
    def port(self, value: str) -> None:
        self._xml.set("port", value)

    @property
    def dbname(self) -> str:
        return self._xml.get("dbname", "")

    @dbname.setter
    def dbname(self, value: str) -> None:
        self._xml.set("dbname", value)

    @property
    def username(self) -> str:
        return self._xml.get("username", "")

    @username.setter
    def username(self, value: str) -> None:
        self._xml.set("username", value)

    @property
    def filename(self) -> str:
        """For file-based connections (hyper, excel, csv)."""
        return self._xml.get("filename", "")

    @filename.setter
    def filename(self, value: str) -> None:
        self._xml.set("filename", value)

    @property
    def schema(self) -> str:
        return self._xml.get("schema", "")

    @schema.setter
    def schema(self, value: str) -> None:
        self._xml.set("schema", value)

    def set_attribute(self, key: str, value: str) -> None:
        """Set any arbitrary connection attribute."""
        self._xml.set(key, value)

    def get_attribute(self, key: str) -> Optional[str]:
        """Get any connection attribute."""
        return self._xml.get(key)

    @property
    def xml_element(self) -> etree._Element:
        return self._xml


class Column:
    """Wraps a <column> XML element inside a datasource."""

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def name(self) -> str:
        """Internal name, e.g. '[Sales]'."""
        return self._xml.get("name", "")

    @property
    def caption(self) -> str:
        return self._xml.get("caption", "")

    @caption.setter
    def caption(self, value: str) -> None:
        self._xml.set("caption", value)

    @property
    def datatype(self) -> str:
        return self._xml.get("datatype", "")

    @datatype.setter
    def datatype(self, value: str) -> None:
        self._xml.set("datatype", value)

    @property
    def role(self) -> FieldRole:
        return FieldRole(self._xml.get("role", "dimension"))

    @role.setter
    def role(self, value: FieldRole) -> None:
        self._xml.set("role", value.value)

    @property
    def field_type(self) -> FieldType:
        return FieldType(self._xml.get("type", "nominal"))

    @field_type.setter
    def field_type(self, value: FieldType) -> None:
        self._xml.set("type", value.value)

    @property
    def hidden(self) -> bool:
        return self._xml.get("hidden") == "true"

    @hidden.setter
    def hidden(self, value: bool) -> None:
        self._xml.set("hidden", "true" if value else "false")

    @property
    def is_calculated(self) -> bool:
        return self._xml.find("calculation") is not None

    @property
    def formula(self) -> Optional[str]:
        calc = self._xml.find("calculation")
        return calc.get("formula") if calc is not None else None

    @formula.setter
    def formula(self, value: str) -> None:
        calc = get_or_create(self._xml, "calculation")
        calc.set("class", "tableau")
        calc.set("formula", value)

    @property
    def xml_element(self) -> etree._Element:
        return self._xml


class Datasource:
    """Wraps a <datasource> XML element."""

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def name(self) -> str:
        """Internal datasource name (e.g. 'federated.12345' or 'Parameters')."""
        return self._xml.get("name", "")

    @property
    def caption(self) -> str:
        return self._xml.get("caption", "")

    @caption.setter
    def caption(self, value: str) -> None:
        self._xml.set("caption", value)

    @property
    def is_parameters(self) -> bool:
        return self.name == "Parameters"

    @property
    def connections(self) -> list[Connection]:
        named = find_all(self._xml, ".//named-connection/connection")
        if named:
            return [Connection(c) for c in named]
        direct = self._xml.find("connection")
        if direct is not None:
            return [Connection(direct)]
        return []

    @property
    def columns(self) -> list[Column]:
        return [Column(c) for c in self._xml.findall("column")]

    def get_column(self, name: str) -> Optional[Column]:
        """Get a column by name (with or without brackets)."""
        if not name.startswith("["):
            name = f"[{name}]"
        for col in self.columns:
            if col.name == name:
                return col
            if col.caption == name.strip("[]"):
                return col
        return None

    def add_calculated_field(
        self,
        name: str,
        formula: str,
        datatype: str = "string",
        role: FieldRole = FieldRole.DIMENSION,
        field_type: FieldType = FieldType.NOMINAL,
        caption: Optional[str] = None,
    ) -> Column:
        """Create a new calculated field in this datasource."""
        if not name.startswith("["):
            name = f"[{name}]"

        col_xml = etree.SubElement(self._xml, "column", {
            "name": name,
            "datatype": datatype,
            "role": role.value,
            "type": field_type.value,
        })
        if caption:
            col_xml.set("caption", caption)

        etree.SubElement(col_xml, "calculation", {
            "class": "tableau",
            "formula": formula,
        })

        return Column(col_xml)

    def remove_column(self, name: str) -> bool:
        """Remove a column by name. Returns True if found and removed."""
        col = self.get_column(name)
        if col is not None:
            self._xml.remove(col._xml)
            return True
        return False

    @property
    def xml_element(self) -> etree._Element:
        return self._xml
