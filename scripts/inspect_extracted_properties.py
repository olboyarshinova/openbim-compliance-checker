import ifcopenshell
from collections import Counter

from compliance_checker.core.properties import (
    extract_element_properties,
)

model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

walls = model.by_type("IfcWall")

all_properties = []

for wall in walls:
    properties = extract_element_properties(wall)
    all_properties.extend(properties)

print(f"Total walls: {len(walls)}")
print(f"Total extracted properties: {len(all_properties)}")

status_counts = Counter(
    prop.status.value for prop in all_properties
)

print("\nProperties by status:")

for status, count in status_counts.items():
    print(f"{status}: {count}")

property_set_counts = Counter(
    prop.property_set for prop in all_properties
)

print("\nProperties by Property Set:")

for property_set, count in property_set_counts.most_common():
    print(f"{property_set}: {count}")

property_counts = Counter(
    (prop.property_set, prop.property_name)
    for prop in all_properties
)

print("\nMost common properties:")

for (property_set, property_name), count in property_counts.most_common(40):
    print(f"{property_set} | {property_name}: {count}")
