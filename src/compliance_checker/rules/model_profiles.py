from compliance_checker.core.findings import Severity
from compliance_checker.rules.property_rules import PropertyRule

ESTONIAN_RESIDENTIAL_RULES = [
    PropertyRule(
        rule_id="WALL-003",
        element_type="IfcWall",
        property_set="AR_Sein",
        property_name="335_Välispiire",
        required=True,
        expected_value_type="bool",
        severity=Severity.WARNING,
    ),
    PropertyRule(
        rule_id="WALL-004",
        element_type="IfcWall",
        property_set="AR_Sein",
        property_name="500_Kandev",
        required=True,
        expected_value_type="bool",
        severity=Severity.WARNING,
    ),
]


MODEL_PROFILES = {
    "estonian-residential": ESTONIAN_RESIDENTIAL_RULES,
}
