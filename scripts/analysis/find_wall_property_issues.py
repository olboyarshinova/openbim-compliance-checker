import ifcopenshell
from ifcopenshell.util.element import get_psets


model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

walls = model.by_type("IfcWall")

issues = []

PLACEHOLDERS = {"-", "none", "n/a", "not defined"}


def get_status(value):

    if value is None:
        return "EMPTY"

    if isinstance(value, str):

        normalized = value.strip().lower()

        if not normalized:
            return "EMPTY"

        if normalized in PLACEHOLDERS:
            return "PLACEHOLDER"

    return "FILLED"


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

            if "properties" in value:
                inspect_properties(
                    value["properties"],
                    wall,
                    pset_name,
                    current_path
                )

            continue

        status = get_status(value)

        if status in {"EMPTY", "PLACEHOLDER"}:

            issues.append({
                "GlobalId": wall.GlobalId,
                "Wall Name": wall.Name,
                "Property Set": pset_name,
                "Property": current_path,
                "Value": value,
                "Status": status,
            })


for wall in walls:

    psets = get_psets(wall)

    for pset_name, properties in psets.items():

        inspect_properties(
            properties,
            wall,
            pset_name
        )


print(f"Total walls: {len(walls)}")
print(f"Total findings: {len(issues)}")

print("\nFIRST 20 FINDINGS")
print("=" * 80)

for issue in issues[:20]:

    print(f"\nGlobalId: {issue['GlobalId']}")
    print(f"Wall: {issue['Wall Name']}")
    print(f"Property Set: {issue['Property Set']}")
    print(f"Property: {issue['Property']}")
    print(f"Value: {issue['Value']!r}")
    print(f"Status: {issue['Status']}")
