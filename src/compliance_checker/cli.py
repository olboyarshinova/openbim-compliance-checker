import argparse
import sys
from collections import Counter
from pathlib import Path

from compliance_checker.core.model import (
    ModelLoadError,
    inspect_model,
    load_ifc_model,
)
from compliance_checker.reports.json_report import save_json_report
from compliance_checker.rules.default_rules import DEFAULT_PROPERTY_RULES
from compliance_checker.rules.profile_loader import (
    list_profiles,
    load_named_profile,
    load_profile,
)
from compliance_checker.validators.geometry_validator import validate_geometry
from compliance_checker.validators.property_validator import validate_properties
from compliance_checker.validators.spatial_validator import (
    validate_spatial_structure,
)

SUPPORTED_ELEMENTS = [
    "IfcWall",
    "IfcDoor",
    "IfcWindow",
    "IfcSlab",
]


def get_selected_elements(model, element_option):
    """Get IFC elements matching the selected element type."""

    if element_option == "all":
        element_types = SUPPORTED_ELEMENTS
    else:
        element_types = [element_option]

    elements = []

    for element_type in element_types:
        elements.extend(model.by_type(element_type))

    return element_types, elements


def get_applicable_rules(selected_rules, elements):
    """Filter rules applicable to the selected IFC elements."""

    applicable_rules = []

    for rule in selected_rules:
        for element in elements:
            if element.is_a(rule.element_type):
                applicable_rules.append(rule)
                break

    return applicable_rules


