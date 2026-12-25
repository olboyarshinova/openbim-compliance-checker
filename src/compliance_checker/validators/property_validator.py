from compliance_checker.core.findings import (
    Finding,
    FindingStatus,
)
from compliance_checker.core.properties import (
    PropertyStatus,
    extract_element_properties,
    get_property_set_status,
)
from compliance_checker.rules.property_rules import PropertyRule


def _matches_expected_type(value: object, expected_type: str) -> bool:
    """Check whether a property value matches the expected Python type."""

    supported_types = {
        "str": str,
        "int": int,
        "float": float,
        "bool": bool,
    }

    python_type = supported_types.get(expected_type)

    if python_type is None:
        raise ValueError(
            f"Unsupported expected value type: {expected_type}"
        )

    return type(value) is python_type


def validate_properties(
    elements: list,
    rules: list[PropertyRule],
) -> list[Finding]:
    """Validate IFC element properties against a set of rules."""

    findings = []

    for element in elements:
        element_properties = extract_element_properties(element)

        for rule in rules:
            if not element.is_a(rule.element_type):
                continue

            matching_properties = [
                prop
                for prop in element_properties
                if prop.property_set == rule.property_set
                and prop.property_name == rule.property_name
            ]

            if matching_properties:
                for prop in matching_properties:
                    status = None
                    message = None

                    if (
                        rule.expected_value_type is not None
                        and prop.status == PropertyStatus.FILLED
                        and not _matches_expected_type(
                            prop.value,
                            rule.expected_value_type,
                        )
                    ):
                        status = FindingStatus.INVALID
                        message = (
                            f"Property '{rule.property_name}' "
                            f"in '{rule.property_set}' has an invalid value type. "
                            f"Expected '{rule.expected_value_type}', "
                            f"got '{type(prop.value).__name__}'."
                        )

                    elif (
                        prop.status == PropertyStatus.EMPTY
                        and not rule.allow_empty
                    ):
                        status = FindingStatus.EMPTY
                        message = (
                            f"Property '{rule.property_name}' "
                            f"in '{rule.property_set}' is empty."
                        )

                    elif (
                        isinstance(prop.value, str)
                        and prop.value.strip() in rule.placeholder_values
                    ):
                        status = FindingStatus.PLACEHOLDER
                        message = (
                            f"Property '{rule.property_name}' "
                            f"in '{rule.property_set}' contains "
                            f"a placeholder value."
                        )

                    if status is not None:
                        findings.append(
                            Finding(
                                element_type=element.is_a(),
                                global_id=element.GlobalId,
                                element_name=element.Name,
                                property_set=rule.property_set,
                                property_name=rule.property_name,
                                status=status,
                                severity=rule.severity,
                                message=message,
                                actual_value=prop.value,
                                rule_id=rule.rule_id,
                            )
                        )

                continue

            if not rule.required:
                continue

            status = get_property_set_status(
                element,
                rule.property_set,
                rule.property_name,
            )

            if status not in {
                PropertyStatus.PSET_MISSING,
                PropertyStatus.PROPERTY_MISSING,
            }:
                continue

            message = (
                f"Required property '{rule.property_name}' "
                f"is missing from '{rule.property_set}'."
            )

            if status == PropertyStatus.PSET_MISSING:
                message = (
                    f"Required property set '{rule.property_set}' "
                    f"is missing."
                )

            findings.append(
                Finding(
                    element_type=element.is_a(),
                    global_id=element.GlobalId,
                    element_name=element.Name,
                    property_set=rule.property_set,
                    property_name=rule.property_name,
                    status=FindingStatus(status.value),
                    severity=rule.severity,
                    message=message,
                    rule_id=rule.rule_id,
                )
            )

    return findings
