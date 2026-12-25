import ifcopenshell
from ifcopenshell.util.element import get_psets

model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

wall = model.by_type("IfcWall")[0]

psets = get_psets(wall)


def inspect_properties(data, level=0):

    for name, value in data.items():

        if name == "id":
            continue

        if isinstance(value, dict):

            print("  " * level + f"{name}:")

            inspect_properties(value, level + 1)

        else:

            print("  " * level + f"{name}: {value!r}")


for pset_name, properties in psets.items():

    print(f"\nProperty Set: {pset_name}")

    inspect_properties(properties)