def get_profile_rules(profile_name, profiles_dir="profiles"):
    """Load validation rules from a built-in or YAML profile."""

    if profile_name == "standard":
        return "standard", DEFAULT_PROPERTY_RULES

    profile_path = Path(profile_name)

    if profile_path.is_file():
        profile = load_profile(profile_path)
    else:
        profile = load_named_profile(
            profile_name,
            profiles_dir,
        )

    return profile.name, profile.rules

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
        default="standard",
        help=(
            "Validation profile: standard, a built-in profile name, "
            "or a YAML file path."
        ),
    )
    validate_parser.add_argument(
        "--profiles-dir",
        default="profiles",
        help="Directory containing YAML validation profiles.",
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

    list_parser = subparsers.add_parser(
        "list-profiles",
        help="List available validation profiles.",
    )
    list_parser.add_argument(
        "--profiles-dir",
        default="profiles",
        help="Directory containing YAML validation profiles.",
    )

    geometry_parser = subparsers.add_parser(
        "validate-geometry",
        help="Validate IFC element geometry",
    )
    geometry_parser.add_argument("file", help="Path to IFC file")
    geometry_parser.add_argument(
        "--element",
        choices=SUPPORTED_ELEMENTS,
        action="append",
        help="IFC element type to validate",
    )
    geometry_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show detailed findings",
    )
    geometry_parser.add_argument(
        "--output",
        help="Path to save the JSON report.",
    )

    spatial_parser = subparsers.add_parser(
        "validate-spatial",
        help="Validate IFC spatial structure.",
    )
    spatial_parser.add_argument("file", help="Path to the IFC file.")
    spatial_parser.add_argument(
        "--require-spaces",
        action="store_true",
        help="Require at least one IfcSpace entity.",
    )
    spatial_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Display individual findings.",
    )
    spatial_parser.add_argument(
        "--output",
        help="Path to save the JSON report.",
    )

    unified_parser = subparsers.add_parser(
        "validate",
        help="Run all IFC validation checks.",
    )
    unified_parser.add_argument(
        "file",
        help="Path to the IFC file.",
    )
    unified_parser.add_argument(
        "--element",
        choices=SUPPORTED_ELEMENTS,
        action="append",
        help="IFC element type to validate. Can be specified multiple times.",
    )
    unified_parser.add_argument(
        "--profile",
        default="standard",
        help="Validation profile name or YAML file path.",
    )
    unified_parser.add_argument(
        "--profiles-dir",
        default="profiles",
        help="Directory containing YAML validation profiles.",
    )
    unified_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Display individual findings.",
    )
    unified_parser.add_argument(
        "--output",
        help="Path to save the JSON report.",
    )

    args = parser.parse_args()

    try:
        if args.command == "list-profiles":
            profiles = list_profiles(args.profiles_dir)

            print("AVAILABLE VALIDATION PROFILES")

            for profile_name in profiles:
                print(f"  {profile_name}")

            return 0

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
            element_types, elements = get_selected_elements(
                model,
                args.element,
            )

            profile_name, selected_rules = get_profile_rules(
                args.profile,
                args.profiles_dir,
            )

            applicable_rules = get_applicable_rules(
                selected_rules,
                elements,
            )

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
            print(f"Profile: {profile_name}")
            print(f"Elements checked: {len(elements)}")
            print(f"Element types: {', '.join(element_types)}")
            print(f"Applicable rules: {len(applicable_rules)}")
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

        elif args.command == "validate-spatial":
            findings = validate_spatial_structure(
                model,
                require_spaces=args.require_spaces,
            )

            severity_counts = Counter(
                finding.severity.value for finding in findings
            )

            status_counts = Counter(
                finding.status.value for finding in findings
            )

            print("\nSPATIAL VALIDATION REPORT")
            print(f"File: {args.file}")
            print(f"Total findings: {len(findings)}")

            print("\nBY SEVERITY")
            for severity, count in sorted(severity_counts.items()):
                print(f"  {severity.upper()}: {count}")

            print("\nBY STATUS")
            for status, count in sorted(status_counts.items()):
                print(f"  {status.upper()}: {count}")

            if args.verbose:
                print("\nFINDINGS")

                for finding in findings:
                    print(f"\n[{finding.severity.value.upper()}]")
                    print(f"Element: {finding.element_type}")
                    print(f"Name: {finding.element_name or 'Unnamed'}")
                    print(f"GlobalId: {finding.global_id}")
                    print(f"Status: {finding.status.value}")
                    print(f"Message: {finding.message}")

            if args.output:
                save_json_report(
                    findings=findings,
                    output_path=args.output,
                    model_file=args.file,
                )
                print(f"\nJSON report saved to: {args.output}")

            if not findings:
                print("\nNo spatial issues found.")

        elif args.command == "validate":
            element_types = args.element or SUPPORTED_ELEMENTS

            elements = []

            for element_type in element_types:
                elements.extend(model.by_type(element_type))

            profile_name, selected_rules = get_profile_rules(
                args.profile,
                args.profiles_dir,
            )

            applicable_rules = get_applicable_rules(
                selected_rules,
                elements,
            )

            # Property validation
            property_findings = validate_properties(
                elements=elements,
                rules=applicable_rules,
            )

            # Geometry validation
            geometry_findings = validate_geometry(elements)

            # Spatial validation
            spatial_findings = validate_spatial_structure(model)

            # Combine all findings
            findings = (
                property_findings
                + geometry_findings
                + spatial_findings
            )

            severity_counts = Counter(
                finding.severity.value for finding in findings
            )

            status_counts = Counter(
                finding.status.value for finding in findings
            )

            print("\nUNIFIED IFC VALIDATION REPORT")
            print(f"File: {args.file}")
            print(f"Profile: {profile_name}")
            print(f"Elements checked: {len(elements)}")
            print(f"Element types: {', '.join(element_types)}")
            print(f"Total findings: {len(findings)}")

            print("\nFINDINGS BY VALIDATOR")
            print(f"  Properties: {len(property_findings)}")
            print(f"  Geometry: {len(geometry_findings)}")
            print(f"  Spatial: {len(spatial_findings)}")

            print("\nBY SEVERITY")
            for severity, count in sorted(severity_counts.items()):
                print(f"  {severity.upper()}: {count}")

            print("\nBY STATUS")
            for status, count in sorted(status_counts.items()):
                print(f"  {status.upper()}: {count}")

            if args.verbose:
                print("\nFINDINGS")

                for finding in findings:
                    print(f"\n[{finding.severity.value.upper()}]")
                    print(f"Element: {finding.element_type}")
                    print(f"Name: {finding.element_name or 'Unnamed'}")
                    print(f"GlobalId: {finding.global_id}")
                    print(f"Property set: {finding.property_set}")
                    print(f"Property: {finding.property_name}")
                    print(f"Status: {finding.status.value}")
                    print(f"Message: {finding.message}")

            if args.output:
                save_json_report(
                    findings=findings,
                    output_path=args.output,
                    model_file=args.file,
                    validator_findings={
                        "properties": property_findings,
                        "geometry": geometry_findings,
                        "spatial": spatial_findings,
                    },
                )
                print(f"\nJSON report saved to: {args.output}")

            if not findings:
                print("\nNo validation issues found.")

    except (ModelLoadError, OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
