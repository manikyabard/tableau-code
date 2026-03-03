"""Low-level lxml utilities shared across all domain modules."""
from __future__ import annotations

from typing import Optional

from lxml import etree

TABLEAU_NS = "http://www.tableausoftware.com/xml/user"
NSMAP = {"user": TABLEAU_NS}


def parse_twb(path: str) -> etree._ElementTree:
    """Parse a .twb XML file with lxml, preserving whitespace."""
    parser = etree.XMLParser(remove_blank_text=False, strip_cdata=False)
    return etree.parse(path, parser)


def find(element: etree._Element, xpath: str) -> Optional[etree._Element]:
    """Find first element matching XPath, with Tableau namespace support."""
    results = element.xpath(xpath, namespaces=NSMAP)
    return results[0] if results else None


def find_all(element: etree._Element, xpath: str) -> list[etree._Element]:
    """Find all elements matching XPath."""
    return element.xpath(xpath, namespaces=NSMAP)


def get_or_create(parent: etree._Element, tag: str) -> etree._Element:
    """Get first child with tag, or create it if missing."""
    child = parent.find(tag)
    if child is None:
        child = etree.SubElement(parent, tag)
    return child


def remove_element(element: etree._Element) -> None:
    """Remove element from its parent."""
    parent = element.getparent()
    if parent is not None:
        parent.remove(element)


def serialize_xml(tree: etree._ElementTree) -> bytes:
    """Serialize tree to bytes with XML declaration."""
    return etree.tostring(
        tree,
        xml_declaration=True,
        encoding="utf-8",
        pretty_print=True,
    )
