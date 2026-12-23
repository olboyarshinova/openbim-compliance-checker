
import ifcopenshell
from ifcopenshell.util.element import get_psets, get_type
from collections import Counter


model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

walls = model.by_type("IfcWall")

untyped_walls = []

for wall in walls:
    psets = get_psets(wall)

    wall_properties = psets.get(
        "Architectural Wall Properties", {}
    )

    wall_type = wall_properties.get("Type")

    if wall_type is None or not str(wall_type).strip():
        untyped_walls.append(wall)


print(f"Total walls: {len(walls)}")
print(f"Walls without custom Type: {len(untyped_walls)}")


type_assignments = Counter()
object_types = Counter()
predefined_types = Counter()


for wall in untyped_walls:

    ifc_type = get_type(wall)

    if ifc_type:
        assignment = (
            f"{ifc_type.is_a()} | "
            f"{ifc_type.Name}"
        )
    else:
        assignment = "<NO IFC TYPE ASSIGNMENT>"

    type_assignments[assignment] += 1

    object_type = getattr(wall, "ObjectType", None)
    object_types[str(object_type)] += 1

    predefined_type = getattr(wall, "PredefinedType", None)
    predefined_types[str(predefined_type)] += 1


print("\nIFC TYPE ASSIGNMENTS:")

for name, count in type_assignments.most_common():
    print(f"  {name}: {count}")


print("\nOBJECT TYPE:")

for name, count in object_types.most_common():
    print(f"  {name}: {count}")


print("\nPREDEFINED TYPE:")

for name, count in predefined_types.most_common():
    print(f"  {name}: {count}")


print("\nSAMPLE OF 15 WALLS:")

for wall in untyped_walls[:15]:

    ifc_type = get_type(wall)

    print("\nName:", wall.Name)
    print("GlobalId:", wall.GlobalId)
    print("ObjectType:", getattr(wall, "ObjectType", None))
    print("PredefinedType:", getattr(wall, "PredefinedType", None))

    if ifc_type:
        print("IFC Type:", ifc_type.is_a())
        print("IFC Type Name:", ifc_type.Name)
    else:
        print("IFC Type: Not assigned")
