
import ifcopenshell

model_path = "examples/ifc/1807_EP_AR_v18_english.ifc"

model = ifcopenshell.open(model_path)

print(f"IFC schema: {model.schema}")
print("\n--- TRANSLATED PROPERTY SETS ---")

for pset in model.by_type("IfcPropertySet"):

    if pset.Name in [
        "Architectural Wall Properties",
        "Architecture (3)",
        "Architecture",
        "Structural Elements (2)",
    ]:

        print(f"\nProperty Set: {pset.Name}")

        for prop in pset.HasProperties:
            print(f"  {prop.Name}: {prop.NominalValue}")
