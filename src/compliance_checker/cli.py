import argparse
import sys

from compliance_checker.core.model import (
    ModelLoadError,
    inspect_model,
    load_ifc_model,
)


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

    args = parser.parse_args()

    if args.command == "inspect":
        try:
            model = load_ifc_model(args.file)
            info = inspect_model(model, file_name=args.file)

        except ModelLoadError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1

        print("IFC MODEL INSPECTION")
        print(f"File: {info.file_name}")
        print(f"Schema: {info.schema}")
        print(f"Project: {info.project_name or 'Not specified'}")
        print(f"Total products: {info.total_products}")
        print("Entity counts:")

        for entity_type, count in info.entity_counts.items():
            print(f"  {entity_type}: {count}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
