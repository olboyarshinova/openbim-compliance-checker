import ifcopenshell

model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

project = model.by_type("IfcProject")[0]

print(f"Project: {project.Name}")

units = project.UnitsInContext.Units

for unit in units:

    print("\nIFC entity:", unit.is_a())

    if unit.is_a("IfcSIUnit"):

        print("Unit type:", unit.UnitType)
        print("Name:", unit.Name)
        print("Prefix:", unit.Prefix)

    elif unit.is_a("IfcConversionBasedUnit"):

        print("Unit type:", unit.UnitType)
        print("Name:", unit.Name)

    elif unit.is_a("IfcMonetaryUnit"):

        print("Currency:", unit.Currency)

    else:

        print("Other unit type")
