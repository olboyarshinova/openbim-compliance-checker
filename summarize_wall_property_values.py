import ifcopenshell
from ifcopenshell.util.element import get_psets
from collections import Counter


model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

walls = model.by_type("IfcWall")


properties_to_check = [
    ("Architectural Wall Properties", "Fire Resistance"),
    ("Architectural Wall Properties", "Sound Insulation"),
    ("Architectural Wall Properties", "Thermal Transmittance"),
    ("Architectural Wall Properties", "Thickness"),
    ("Architectural Wall Properties", "External Finish"),
    ("Architectural Wall Properties", "Type"),
]


for pset_name, property_name in properties_to_check:

    values = Counter()
    missing_pset = 0
    missing_property = 0

    for wall in walls:

        psets = get_psets(wall)

        if pset_name not in psets:
            missing_pset += 1
            continue

        if property_name not in psets[pset_name]:
            missing_property += 1
            continue

        value = psets[pset_name][property_name]

        if value is None:
            display_value = "<Python None>"

        elif isinstance(value, str) and not value.strip():
            display_value = "<EMPTY>"

        else:
            display_value = str(value)

        values[display_value] += 1

    print("\n" + "=" * 70)
    print(f"{pset_name} → {property_name}")
    print("=" * 70)

    print(f"Missing Property Set: {missing_pset}")
    print(f"Missing Property: {missing_property}")
    print(f"Distinct values: {len(values)}")

    for value, count in values.most_common(15):
        print(f"{value!r}: {count}")
