from dataclasses import dataclass
from pathlib import Path

import yaml

from compliance_checker.core.findings import Severity
from compliance_checker.rules.property_rules import PropertyRule


@dataclass(frozen=True, slots=True)
class LoadedProfile:
    name: str
    rules: list[PropertyRule]


def load_profile(path: str | Path) -> LoadedProfile:
    """Load validation rules from a YAML profile."""

    profile_path = Path(path)

    if not profile_path.is_file():
        raise ValueError(f"Profile file not found: {profile_path}")

    try:
        with profile_path.open(encoding="utf-8") as file:
            config = yaml.safe_load(file)
    except yaml.YAMLError as error:
        raise ValueError(
            f"Invalid YAML profile: {error}"
        ) from error

    if not isinstance(config, dict):
        raise ValueError("Profile must contain a YAML mapping.")

    name = config.get("name")
    mappings = config.get("mappings")
    rules_config = config.get("rules")

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Profile must define a non-empty name.")

    if not isinstance(mappings, dict):
        raise ValueError("Profile must define a mappings section.")

    if not isinstance(rules_config, list) or not rules_config:
        raise ValueError("Profile must define a non-empty rules list.")

    rules = []

    for item in rules_config:
        if not isinstance(item, dict):
            raise ValueError("Each rule must be a YAML mapping.")

        required_fields = {"id", "element", "property"}
        missing_fields = required_fields - item.keys()

        if missing_fields:
            raise ValueError(
                f"Rule is missing required fields: "
                f"{', '.join(sorted(missing_fields))}"
            )

        property_name = item["property"]

        if not isinstance(property_name, str):
            raise ValueError("Rule property must be a string.")

        candidates = mappings.get(property_name)

        if not isinstance(candidates, list) or not candidates:
            raise ValueError(
                f"No property mappings defined for '{property_name}'."
            )

        for candidate in candidates:
            if (
                not isinstance(candidate, dict)
                or not isinstance(candidate.get("property_set"), str)
                or not isinstance(candidate.get("property"), str)
            ):
                raise ValueError(
                    f"Invalid mapping for property '{property_name}'."
                )

        primary = candidates[0]
        aliases = tuple(
            (candidate["property_set"], candidate["property"])
            for candidate in candidates[1:]
        )

        try:
            severity = Severity(
                item.get("severity", "error").lower()
            )
        except (ValueError, AttributeError) as error:
            raise ValueError(
                f"Invalid severity in rule '{item['id']}'."
            ) from error

        placeholders = item.get("placeholder_values", [])

        if not isinstance(placeholders, list) or not all(
            isinstance(value, str) for value in placeholders
        ):
            raise ValueError(
                f"Invalid placeholder_values in rule '{item['id']}'."
            )

        expected_type = item.get("expected_type")

        if expected_type is not None and expected_type not in {
            "str",
            "int",
            "float",
            "bool",
        }:
            raise ValueError(
                f"Unsupported expected_type in rule '{item['id']}': "
                f"{expected_type}"
            )

        rules.append(
            PropertyRule(
                rule_id=item["id"],
                element_type=item["element"],
                property_set=primary["property_set"],
                property_name=primary["property"],
                required=item.get("required", True),
                allow_empty=item.get("allow_empty", False),
                expected_value_type=expected_type,
                placeholder_values=tuple(placeholders),
                severity=severity,
                property_aliases=aliases,
            )
        )

    return LoadedProfile(name=name, rules=rules)


def load_named_profile(
    name: str,
    profiles_dir: str | Path = "profiles",
) -> LoadedProfile:
    """Find and load a YAML profile by its declared name."""

    directory = Path(profiles_dir)

    if not directory.is_dir():
        raise ValueError(f"Profiles directory not found: {directory}")

    matches = []

    profile_paths = sorted(
        (*directory.glob("*.yaml"), *directory.glob("*.yml"))
    )

    for path in profile_paths:
        profile = load_profile(path)

        if profile.name == name:
            matches.append(profile)

    if not matches:
        raise ValueError(f"Unknown validation profile: {name}")

    if len(matches) > 1:
        raise ValueError(
            f"Multiple profiles have the name '{name}'. "
            "Profile names must be unique."
        )

    return matches[0]


def list_profiles(
    profiles_dir: str | Path = "profiles",
) -> list[str]:
    """Return names of available YAML validation profiles."""

    directory = Path(profiles_dir)

    if not directory.is_dir():
        raise ValueError(f"Profiles directory not found: {directory}")

    names = ["standard"]
    seen = {"standard"}

    profile_paths = sorted(
        (*directory.glob("*.yaml"), *directory.glob("*.yml"))
    )

    for path in profile_paths:
        profile = load_profile(path)

        if profile.name in seen:
            raise ValueError(
                f"Duplicate validation profile name: '{profile.name}'"
            )

        names.append(profile.name)
        seen.add(profile.name)

    return names
