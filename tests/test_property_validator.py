import ifcopenshell
import ifcopenshell.api
import pytest

from compliance_checker.core.findings import FindingStatus
from compliance_checker.rules.property_rules import PropertyRule
from compliance_checker.validators.property_validator import validate_properties


@pytest.fixture
def ifc_model():
    """Create a minimal IFC model with one wall."""

    model = ifcopenshell.file(schema="IFC4")

    wall = model.create_entity(
        "IfcWall",
        GlobalId="2Xz1234567890123456789",
        Name="Test wall",
    )

    return model, wall


def test_missing_property_set_is_reported(ifc_model):
    _, wall = ifc_model

    rule = PropertyRule(
        rule_id="WALL-001",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="ExternalFlag",
    )

    findings = validate_properties([wall], [rule])

    assert len(findings) == 1
    assert findings[0].status == FindingStatus.PSET_MISSING
    assert findings[0].rule_id == "WALL-001"


def test_missing_property_is_reported(ifc_model):
    model, wall = ifc_model

    pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomPrimaryProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset,
        properties={"LoadBearing": True},
    )

    rule = PropertyRule(
        rule_id="WALL-002",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="ExternalFlag",
    )

    findings = validate_properties([wall], [rule])

    assert len(findings) == 1
    assert findings[0].status == FindingStatus.PROPERTY_MISSING
    assert findings[0].rule_id == "WALL-002"


def test_optional_missing_property_is_not_reported(ifc_model):
    _, wall = ifc_model

    rule = PropertyRule(
        rule_id="WALL-003",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="ExternalFlag",
        required=False,
    )

    findings = validate_properties([wall], [rule])

    assert findings == []


def test_empty_property_is_reported(ifc_model):
    model, wall = ifc_model

    pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomPrimaryProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset,
        properties={"Reference": ""},
    )

    rule = PropertyRule(
        rule_id="WALL-004",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="Reference",
    )

    findings = validate_properties([wall], [rule])

    assert len(findings) == 1
    assert findings[0].status == FindingStatus.EMPTY
    assert findings[0].rule_id == "WALL-004"
    assert findings[0].actual_value == ""


def test_empty_property_is_allowed_when_configured(ifc_model):
    model, wall = ifc_model

    pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomPrimaryProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset,
        properties={"Reference": ""},
    )

    rule = PropertyRule(
        rule_id="WALL-005",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="Reference",
        allow_empty=True,
    )

    findings = validate_properties([wall], [rule])

    assert findings == []


def test_placeholder_property_is_reported(ifc_model):
    model, wall = ifc_model

    pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomPrimaryProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset,
        properties={"Reference": "-"},
    )

    rule = PropertyRule(
        rule_id="WALL-006",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="Reference",
        placeholder_values=("-", "N/A", "TBD"),
    )

    findings = validate_properties([wall], [rule])

    assert len(findings) == 1
    assert findings[0].status == FindingStatus.PLACEHOLDER
    assert findings[0].actual_value == "-"


def test_value_not_in_placeholder_list_is_allowed(ifc_model):
    model, wall = ifc_model

    pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomPrimaryProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset,
        properties={"Reference": "Unknown"},
    )

    rule = PropertyRule(
        rule_id="WALL-007",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="Reference",
        placeholder_values=("-", "N/A", "TBD"),
    )

    findings = validate_properties([wall], [rule])

    assert findings == []


def test_invalid_property_type_is_reported(ifc_model):
    model, wall = ifc_model

    pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomPrimaryProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset,
        properties={"TestNumber": 123},
    )

    rule = PropertyRule(
        rule_id="WALL-008",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="TestNumber",
        expected_value_type="str",
    )

    findings = validate_properties([wall], [rule])

    assert len(findings) == 1
    assert findings[0].status == FindingStatus.INVALID
    assert findings[0].actual_value == 123


def test_valid_property_type_is_allowed(ifc_model):
    model, wall = ifc_model

    pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomPrimaryProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset,
        properties={"TestText": "Concrete wall"},
    )

    rule = PropertyRule(
        rule_id="WALL-009",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="TestText",
        expected_value_type="str",
    )

    findings = validate_properties([wall], [rule])

    assert findings == []


def test_property_alias_is_used_when_primary_property_is_missing(ifc_model):
    model, wall = ifc_model

    pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomWallProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset,
        properties={"External": True},
    )

    rule = PropertyRule(
        rule_id="WALL-010",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="ExternalFlag",
        property_aliases=(
            ("CustomWallProperties", "External"),
        ),
        expected_value_type="bool",
    )

    findings = validate_properties([wall], [rule])

    assert findings == []


def test_missing_primary_and_alias_properties_are_reported(ifc_model):
    model, wall = ifc_model

    pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomWallProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset,
        properties={"LoadBearing": True},
    )

    rule = PropertyRule(
        rule_id="WALL-011",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="ExternalFlag",
        property_aliases=(
            ("CustomWallProperties", "External"),
        ),
    )

    findings = validate_properties([wall], [rule])

    assert len(findings) == 1
    assert findings[0].status == FindingStatus.PROPERTY_MISSING
    assert findings[0].rule_id == "WALL-011"


def test_empty_primary_property_is_not_replaced_by_alias(ifc_model):
    model, wall = ifc_model

    primary_pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomPrimaryProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=primary_pset,
        properties={"ExternalFlag": ""},
    )

    alias_pset = ifcopenshell.api.run(
        "pset.add_pset",
        model,
        product=wall,
        name="CustomWallProperties",
    )

    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=alias_pset,
        properties={"External": True},
    )

    rule = PropertyRule(
        rule_id="WALL-012",
        element_type="IfcWall",
        property_set="CustomPrimaryProperties",
        property_name="ExternalFlag",
        property_aliases=(
            ("CustomWallProperties", "External"),
        ),
        expected_value_type="bool",
    )

    findings = validate_properties([wall], [rule])

    assert len(findings) == 1
    assert findings[0].status == FindingStatus.EMPTY
    assert findings[0].property_set == "CustomPrimaryProperties"
    assert findings[0].property_name == "ExternalFlag"
    assert findings[0].actual_value == ""
