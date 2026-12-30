from compliance_checker.core.findings import (
    Finding,
    FindingStatus,
)
from compliance_checker.core.properties import (
    PropertyStatus,
    get_property_value,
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
        for rule in rules:
            if not element.is_a(rule.element_type):
                continue

            property_candidates = (
                (rule.property_set, rule.property_name),
                *rule.property_aliases,
            )

            status = PropertyStatus.PSET_MISSING
            actual_value = None
            matched_property_set = rule.property_set
            matched_property_name = rule.property_name

            candidate_statuses = []

            for property_set, property_name in property_candidates:
                candidate_status, candidate_value = get_property_value(
                    element,
                    property_set,
                    property_name,
                )
                candidate_statuses.append(candidate_status)

                if candidate_status not in {
                    PropertyStatus.PSET_MISSING,
                    PropertyStatus.PROPERTY_MISSING,
                }:
                    status = candidate_status
                    actual_value = candidate_value
                    matched_property_set = property_set
                    matched_property_name = property_name
                    break
            else:
                if PropertyStatus.PROPERTY_MISSING in candidate_statuses:
                    status = PropertyStatus.PROPERTY_MISSING

            if status == PropertyStatus.PSET_MISSING:
                if not rule.required:
                    continue

                finding_status = FindingStatus.PSET_MISSING
                message = (
                    f"Required property set '{matched_property_set}' "
                    f"is missing."
                )

            elif status == PropertyStatus.PROPERTY_MISSING:
                if not rule.required:
                    continue

                finding_status = FindingStatus.PROPERTY_MISSING
                message = (
                    f"Required property '{matched_property_name}' "
                    f"is missing from '{matched_property_set}'."
                )

            elif status == PropertyStatus.EMPTY:
                if rule.allow_empty:
                    continue

                finding_status = FindingStatus.EMPTY
                message = (
                    f"Property '{matched_property_name}' "
                    f"in '{matched_property_set}' is empty."
                )

            else:
                if (
                    rule.expected_value_type is not None
                    and not _matches_expected_type(
                        actual_value,
                        rule.expected_value_type,
                    )
                ):
                    finding_status = FindingStatus.INVALID
                    message = (
                        f"Property '{matched_property_name}' "
                        f"in '{matched_property_set}' has an invalid value type. "
                        f"Expected '{rule.expected_value_type}', "
                        f"got '{type(actual_value).__name__}'."
                    )

                elif (
                    isinstance(actual_value, str)
                    and actual_value.strip() in rule.placeholder_values
                ):
                    finding_status = FindingStatus.PLACEHOLDER
                    message = (
                        f"Property '{matched_property_name}' "
                        f"in '{matched_property_set}' contains "
                        f"a placeholder value."
                    )

                else:
                    continue

            findings.append(
                Finding(
                    element_type=element.is_a(),
                    global_id=element.GlobalId,
                    element_name=element.Name,
                    property_set=matched_property_set,
                    property_name=matched_property_name,
                    status=finding_status,
                    severity=rule.severity,
                    message=message,
                    actual_value=actual_value,
                    rule_id=rule.rule_id,
                )
            )

    return findings
