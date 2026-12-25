from dataclasses import FrozenInstanceError

import pytest

from compliance_checker.core.findings import (
    Finding,
    FindingStatus,
    Severity,
)


def test_create_finding():
    finding = Finding(
        element_type="IfcWall",
        global_id="2Xz$...",
        property_set="Pset_WallCommon",
        property_name="IsExternal",
        status=FindingStatus.MISSING,
        severity=Severity.WARNING,
        message="Property is missing.",
    )

    assert finding.element_type == "IfcWall"
    assert finding.property_name == "IsExternal"
    assert finding.status == FindingStatus.MISSING
    assert finding.severity == Severity.WARNING


def test_finding_optional_fields_default_to_none():
    finding = Finding(
        element_type="IfcWall",
        global_id="2Xz$...",
        property_set="Pset_WallCommon",
        property_name="IsExternal",
        status=FindingStatus.MISSING,
        severity=Severity.WARNING,
        message="Property is missing.",
    )

    assert finding.element_name is None
    assert finding.actual_value is None
    assert finding.expected_value is None
    assert finding.rule_id is None


def test_finding_is_immutable():
    finding = Finding(
        element_type="IfcWall",
        global_id="2Xz$...",
        property_set="Pset_WallCommon",
        property_name="IsExternal",
        status=FindingStatus.MISSING,
        severity=Severity.WARNING,
        message="Property is missing.",
    )

    with pytest.raises(FrozenInstanceError):
        finding.message = "Changed message"
