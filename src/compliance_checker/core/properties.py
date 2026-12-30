from dataclasses import dataclass
from enum import StrEnum

import ifcopenshell
import ifcopenshell.util.element


class PropertyStatus(StrEnum):
    PSET_MISSING = "pset_missing"
    PROPERTY_MISSING = "property_missing"
    EMPTY = "empty"
    PLACEHOLDER = "placeholder"
    FILLED = "filled"

@dataclass(frozen=True, slots=True)
class PropertyValue:
    """Represent a property extracted from an IFC element."""

    element_type: str
    global_id: str
    property_set: str
    property_name: str
    status: PropertyStatus

    element_name: str | None = None
    value: object | None = None
    value_type: str | None = None

def extract_element_properties(element) -> list[PropertyValue]:
    """Extract properties from an IFC element, including nested properties."""

    psets = ifcopenshell.util.element.get_psets(
        element,
        should_inherit=True,
    )

    extracted_properties = []

    def process_properties(
        property_set: str,
        properties: dict,
    ) -> None:
        for property_name, value in properties.items():
            if property_name in {"id", "type", "UsageName", "Discrimination"}:
                continue

            if isinstance(value, dict) and "properties" in value:
                nested_property_set = (
                    f"{property_set} / {property_name}"
                )
                process_properties(
                    nested_property_set,
                    value["properties"],
                )
                continue

            if value is None or (
                isinstance(value, str) and not value.strip()
            ):
                status = PropertyStatus.EMPTY
            else:
                status = PropertyStatus.FILLED

            extracted_properties.append(
                PropertyValue(
                    element_type=element.is_a(),
                    global_id=element.GlobalId,
                    property_set=property_set,
                    property_name=property_name,
                    status=status,
                    element_name=element.Name,
                    value=value,
                    value_type=type(value).__name__,
                )
            )

    for pset_name, pset_data in psets.items():
        process_properties(pset_name, pset_data)

    return extracted_properties


def get_property_value(
    element,
    property_set_name: str,
    property_name: str,
) -> tuple[PropertyStatus, object | None]:
    """Get an IFC property value and determine its status."""

    psets = ifcopenshell.util.element.get_psets(
        element,
        should_inherit=True,
    )

    if property_set_name not in psets:
        return PropertyStatus.PSET_MISSING, None

    properties = psets[property_set_name]

    if property_name not in properties:
        return PropertyStatus.PROPERTY_MISSING, None

    value = properties[property_name]

    if value is None or (
        isinstance(value, str) and not value.strip()
    ):
        return PropertyStatus.EMPTY, value

    return PropertyStatus.FILLED, value


def get_property_set_status(
    element,
    property_set_name: str,
    property_name: str,
) -> PropertyStatus:
    """Determine whether a property set and property exist on an IFC element."""

    status, _ = get_property_value(
        element,
        property_set_name,
        property_name,
    )
    return status
