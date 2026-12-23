
import shutil
import ifcopenshell
from pathlib import Path


# --------------------------------------------------
# 1. File paths
# --------------------------------------------------

source_path = Path("examples/ifc/1807_EP_AR_v18.ifc")
output_path = Path("examples/ifc/1807_EP_AR_v18_english.ifc")


# --------------------------------------------------
# 2. Translation dictionaries
# --------------------------------------------------

pset_names = {
    "AR_Sein": "Architectural Wall Properties",
    "Arhitektuur(3)": "Architecture (3)",
    "Arhitektuur": "Architecture",
    "Ehituskonstruktsioonid(2)": "Structural Elements (2)",
}

property_names = {
    # Properties from AR_Sein
    "001_Nimetus": "Name",
    "205_Tüüp": "Type",
    "325_Helipidavus": "Sound Insulation",
    "330_Tulekindlus": "Fire Resistance",
    "335_Välispiire": "External Envelope",
    "340_Soojusläbivus": "Thermal Transmittance",
    "376_Viimistlus_väljast": "External Finish",
    "500_Kandev": "Load Bearing",
    "505_Paksus": "Thickness",
    "600_Bruto_pindala": "Gross Area",
    "605_Neto_pindala": "Net Area",

    # Properties from Arhitektuur(3)
    "07 Helipidavus": "07 Sound Insulation",
    "04 Tulepüsivus": "04 Fire Resistance",
    "08 Soojusläbivus (U-arv)": "08 Thermal Transmittance (U-value)",
    # Properties from Ehituskonstruktsioonid(2)
    "01 Nimetus": "01 Name",
    "02 Materjal": "02 Material",
}


# --------------------------------------------------
# 3. Create a copy of the original IFC file
# --------------------------------------------------

if not source_path.exists():
    raise FileNotFoundError(f"Source file not found: {source_path}")

shutil.copy2(source_path, output_path)

print(f"Original file: {source_path}")
print(f"Working copy: {output_path}")


# --------------------------------------------------
# 4. Open the copied IFC model
# --------------------------------------------------

model = ifcopenshell.open(str(output_path))

print(f"\nIFC schema: {model.schema}")


# --------------------------------------------------
# 5. Rename property sets and properties
# --------------------------------------------------

renamed_psets = 0
renamed_properties = 0

for pset in model.by_type("IfcPropertySet"):

    # Rename the property set
    if pset.Name in pset_names:

        old_name = pset.Name
        pset.Name = pset_names[old_name]

        renamed_psets += 1

        print(f"\nProperty Set: {old_name} -> {pset.Name}")

    # Rename properties inside the property set
    for prop in pset.HasProperties:

        if prop.Name in property_names:

            old_name = prop.Name
            prop.Name = property_names[old_name]

            renamed_properties += 1

            print(f"  {old_name} -> {prop.Name}")


# --------------------------------------------------
# 6. Save the modified IFC model
# --------------------------------------------------

model.write(str(output_path))


# --------------------------------------------------
# 7. Display the results
# --------------------------------------------------

print("\n--- TRANSLATION SUMMARY ---")
print(f"Renamed property sets: {renamed_psets}")
print(f"Renamed properties: {renamed_properties}")

print("\nModified IFC file saved successfully!")
print(f"Output file: {output_path}")
