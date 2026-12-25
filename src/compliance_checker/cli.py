import argparse
import sys

from compliance_checker.core.model import (
    ModelLoadError,
    inspect_model,
    load_ifc_model,
)
from compliance_checker.rules.default_rules import DEFAULT_PROPERTY_RULES
from compliance_checker.validators.property_validator import validate_properties


def main():
    """Run the OpenBIM Compliance Checker CLI."""

    parser = argparse.ArgumentParser(
        prog="compliance-checker",
        description="Inspect and validate IFC building models.",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    inspect_parser = subparsers.add_parser(
        "inspect",
        help="Display basic information about an IFC model.",
    )
    inspect_parser.add_argument(
        "file",
        help="Path to the IFC file.",
    )

    validate_parser = subparsers.add_parser(
        "validate-properties",
        help="Validate IFC element properties against default rules.",
    )
    validate_parser.add_argument(
        "file",
        help="Path to the IFC file.",
    )

    args = parser.parse_args()

    try:
        model = load_ifc_model(args.file)

        if args.command == "inspect":
            info = inspect_model(model, file_name=args.file)

            print("IFC MODEL INSPECTION")
            print(f"File: {info.file_name}")
            print(f"Schema: {info.schema}")
            print(f"Project: {info.project_name or 'Not specified'}")
            print(f"Total products: {info.total_products}")
            print("Entity counts:")

            for entity_type, count in info.entity_counts.items():
                print(f"  {entity_type}: {count}")

        elif args.command == "validate-properties":
            walls = model.by_type("IfcWall")

            findings = validate_properties(
                elements=walls,
                rules=DEFAULT_PROPERTY_RULES,
            )

            print("PROPERTY VALIDATION REPORT")
            print(f"File: {args.file}")
            print(f"Elements checked: {len(walls)}")
            print(f"Rules applied: {len(DEFAULT_PROPERTY_RULES)}")
            print(f"Findings: {len(findings)}")

            if not findings:
                print("\nNo issues found.")
            else:
                print("\nFINDINGS")

                for finding in findings:
                    print(
                        f"\n[{finding.severity.value.upper()}] "
                        f"{finding.rule_id}"
                    )
                    print(f"Element: {finding.element_type}")
                    print(f"Name: {finding.element_name or 'Unnamed'}")
                    print(f"GlobalId: {finding.global_id}")
                    print(f"Property: {finding.property_set}.{finding.property_name}")
                    print(f"Status: {finding.status.value}")
                    print(f"Message: {finding.message}")

    except ModelLoadError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
