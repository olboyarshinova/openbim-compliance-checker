from dataclasses import dataclass
from enum import StrEnum


class FindingStatus(StrEnum):
    MISSING = "missing"
    PSET_MISSING = "pset_missing"
    PROPERTY_MISSING = "property_missing"
    EMPTY = "empty"
    PLACEHOLDER = "placeholder"
    INVALID = "invalid"


class Severity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"

@dataclass(frozen=True, slots=True)
class Finding:
    """Represent a single issue detected during model validation."""

    element_type: str
    global_id: str
    property_set: str
    property_name: str
    status: FindingStatus
    severity: Severity
    message: str

    element_name: str | None = None
    actual_value: object | None = None
    expected_value: object | None = None
    rule_id: str | None = None
