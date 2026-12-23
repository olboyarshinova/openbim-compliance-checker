
from dataclasses import dataclass
from pathlib import Path

import ifcopenshell


class ModelLoadError(Exception):
    """Raised when an IFC model cannot be loaded."""


@dataclass
class ModelInfo:
    """Basic information extracted from an IFC model."""

    file_name: str
    schema: str
    project_name: str | None
    total_products: int
    entity_counts: dict[str, int]


def load_ifc_model(file_path: str | Path):
    """Load an IFC model from a file."""

    path = Path(file_path)

    if not path.exists():
        raise ModelLoadError(f"File does not exist: {path}")

    if not path.is_file():
        raise ModelLoadError(f"Path is not a file: {path}")

    try:
        return ifcopenshell.open(str(path))
    except Exception as error:
        raise ModelLoadError(
            f"Failed to load IFC model: {path}"
        ) from error


def inspect_model(model, file_name: str = "<memory>") -> ModelInfo:
    """Extract basic information from an already loaded IFC model."""

    projects = model.by_type("IfcProject")

    project_name = None

    if projects:
        project_name = projects[0].Name

    entity_types = [
        "IfcWall",
        "IfcDoor",
        "IfcWindow",
        "IfcSlab",
        "IfcColumn",
        "IfcBeam",
        "IfcSpace",
        "IfcBuildingStorey",
    ]

    entity_counts = {
        entity_type: len(model.by_type(entity_type))
        for entity_type in entity_types
    }

    return ModelInfo(
        file_name=file_name,
        schema=model.schema,
        project_name=project_name,
        total_products=len(model.by_type("IfcProduct")),
        entity_counts=entity_counts,
    )
