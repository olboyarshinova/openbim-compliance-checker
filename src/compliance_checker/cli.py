import argparse
import sys
from collections import Counter

from compliance_checker.core.model import (
    ModelLoadError,
    inspect_model,
    load_ifc_model,
)
from compliance_checker.reports.json_report import save_json_report
from compliance_checker.rules.default_rules import DEFAULT_PROPERTY_RULES
from compliance_checker.rules.model_profiles import MODEL_PROFILES
from compliance_checker.validators.property_validator import validate_properties

SUPPORTED_ELEMENTS = [
    "IfcWall",
    "IfcDoor",
    "IfcWindow",
    "IfcSlab",
]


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
    inspect_parser.add_argument("file", help="Path to the IFC file.")

    validate_parser = subparsers.add_parser(
        "validate-properties",
        help="Validate IFC element properties against rules.",
    )
    validate_parser.add_argument("file", help="Path to the IFC file.")
    validate_parser.add_argument(
        "--element",
        choices=[*SUPPORTED_ELEMENTS, "all"],
        default="IfcWall",
        help="IFC element type to validate (default: IfcWall).",
    )
    validate_parser.add_argument(
        "--profile",
        choices=["standard", *MODEL_PROFILES.keys()],
        default="standard",
        help="Validation profile to use (default: standard).",
    )
    validate_parser.add_argument(
        "--output",
        help="Path to save the JSON report.",
    )
    validate_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Display individual findings.",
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
            element_types = (
                SUPPORTED_ELEMENTS
                if args.element == "all"
                else [args.element]
            )

            elements = [
                element
                for element_type in element_types
                for element in model.by_type(element_type)
            ]

            selected_rules = (
                DEFAULT_PROPERTY_RULES
                if args.profile == "standard"
                else MODEL_PROFILES[args.profile]
            )

            applicable_rules = [
                rule
                for rule in selected_rules
                if any(
                    element.is_a(rule.element_type)
                    for element in elements
                )
            ]

            findings = validate_properties(
                elements=elements,
                rules=applicable_rules,
            )

            severity_counts = Counter(
                finding.severity.value for finding in findings
            )
            status_counts = Counter(
                finding.status.value for finding in findings
            )

            print("\nPROPERTY VALIDATION REPORT")
            print(f"File: {args.file}")
            print(f"Profile: {args.profile}")
            print(f"Elements checked: {len(elements)}")
            print(f"Element types: {', '.join(element_types)}")
            print(f"Rules applied: {len(applicable_rules)}")
            print(f"Total findings: {len(findings)}")

            print("\nBY SEVERITY")
            for severity, count in sorted(severity_counts.items()):
                print(f"  {severity.upper()}: {count}")

            print("\nBY STATUS")
            for status, count in sorted(status_counts.items()):
                print(f"  {status}: {count}")

            if args.verbose:
                print("\nFINDINGS")

                for finding in findings:
                    print(
                        f"\n[{finding.severity.value.upper()}] "
                        f"{finding.rule_id}"
                    )
                    print(f"Element: {finding.element_type}")
                    print(f"Name: {finding.element_name or 'Unnamed'}")
                    print(f"GlobalId: {finding.global_id}")
                    print(
                        f"Property: "
                        f"{finding.property_set}.{finding.property_name}"
                    )
                    print(f"Status: {finding.status.value}")
                    print(f"Message: {finding.message}")

            if args.output:
                save_json_report(
                    findings=findings,
                    output_path=args.output,
                    model_file=args.file,
                )
                print(f"\nJSON report saved to: {args.output}")

            if not applicable_rules:
                print(
                    "\nNo applicable validation rules found "
                    "for the selected element types and profile."
                )
            elif not findings:
                print("\nNo issues found.")

    except (ModelLoadError, OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
