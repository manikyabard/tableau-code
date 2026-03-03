"""Action model — filter, highlight, URL, parameter, set, go-to-sheet actions."""
from __future__ import annotations

from typing import Optional, Sequence

from lxml import etree

from tabl._constants import ActionType, ActivationType
from tabl._xml_helpers import get_or_create

_COMMAND_MAP = {
    ActionType.FILTER: "tsc:brush",
    ActionType.HIGHLIGHT: "tsc:highlight",
    ActionType.URL: "tsc:url",
    ActionType.GO_TO_SHEET: "tsc:goto-sheet",
    ActionType.PARAMETER: "tsc:param",
    ActionType.SET: "tsc:set",
}

_REVERSE_COMMAND_MAP = {v: k for k, v in _COMMAND_MAP.items()}

_ACTIVATION_TO_XML = {
    ActivationType.HOVER: "on-hover",
    ActivationType.SELECT: "on-select",
    ActivationType.MENU: "on-menu",
}

_XML_TO_ACTIVATION = {v: k for k, v in _ACTIVATION_TO_XML.items()}


class Action:
    """Wraps an <action> XML element."""

    def __init__(self, xml: etree._Element) -> None:
        self._xml = xml

    @property
    def name(self) -> str:
        return self._xml.get("caption", self._xml.get("name", ""))

    @name.setter
    def name(self, value: str) -> None:
        self._xml.set("name", value)
        self._xml.set("caption", value)

    @property
    def action_type(self) -> ActionType:
        cmd = self._xml.find("command")
        if cmd is not None:
            command_str = cmd.get("command", "")
            for key, atype in _REVERSE_COMMAND_MAP.items():
                if key in command_str:
                    return atype
        return ActionType.FILTER

    @property
    def activation(self) -> ActivationType:
        act = self._xml.find("activation")
        if act is not None:
            return _XML_TO_ACTIVATION.get(act.get("type", ""), ActivationType.SELECT)
        return ActivationType.SELECT

    @activation.setter
    def activation(self, value: ActivationType) -> None:
        act = get_or_create(self._xml, "activation")
        act.set("type", _ACTIVATION_TO_XML[value])

    @property
    def source_worksheets(self) -> list[str]:
        return [s.get("worksheet", "") for s in self._xml.findall("source")]

    @property
    def source_dashboard(self) -> Optional[str]:
        source = self._xml.find("source")
        return source.get("dashboard") if source is not None else None

    @property
    def target_worksheets(self) -> list[str]:
        return [t.get("worksheet", "") for t in self._xml.findall("target")]

    @property
    def target_dashboard(self) -> Optional[str]:
        target = self._xml.find("target")
        return target.get("dashboard") if target is not None else None

    def set_source(self, worksheet: str, dashboard: str) -> None:
        for s in list(self._xml.findall("source")):
            self._xml.remove(s)
        etree.SubElement(self._xml, "source", {
            "type": "sheet",
            "worksheet": worksheet,
            "dashboard": dashboard,
        })

    def add_target(self, worksheet: str, dashboard: str) -> None:
        etree.SubElement(self._xml, "target", {
            "type": "sheet",
            "worksheet": worksheet,
            "dashboard": dashboard,
        })

    def clear_targets(self) -> None:
        for t in list(self._xml.findall("target")):
            self._xml.remove(t)

    # --- URL action ---

    @property
    def url(self) -> Optional[str]:
        cmd = self._xml.find("command")
        if cmd is not None:
            for p in cmd.findall("param"):
                if p.get("name") == "url":
                    return p.get("value")
        return None

    @url.setter
    def url(self, value: str) -> None:
        cmd = get_or_create(self._xml, "command")
        cmd.set("command", "tsc:url")
        for p in cmd.findall("param"):
            if p.get("name") == "url":
                p.set("value", value)
                return
        etree.SubElement(cmd, "param", {"name": "url", "value": value})

    @property
    def xml_element(self) -> etree._Element:
        return self._xml


def create_action(
    parent_xml: etree._Element,
    name: str,
    action_type: ActionType,
    activation: ActivationType = ActivationType.SELECT,
    source_worksheet: Optional[str] = None,
    source_dashboard: Optional[str] = None,
    target_worksheets: Optional[Sequence[str]] = None,
    target_dashboard: Optional[str] = None,
    url: Optional[str] = None,
) -> Action:
    """Create a new <action> element under the <actions> parent."""
    action_xml = etree.SubElement(parent_xml, "action", {
        "name": name,
        "caption": name,
    })

    etree.SubElement(action_xml, "activation", {
        "type": _ACTIVATION_TO_XML[activation],
    })

    if source_worksheet:
        attrs: dict[str, str] = {"type": "sheet", "worksheet": source_worksheet}
        if source_dashboard:
            attrs["dashboard"] = source_dashboard
        etree.SubElement(action_xml, "source", attrs)

    if target_worksheets:
        for tw in target_worksheets:
            attrs = {"type": "sheet", "worksheet": tw}
            if target_dashboard:
                attrs["dashboard"] = target_dashboard
            etree.SubElement(action_xml, "target", attrs)

    cmd = etree.SubElement(action_xml, "command", {
        "command": _COMMAND_MAP[action_type],
    })

    if url and action_type == ActionType.URL:
        etree.SubElement(cmd, "param", {"name": "url", "value": url})

    return Action(action_xml)
