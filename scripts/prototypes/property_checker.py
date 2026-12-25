import ifcopenshell
from ifcopenshell.util.element import get_psets


model_path = "examples/ifc/1807_EP_AR_v18_english.ifc"
model = ifcopenshell.open(model_path)

print(f"IFC schema: {model.schema}")

walls = model.by_type("IfcWall")[:10]

print(f"\nChecking {len(walls)} walls...")


issues = []

empty_count = 0
placeholder_count = 0
filled_count = 0


def check_properties(data, wall, pset_name, property_path=""):

    global empty_count, placeholder_count, filled_count

    for name, value in data.items():

        if name == "id":
            continue

        current_path = (
            f"{property_path}.{name}"
            if property_path
            else name
        )

        if isinstance(value, dict):

            check_properties(
                value,
                wall,
                pset_name,
                current_path
            )

            continue

        if value is None or (
            isinstance(value, str) and not value.strip()
        ):
            status = "EMPTY"
            empty_count += 1

        elif isinstance(value, str) and value.strip() == "-":
            status = "PLACEHOLDER"
            placeholder_count += 1

        else:
            status = "FILLED"
            filled_count += 1

        if status in ("EMPTY", "PLACEHOLDER"):

            issues.append({
                "global_id": wall.GlobalId,
                "element_name": wall.Name,
                "ifc_type": wall.is_a(),
                "property_set": pset_name,
                "property_name": current_path,
                "value": value,
                "status": status,
            })


for wall in walls:

    psets = get_psets(wall)

    for pset_name, properties in psets.items():

        check_properties(
            properties,
            wall,
            pset_name
        )


print("\n" + "=" * 60)
print("PROPERTY CHECK SUMMARY")
print("=" * 60)

print(f"Checked walls: {len(walls)}")
print(f"Empty properties: {empty_count}")
print(f"Placeholder properties: {placeholder_count}")
print(f"Filled properties: {filled_count}")
print(f"Total issues: {len(issues)}")

print("\n" + "=" * 60)
print("ISSUES")
print("=" * 60)

for issue in issues:

    print(
        f"\n{issue['ifc_type']} | "
        f"{issue['element_name']} | "
        f"{issue['global_id']}"
    )

    print(
        f"  {issue['property_set']}."
        f"{issue['property_name']}: "
        f"{issue['value']!r} "
        f"[{issue['status']}]"
    )
