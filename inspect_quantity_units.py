import ifcopenshell

model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

wall = model.by_type("IfcWall")[0]

print("Wall:", wall.Name)
print("GlobalId:", wall.GlobalId)


def inspect_quantity(quantity, level=0):

    indent = "  " * level

    print(f"\n{indent}Quantity: {quantity.Name}")
    print(f"{indent}IFC type: {quantity.is_a()}")

    # Check whether the quantity has its own unit
    if hasattr(quantity, "Unit"):

        unit = quantity.Unit

        if unit is not None:
            print(f"{indent}Explicit unit: {unit.is_a()}")
            print(f"{indent}Unit details: {unit.get_info()}")
        else:
            print(f"{indent}Explicit unit: None (project unit applies)")

    # Display the actual numeric value
    info = quantity.get_info()

    for key, value in info.items():

        if key.endswith("Value"):
            print(f"{indent}{key}: {value}")

    # Recursively inspect nested quantities
    if quantity.is_a("IfcPhysicalComplexQuantity"):

        for child in quantity.HasQuantities:
            inspect_quantity(child, level + 1)


for relationship in wall.IsDefinedBy:

    if not relationship.is_a("IfcRelDefinesByProperties"):
        continue

    definition = relationship.RelatingPropertyDefinition

    if definition.is_a("IfcElementQuantity"):

        print(f"\nQuantity Set: {definition.Name}")

        for quantity in definition.Quantities:
            inspect_quantity(quantity)
