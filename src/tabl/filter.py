"""Filter model — wraps <filter> elements inside worksheet <view> elements."""
from __future__ import annotations

from typing import Optional, Sequence

from lxml import etree

from tabl._constants import FilterClass


class Filter:
    """
    Wraps a <filter> XML element.

    Supports categorical, quantitative, and relative-date filter types.
    """

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def filter_class(self) -> FilterClass:
        return FilterClass(self._xml.get("class", "categorical"))

    @property
    def column(self) -> str:
        """The field reference this filter applies to."""
        return self._xml.get("column", "")

    # --- Categorical filter ---

    @property
    def included_values(self) -> list[str]:
        """For categorical filters, return the included member values."""
        members = []
        for gf in self._xml.iter("groupfilter"):
            if gf.get("function") == "member":
                member = gf.get("member", "")
                if member:
                    members.append(member)
        return members

    def set_included_values(self, values: Sequence[str]) -> None:
        """Set categorical filter to include only these values."""
        for gf in list(self._xml.findall("groupfilter")):
            self._xml.remove(gf)

        level = self.column.split(".")[-1] if "." in self.column else self.column

        if len(values) == 1:
            etree.SubElement(self._xml, "groupfilter", {
                "function": "member",
                "level": level,
                "member": values[0],
            })
        else:
            union = etree.SubElement(self._xml, "groupfilter", {"function": "union"})
            for v in values:
                etree.SubElement(union, "groupfilter", {
                    "function": "member",
                    "level": level,
                    "member": v,
                })

    # --- Quantitative filter ---

    @property
    def range_min(self) -> Optional[str]:
        min_el = self._xml.find("min")
        return min_el.text if min_el is not None else None

    @property
    def range_max(self) -> Optional[str]:
        max_el = self._xml.find("max")
        return max_el.text if max_el is not None else None

    # --- Relative date filter ---

    @property
    def period_type(self) -> Optional[str]:
        return self._xml.get("period-type")

    @property
    def first_period(self) -> Optional[int]:
        val = self._xml.get("first-period")
        return int(val) if val else None

    @property
    def last_period(self) -> Optional[int]:
        val = self._xml.get("last-period")
        return int(val) if val else None

    @property
    def xml_element(self) -> etree._Element:
        return self._xml
