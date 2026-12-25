import ifcopenshell
import ifcopenshell.util.element
from pprint import pprint

model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

wall = model.by_type("IfcWall")[0]

print(f"Element: {wall.Name}")
print(f"GlobalId: {wall.GlobalId}")
print(f"IFC type: {wall.is_a()}")

properties = ifcopenshell.util.element.get_psets(
    wall,
    should_inherit=True,
)

pprint(properties, sort_dicts=False)

walls = model.by_type("IfcWall")

print(f"Total walls: {len(walls)}")
