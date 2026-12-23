import ifcopenshell
from ifcopenshell.util.element import get_psets
from collections import defaultdict


# 1. Open IFC model

model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

walls = model.by_type("IfcWall")

print(f"IFC schema: {model.schema}")
print(f"Total walls: {len(walls)}")


# 2. Prepare statistics

stats = defaultdict(lambda: {
    "present_walls": set(),
    "empty": 0,
    "placeholder": 0,
    "filled": 0,
})


# 3. Classify property values

def get_status(value):

    if value is None:
        return "EMPTY"

    if isinstance(value, str):

        if not value.strip():
            return "EMPTY"

        if value.strip() == "-":
            return "PLACEHOLDER"

    return "FILLED"


# 4. Recursively inspect actual properties

def inspect_properties(data, wall, pset_name, parent_path=""):

    for name, value in data.items():

        if name == "id":
            continue

        current_path = (
            f"{parent_path}.{name}"
            if parent_path
            else name
        )

        if isinstance(value, dict):

            # Complex IFC properties and quantities
            # store actual properties inside "properties".

            if "properties" in value:

                inspect_properties(
                    value["properties"],
                    wall,
                    pset_name,
                    current_path
                )

            else:

                inspect_properties(
                    value,
                    wall,
                    pset_name,
                    current_path
                )

            continue

        key = (pset_name, current_path)

        stats[key]["present_walls"].add(wall.GlobalId)

        status = get_status(value)

        stats[key][status.lower()] += 1


# 5. Inspect every wall

for wall in walls:

    psets = get_psets(wall)

    for pset_name, properties in psets.items():

        inspect_properties(
            properties,
            wall,
            pset_name
        )


# 6. Print statistics

print("\n" + "=" * 80)
print("WALL PROPERTY ANALYSIS")
print("=" * 80)

for (pset_name, property_name), data in sorted(stats.items()):

    present = len(data["present_walls"])
    missing = len(walls) - present

    print(f"\nProperty Set: {pset_name}")
    print(f"Property: {property_name}")
    print(f"Present: {present}")
    print(f"Missing: {missing}")
    print(f"Empty: {data['empty']}")
    print(f"Placeholder: {data['placeholder']}")
    print(f"Filled: {data['filled']}")
