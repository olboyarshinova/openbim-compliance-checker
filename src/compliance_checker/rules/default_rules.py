from compliance_checker.core.findings import Severity
from compliance_checker.rules.property_rules import PropertyRule

DEFAULT_PROPERTY_RULES = [
    PropertyRule(
        rule_id="WALL-001",
        element_type="IfcWall",
        property_set="Pset_WallCommon",
        property_name="IsExternal",
        required=True,
        expected_value_type="bool",
        severity=Severity.WARNING,
    ),
    PropertyRule(
        rule_id="WALL-002",
        element_type="IfcWall",
        property_set="Pset_WallCommon",
        property_name="LoadBearing",
        required=True,
        expected_value_type="bool",
        severity=Severity.WARNING,
    ),
]

