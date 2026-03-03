"""Worksheet model — mark types, encodings, shelves, filters."""
from __future__ import annotations

import re
from typing import Optional

from lxml import etree

from tabl._constants import EncodingType, MarkType
from tabl._field_ref import FieldRef
from tabl._xml_helpers import get_or_create
from tabl.filter import Filter


class Encoding:
    """A single visual encoding (color, size, shape, text, tooltip, etc.)."""

    def __init__(self, xml: etree._Element, encoding_type: EncodingType) -> None:
        self._xml = xml
        self._type = encoding_type

    @property
    def encoding_type(self) -> EncodingType:
        return self._type

    @property
    def column(self) -> Optional[str]:
        return self._xml.get("column")

    @column.setter
    def column(self, value: str) -> None:
        self._xml.set("column", value)

    @property
    def xml_element(self) -> etree._Element:
        return self._xml


class Pane:
    """
    Wraps a <pane> inside a worksheet's <table><panes>.
    Contains mark type and encodings for one visualization layer.
    """

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def mark_type(self) -> MarkType:
        mark_el = self._xml.find(".//mark")
        if mark_el is not None:
            class_val = mark_el.get("class", "Automatic")
            try:
                return MarkType(class_val)
            except ValueError:
                return MarkType.AUTOMATIC
        return MarkType.AUTOMATIC

    @mark_type.setter
    def mark_type(self, value: MarkType) -> None:
        mark_el = self._xml.find(".//mark")
        if mark_el is None:
            mark_el = etree.SubElement(self._xml, "mark")
        mark_el.set("class", value.value)

    @property
    def encodings(self) -> list[Encoding]:
        enc_el = self._xml.find("encodings")
        if enc_el is None:
            return []
        result = []
        for enc_type in EncodingType:
            for child in enc_el.findall(enc_type.value):
                result.append(Encoding(child, enc_type))
        return result

    def get_encoding(self, enc_type: EncodingType) -> Optional[Encoding]:
        enc_el = self._xml.find("encodings")
        if enc_el is None:
            return None
        child = enc_el.find(enc_type.value)
        return Encoding(child, enc_type) if child is not None else None

    def set_encoding(self, enc_type: EncodingType, column: str) -> Encoding:
        """Set or replace an encoding."""
        enc_el = get_or_create(self._xml, "encodings")
        existing = enc_el.find(enc_type.value)
        if existing is not None:
            existing.set("column", column)
            return Encoding(existing, enc_type)
        new_el = etree.SubElement(enc_el, enc_type.value, {"column": column})
        return Encoding(new_el, enc_type)

    def remove_encoding(self, enc_type: EncodingType) -> None:
        enc_el = self._xml.find("encodings")
        if enc_el is not None:
            existing = enc_el.find(enc_type.value)
            if existing is not None:
                enc_el.remove(existing)

    @property
    def xml_element(self) -> etree._Element:
        return self._xml


class Worksheet:
    """
    Wraps a <worksheet> XML element.

    Provides access to rows/cols shelves, mark type, panes, encodings, and filters.
    """

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def name(self) -> str:
        return self._xml.get("name", "")

    @name.setter
    def name(self, value: str) -> None:
        self._xml.set("name", value)

    @property
    def _table(self) -> Optional[etree._Element]:
        return self._xml.find("table")

    @property
    def _view(self) -> Optional[etree._Element]:
        table = self._table
        return table.find("view") if table is not None else None

    # --- Shelves ---

    @property
    def rows(self) -> str:
        table = self._table
        if table is not None:
            rows_el = table.find("rows")
            if rows_el is not None:
                return rows_el.text or ""
        return ""

    @rows.setter
    def rows(self, value: str) -> None:
        table = self._table
        if table is not None:
            rows_el = get_or_create(table, "rows")
            rows_el.text = value

    @property
    def cols(self) -> str:
        table = self._table
        if table is not None:
            cols_el = table.find("cols")
            if cols_el is not None:
                return cols_el.text or ""
        return ""

    @cols.setter
    def cols(self, value: str) -> None:
        table = self._table
        if table is not None:
            cols_el = get_or_create(table, "cols")
            cols_el.text = value

    @property
    def row_fields(self) -> list[FieldRef]:
        return _parse_shelf_fields(self.rows)

    @property
    def col_fields(self) -> list[FieldRef]:
        return _parse_shelf_fields(self.cols)

    # --- Panes ---

    @property
    def panes(self) -> list[Pane]:
        table = self._table
        if table is None:
            return []
        panes_el = table.find("panes")
        if panes_el is None:
            return []
        return [Pane(p) for p in panes_el.findall("pane")]

    @property
    def primary_pane(self) -> Optional[Pane]:
        panes = self.panes
        return panes[0] if panes else None

    @property
    def mark_type(self) -> MarkType:
        pane = self.primary_pane
        return pane.mark_type if pane else MarkType.AUTOMATIC

    @mark_type.setter
    def mark_type(self, value: MarkType) -> None:
        pane = self.primary_pane
        if pane:
            pane.mark_type = value

    # --- Filters ---

    @property
    def filters(self) -> list[Filter]:
        view = self._view
        if view is None:
            return []
        return [Filter(f) for f in view.findall("filter")]

    def get_filter(self, column: str) -> Optional[Filter]:
        for f in self.filters:
            if f.column == column:
                return f
        return None

    # --- Datasource references ---

    @property
    def datasource_names(self) -> list[str]:
        view = self._view
        if view is None:
            return []
        ds_el = view.find("datasources")
        if ds_el is None:
            return []
        return [d.get("name", "") for d in ds_el.findall("datasource")]

    # --- Style ---

    @property
    def title(self) -> Optional[str]:
        """Get the worksheet title text, if set."""
        layout = self._xml.find("layout-options")
        if layout is not None:
            title_el = layout.find("title")
            if title_el is not None:
                runs = title_el.findall(".//run")
                return "".join(r.text or "" for r in runs)
        return None

    @property
    def xml_element(self) -> etree._Element:
        return self._xml


def _parse_shelf_fields(text: str) -> list[FieldRef]:
    """Parse a shelf text into FieldRef objects."""
    pattern = r"(?:\[[^\]]+\]\.)?\[[^\]]+\]"
    matches = re.findall(pattern, text)
    refs = []
    for m in matches:
        try:
            refs.append(FieldRef.parse(m))
        except ValueError:
            continue
    return refs
