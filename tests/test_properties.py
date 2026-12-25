from dataclasses import FrozenInstanceError

import pytest

from compliance_checker.core.properties import (
    PropertyStatus,
    PropertyValue,
)


def test_create_property_value():
    prop = PropertyValue(
        element_type="IfcWall",
        global_id="2Xz$...",
        property_set="Pset_WallCommon",
        property_name="IsExternal",
        status=PropertyStatus.FILLED,
        value=True,
        value_type="IfcBoolean",
    )

    assert prop.element_type == "IfcWall"
    assert prop.property_name == "IsExternal"
    assert prop.status == PropertyStatus.FILLED
    assert prop.value is True
    assert prop.value_type == "IfcBoolean"


def test_property_value_optional_fields_default_to_none():
    prop = PropertyValue(
        element_type="IfcWall",
        global_id="2Xz$...",
        property_set="Pset_WallCommon",
        property_name="IsExternal",
        status=PropertyStatus.EMPTY,
    )

    assert prop.element_name is None
    assert prop.value is None
    assert prop.value_type is None


def test_property_value_is_immutable():
    prop = PropertyValue(
        element_type="IfcWall",
        global_id="2Xz$...",
        property_set="Pset_WallCommon",
        property_name="IsExternal",
        status=PropertyStatus.FILLED,
        value=True,
    )

    with pytest.raises(FrozenInstanceError):
        prop.value = False


def test_property_status_values():
    assert PropertyStatus.PSET_MISSING == "pset_missing"
    assert PropertyStatus.PROPERTY_MISSING == "property_missing"
    assert PropertyStatus.EMPTY == "empty"
    assert PropertyStatus.PLACEHOLDER == "placeholder"
    assert PropertyStatus.FILLED == "filled"
