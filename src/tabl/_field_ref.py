"""Parse Tableau field references like [datasource].[field]."""
from __future__ import annotations

import re
from dataclasses import dataclass

_FIELD_REF_PATTERN = re.compile(
    r"^(?:\[(?P<datasource>[^\]]+)\]\.)?\[(?P<field>[^\]]+)\]$"
)


@dataclass(frozen=True, slots=True)
class FieldRef:
    """A reference to a field within a datasource."""

    datasource: str | None
    field: str

    @classmethod
    def parse(cls, ref_string: str) -> FieldRef:
        """Parse '[ds].[field]' or '[field]' notation."""
        match = _FIELD_REF_PATTERN.match(ref_string.strip())
        if not match:
            raise ValueError(f"Invalid field reference: {ref_string!r}")
        return cls(datasource=match.group("datasource"), field=match.group("field"))

    def to_xml_string(self) -> str:
        """Serialize back to Tableau notation."""
        if self.datasource:
            return f"[{self.datasource}].[{self.field}]"
        return f"[{self.field}]"

    def __str__(self) -> str:
        return self.to_xml_string()
