
import ifcopenshell
from ifcopenshell.util.element import get_psets, get_type
from collections import defaultdict


model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

walls = model.by_type("IfcWall")

types = {}

for wall in walls:

    psets = get_psets(wall)

    wall_properties = psets.get(
        "Architectural Wall Properties", {}
    )

    custom_type = wall_properties.get("Type")

    if custom_type is not None and str(custom_type).strip():
        continue

    ifc_type = get_type(wall)

    if ifc_type:
        types[ifc_type.GlobalId] = ifc_type


print(f"Unique IFC wall types: {len(types)}")


def print_properties(data, level=0):

    for name, value in data.items():

        if name == "id":
            continue

        if isinstance(value, dict):

            print("  " * level + f"{name}:")

            print_properties(value, level + 1)

        else:

            print("  " * level + f"{name}: {value!r}")


for ifc_type in sorted(
    types.values(),
    key=lambda item: item.Name or ""
):

    print("\n" + "=" * 75)
    print("IFC TYPE:", ifc_type.is_a())
    print("Name:", ifc_type.Name)
    print("GlobalId:", ifc_type.GlobalId)
    print("=" * 75)

    type_psets = get_psets(ifc_type)

    if not type_psets:
        print("No property sets found.")
        continue

    for pset_name, properties in type_psets.items():

        print(f"\nProperty Set: {pset_name}")
        print_properties(properties)
