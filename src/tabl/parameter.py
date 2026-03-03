"""Parameter model — wraps <column> elements in the Parameters datasource."""
from __future__ import annotations

from datetime import date, datetime
from typing import Optional, Sequence, Union

from lxml import etree

from tabl._constants import ParamDataType, ParamDomainType
from tabl._xml_helpers import get_or_create, remove_element

ParamValue = Union[str, int, float, bool, date, datetime]


class Parameter:
    """
    Wraps a single <column> inside the Parameters datasource.

    Supports all three domain types: all (any value), list (enumerated), range (min/max).
    """

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def name(self) -> str:
        """Internal name like '[Parameter 1]'."""
        return self._xml.get("name", "")

    @property
    def caption(self) -> str:
        return self._xml.get("caption", "")

    @caption.setter
    def caption(self, value: str) -> None:
        self._xml.set("caption", value)

    @property
    def datatype(self) -> ParamDataType:
        return ParamDataType(self._xml.get("datatype", "string"))

    @property
    def domain_type(self) -> ParamDomainType:
        return ParamDomainType(self._xml.get("param-domain-type", "all"))

    @property
    def current_value(self) -> str:
        """Current value as stored in XML."""
        return self._xml.get("value", "")

    @current_value.setter
    def current_value(self, value: ParamValue) -> None:
        str_val = _format_param_value(value, self.datatype)
        self._xml.set("value", str_val)
        calc = get_or_create(self._xml, "calculation")
        calc.set("class", "tableau")
        calc.set("formula", _formula_for_value(value, self.datatype))

    # --- Range domain ---

    @property
    def range_min(self) -> Optional[str]:
        rng = self._xml.find("range")
        return rng.get("min") if rng is not None else None

    @property
    def range_max(self) -> Optional[str]:
        rng = self._xml.find("range")
        return rng.get("max") if rng is not None else None

    @property
    def range_step(self) -> Optional[str]:
        rng = self._xml.find("range")
        return rng.get("granularity") if rng is not None else None

    def set_range(
        self,
        min_val: ParamValue,
        max_val: ParamValue,
        step: Optional[ParamValue] = None,
    ) -> None:
        """Configure this parameter as a range parameter."""
        self._xml.set("param-domain-type", ParamDomainType.RANGE.value)
        for m in self._xml.findall("members"):
            remove_element(m)

        rng = get_or_create(self._xml, "range")
        rng.set("min", _format_param_value(min_val, self.datatype))
        rng.set("max", _format_param_value(max_val, self.datatype))
        if step is not None:
            rng.set("granularity", str(step))

    # --- List domain ---

    @property
    def list_members(self) -> list[dict[str, str]]:
        """Get all list members as [{'value': ..., 'alias': ...}, ...]."""
        members_el = self._xml.find("members")
        if members_el is None:
            return []
        result = []
        for m in members_el.findall("member"):
            entry: dict[str, str] = {"value": m.get("value", "")}
            alias = m.get("alias")
            if alias:
                entry["alias"] = alias
            result.append(entry)
        return result

    def set_list(self, members: Sequence[ParamValue | dict[str, str]]) -> None:
        """Configure this parameter as a list parameter."""
        self._xml.set("param-domain-type", ParamDomainType.LIST.value)
        for r in self._xml.findall("range"):
            remove_element(r)

        members_el = get_or_create(self._xml, "members")
        for child in list(members_el):
            members_el.remove(child)

        for m in members:
            if isinstance(m, dict):
                attrs = {"value": str(m["value"])}
                if "alias" in m:
                    attrs["alias"] = str(m["alias"])
            else:
                attrs = {"value": _format_param_value(m, self.datatype)}
            etree.SubElement(members_el, "member", attrs)

    def set_all_values(self) -> None:
        """Configure this parameter to allow all values."""
        self._xml.set("param-domain-type", ParamDomainType.ALL.value)
        for r in self._xml.findall("range"):
            remove_element(r)
        for m in self._xml.findall("members"):
            remove_element(m)

    @property
    def xml_element(self) -> etree._Element:
        return self._xml


def _format_param_value(value: ParamValue, datatype: ParamDataType) -> str:
    if isinstance(value, datetime):
        return f"#{value.strftime('%Y-%m-%d %H:%M:%S')}#"
    if isinstance(value, date):
        return f"#{value.strftime('%Y-%m-%d')}#"
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _formula_for_value(value: ParamValue, datatype: ParamDataType) -> str:
    if datatype == ParamDataType.STRING:
        return f'"{value}"'
    if datatype in (ParamDataType.DATE, ParamDataType.DATETIME):
        if isinstance(value, (date, datetime)):
            return f"#{value.strftime('%Y-%m-%d %H:%M:%S')}#"
    return str(value)


def create_parameter(
    parent_xml: etree._Element,
    name: str,
    datatype: ParamDataType,
    current_value: ParamValue,
    caption: Optional[str] = None,
    domain_type: ParamDomainType = ParamDomainType.ALL,
) -> Parameter:
    """Create a new <column> in the Parameters datasource."""
    internal_name = name if name.startswith("[") else f"[{name}]"

    col_xml = etree.SubElement(parent_xml, "column", {
        "name": internal_name,
        "datatype": datatype.value,
        "param-domain-type": domain_type.value,
        "role": "measure",
        "type": "nominal",
        "value": _format_param_value(current_value, datatype),
    })
    if caption:
        col_xml.set("caption", caption)

    etree.SubElement(col_xml, "calculation", {
        "class": "tableau",
        "formula": _formula_for_value(current_value, datatype),
    })

    return Parameter(col_xml)
