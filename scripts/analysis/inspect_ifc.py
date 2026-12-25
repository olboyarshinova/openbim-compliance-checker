import ifcopenshell
from ifcopenshell.util.element import get_psets

model_path = "examples/ifc/1807_EP_AR_v18.ifc"

model = ifcopenshell.open(model_path)

print("IFC model successfully opened!")
print(f"IFC schema: {model.schema}")

walls = model.by_type("IfcWall")

print(f"\nTotal walls: {len(walls)}")
print("\n--- WALL PROPERTY SETS ---")

for wall in walls[:2]:
    print(f"\nWall: {wall.Name}")
    print(f"GlobalId: {wall.GlobalId}")

    psets = get_psets(wall)

    for pset_name, properties in psets.items():

        print(f"\nProperty Set: {pset_name}")

        for property_name, value in properties.items():
            if property_name != "id":
                print(f"  {property_name}: {value!r}")
