import ifcopenshell
from ifcopenshell.util.element import get_psets
from collections import defaultdict, Counter


model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

walls = model.by_type("IfcWall")


properties_to_check = [
    "Fire Resistance",
    "Sound Insulation",
    "Thermal Transmittance",
    "Thickness",
    "External Finish",
]


# Structure:
# wall_type -> property_name -> value -> count

stats = defaultdict(lambda: defaultdict(Counter))


for wall in walls:

    psets = get_psets(wall)

    wall_properties = psets.get(
        "Architectural Wall Properties", {}
    )

    wall_type = wall_properties.get("Type")

    if wall_type is None or not str(wall_type).strip():
        wall_type = "<EMPTY TYPE>"

    for property_name in properties_to_check:

        value = wall_properties.get(property_name)

        if value is None:
            value = "<MISSING>"

        elif isinstance(value, str) and not value.strip():
            value = "<EMPTY>"

        stats[wall_type][property_name][str(value)] += 1


# Print results

for wall_type in sorted(stats):

    total = sum(
        next(iter(stats[wall_type].values())).values()
    )

    print("\n" + "=" * 70)
    print(f"WALL TYPE: {wall_type}")
    print(f"Number of walls: {total}")
    print("=" * 70)

    for property_name in properties_to_check:

        print(f"\n{property_name}:")

        for value, count in stats[wall_type][property_name].most_common():

            print(f"  {value}: {count}")
