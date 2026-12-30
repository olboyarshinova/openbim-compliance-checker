from dataclasses import dataclass

from compliance_checker.core.findings import Severity


@dataclass(frozen=True, slots=True)
class PropertyRule:
    """Define a validation rule for an IFC property."""

    rule_id: str
    element_type: str
    property_set: str
    property_name: str

    required: bool = True
    allow_empty: bool = False
    expected_value_type: str | None = None
    placeholder_values: tuple[str, ...] = ()
    severity: Severity = Severity.ERROR
    property_aliases: tuple[tuple[str, str], ...] = ()
