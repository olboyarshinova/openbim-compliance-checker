import ifcopenshell
from ifcopenshell.util.element import get_psets
from collections import defaultdict


model = ifcopenshell.open(
    "examples/ifc/1807_EP_AR_v18_english.ifc"
)

walls = model.by_type("IfcWall")


property_pairs = [
    (
        "Architectural Wall Properties",
        "Fire Resistance",
        "Architecture",
        "04 Fire Resistance",
    ),
    (
        "Architectural Wall Properties",
        "Sound Insulation",
        "Architecture",
        "07 Sound Insulation",
    ),
    (
        "Architectural Wall Properties",
        "Thermal Transmittance",
        "Architecture",
        "08 Thermal Transmittance (U-value)",
    ),
]


def inspect_value(psets, pset_name, property_name):

    if pset_name not in psets:
        return "PSET_MISSING", None

    properties = psets[pset_name]

    if property_name not in properties:
        return "PROPERTY_MISSING", None

    value = properties[property_name]

    if value is None:
        return "EMPTY", value

    if isinstance(value, str):

        normalized = value.strip().lower()

        if not normalized:
            return "EMPTY", value

        if normalized in {"-", "none", "n/a"}:
            return "PLACEHOLDER", value

    return "FILLED", value


def compare_values(status1, value1, status2, value2):

    if status1 == "FILLED" and status2 == "FILLED":

        if str(value1).strip().lower() == str(value2).strip().lower():
            return "BOTH_FILLED_EQUAL"

        return "BOTH_FILLED_DIFFERENT"

    return f"{status1} / {status2}"


for pset1, prop1, pset2, prop2 in property_pairs:

    results = defaultdict(int)
    examples = defaultdict(list)

    for wall in walls:

        psets = get_psets(wall)

        status1, value1 = inspect_value(
            psets, pset1, prop1
        )

        status2, value2 = inspect_value(
            psets, pset2, prop2
        )

        category = compare_values(
            status1, value1,
            status2, value2
        )

        results[category] += 1

        if len(examples[category]) < 3:

            examples[category].append({
                "GlobalId": wall.GlobalId,
                "Wall": wall.Name,
                "Value 1": value1,
                "Value 2": value2,
            })

    print("\n" + "=" * 80)
    print(f"{pset1}.{prop1}")
    print(f"VS")
    print(f"{pset2}.{prop2}")
    print("=" * 80)

    for category, count in sorted(results.items()):

        print(f"\n{category}: {count}")

        for example in examples[category]:

            print(f"  GlobalId: {example['GlobalId']}")
            print(f"  Wall: {example['Wall']}")
            print(f"  Value 1: {example['Value 1']!r}")
            print(f"  Value 2: {example['Value 2']!r}")
