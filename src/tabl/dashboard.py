"""Dashboard model — layout zones, sizing, zone tree manipulation."""
from __future__ import annotations

from typing import Iterator, Optional

from lxml import etree

from tabl._constants import ZONE_SCALE, ZoneMode, ZoneType
from tabl._xml_helpers import get_or_create


class Zone:
    """
    Wraps a <zone> XML element in the dashboard zone tree.

    Coordinate system: x, y, w, h use 0-100000 scale (100000 = 100%).
    """

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def id(self) -> int:
        return int(self._xml.get("id", "0"))

    @property
    def zone_type(self) -> ZoneType:
        t = self._xml.get("type", "")
        if not t and self._xml.get("name"):
            return ZoneType.WORKSHEET
        try:
            return ZoneType(t)
        except ValueError:
            return ZoneType.LAYOUT_BASIC

    @property
    def worksheet_name(self) -> Optional[str]:
        return self._xml.get("name")

    @worksheet_name.setter
    def worksheet_name(self, value: str) -> None:
        self._xml.set("name", value)

    @property
    def mode(self) -> Optional[ZoneMode]:
        m = self._xml.get("mode")
        if m:
            try:
                return ZoneMode(m)
            except ValueError:
                return None
        return None

    @mode.setter
    def mode(self, value: ZoneMode) -> None:
        self._xml.set("mode", value.value)

    # --- Coordinates ---

    @property
    def x(self) -> int:
        return int(self._xml.get("x", "0"))

    @x.setter
    def x(self, value: int) -> None:
        self._xml.set("x", str(value))

    @property
    def y(self) -> int:
        return int(self._xml.get("y", "0"))

    @y.setter
    def y(self, value: int) -> None:
        self._xml.set("y", str(value))

    @property
    def w(self) -> int:
        return int(self._xml.get("w", "0"))

    @w.setter
    def w(self, value: int) -> None:
        self._xml.set("w", str(value))

    @property
    def h(self) -> int:
        return int(self._xml.get("h", "0"))

    @h.setter
    def h(self, value: int) -> None:
        self._xml.set("h", str(value))

    def set_position_pct(self, x_pct: float, y_pct: float) -> None:
        """Set position using percentages (0.0-100.0)."""
        self.x = int(x_pct * ZONE_SCALE / 100)
        self.y = int(y_pct * ZONE_SCALE / 100)

    def set_size_pct(self, w_pct: float, h_pct: float) -> None:
        """Set size using percentages (0.0-100.0)."""
        self.w = int(w_pct * ZONE_SCALE / 100)
        self.h = int(h_pct * ZONE_SCALE / 100)

    @property
    def is_fixed(self) -> bool:
        return self._xml.get("is-fixed") == "true"

    @is_fixed.setter
    def is_fixed(self, value: bool) -> None:
        self._xml.set("is-fixed", "true" if value else "false")

    # --- Zone style ---

    @property
    def _zone_style(self) -> Optional[etree._Element]:
        return self._xml.find("zone-style")

    def set_style(self, attr: str, value: str) -> None:
        """Set a zone style attribute (e.g., border-color, margin)."""
        style = get_or_create(self._xml, "zone-style")
        for fmt in style.findall("format"):
            if fmt.get("attr") == attr:
                fmt.set("value", value)
                return
        etree.SubElement(style, "format", {"attr": attr, "value": value})

    # --- Child zone tree ---

    @property
    def children(self) -> list[Zone]:
        return [Zone(z) for z in self._xml.findall("zone")]

    def find_zone(self, zone_id: int) -> Optional[Zone]:
        """Recursively find a zone by ID."""
        if self.id == zone_id:
            return self
        for child in self.children:
            found = child.find_zone(zone_id)
            if found:
                return found
        return None

    def find_zone_by_worksheet(self, worksheet_name: str) -> Optional[Zone]:
        """Recursively find a zone displaying a specific worksheet."""
        if self.worksheet_name == worksheet_name:
            return self
        for child in self.children:
            found = child.find_zone_by_worksheet(worksheet_name)
            if found:
                return found
        return None

    def add_child_zone(
        self,
        zone_id: int,
        zone_type: ZoneType = ZoneType.LAYOUT_BASIC,
        worksheet_name: Optional[str] = None,
        x: int = 0,
        y: int = 0,
        w: int = ZONE_SCALE,
        h: int = ZONE_SCALE,
    ) -> Zone:
        """Add a child zone to this container."""
        attrs: dict[str, str] = {
            "id": str(zone_id),
            "x": str(x),
            "y": str(y),
            "w": str(w),
            "h": str(h),
        }
        if zone_type != ZoneType.WORKSHEET:
            attrs["type"] = zone_type.value
        if worksheet_name:
            attrs["name"] = worksheet_name

        child_xml = etree.SubElement(self._xml, "zone", attrs)
        return Zone(child_xml)

    def remove_child_zone(self, zone_id: int) -> bool:
        """Remove a direct child zone by ID."""
        for child_xml in self._xml.findall("zone"):
            if child_xml.get("id") == str(zone_id):
                self._xml.remove(child_xml)
                return True
        return False

    def iter_all_zones(self) -> Iterator[Zone]:
        """Depth-first iteration over all zones in this subtree."""
        yield self
        for child in self.children:
            yield from child.iter_all_zones()

    @property
    def xml_element(self) -> etree._Element:
        return self._xml


class Dashboard:
    """
    Wraps a <dashboard> XML element.

    Provides access to dashboard size and the zone layout tree.
    """

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def name(self) -> str:
        return self._xml.get("name", "")

    @name.setter
    def name(self, value: str) -> None:
        self._xml.set("name", value)

    # --- Size ---

    @property
    def width(self) -> Optional[int]:
        el = self._xml.find("size")
        if el is not None:
            val = el.get("maxwidth") or el.get("minwidth")
            return int(val) if val else None
        return None

    @property
    def height(self) -> Optional[int]:
        el = self._xml.find("size")
        if el is not None:
            val = el.get("maxheight") or el.get("minheight")
            return int(val) if val else None
        return None

    def set_size(self, width: int, height: int) -> None:
        """Set fixed dashboard size in pixels."""
        size_el = get_or_create(self._xml, "size")
        size_el.set("maxwidth", str(width))
        size_el.set("minwidth", str(width))
        size_el.set("maxheight", str(height))
        size_el.set("minheight", str(height))

    # --- Zone tree ---

    @property
    def root_zone(self) -> Optional[Zone]:
        zones_el = self._xml.find("zones")
        if zones_el is not None:
            first = zones_el.find("zone")
            if first is not None:
                return Zone(first)
        return None

    def find_zone(self, zone_id: int) -> Optional[Zone]:
        root = self.root_zone
        return root.find_zone(zone_id) if root else None

    def find_zone_by_worksheet(self, worksheet_name: str) -> Optional[Zone]:
        root = self.root_zone
        return root.find_zone_by_worksheet(worksheet_name) if root else None

    @property
    def all_zones(self) -> list[Zone]:
        root = self.root_zone
        return list(root.iter_all_zones()) if root else []

    @property
    def worksheet_zones(self) -> list[Zone]:
        return [z for z in self.all_zones if z.zone_type == ZoneType.WORKSHEET]

    def next_zone_id(self) -> int:
        """Compute the next available zone ID."""
        all_ids = [z.id for z in self.all_zones]
        return max(all_ids) + 1 if all_ids else 1

    @property
    def xml_element(self) -> etree._Element:
        return self._xml
