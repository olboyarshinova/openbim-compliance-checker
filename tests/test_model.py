from pathlib import Path

import ifcopenshell
import pytest

from compliance_checker.core.model import (
    ModelLoadError,
    inspect_model,
    load_ifc_model,
)


def test_load_valid_ifc_file(tmp_path: Path):
    """A valid IFC file should be loaded successfully."""

    file_path = tmp_path / "test_model.ifc"

    model = ifcopenshell.file(schema="IFC4")
    model.write(str(file_path))

    loaded_model = load_ifc_model(file_path)

    assert loaded_model.schema == "IFC4"


def test_load_nonexistent_file():
    """Loading a nonexistent file should raise ModelLoadError."""

    with pytest.raises(ModelLoadError, match="File does not exist"):
        load_ifc_model("nonexistent_model.ifc")


def test_load_directory_instead_of_file(tmp_path: Path):
    """A directory should not be accepted as an IFC file."""

    with pytest.raises(ModelLoadError, match="Path is not a file"):
        load_ifc_model(tmp_path)


def test_load_invalid_ifc_file(tmp_path: Path):
    """An invalid IFC file should raise ModelLoadError."""

    file_path = tmp_path / "invalid.ifc"
    file_path.write_text("This is not a valid IFC file.")

    with pytest.raises(ModelLoadError, match="Failed to load IFC model"):
        load_ifc_model(file_path)


def test_inspect_empty_model():
    """An empty IFC model should return valid basic information."""

    model = ifcopenshell.file(schema="IFC4")

    info = inspect_model(model)

    assert info.schema == "IFC4"
    assert info.project_name is None
    assert info.total_products == 0
    assert info.entity_counts["IfcWall"] == 0
    assert info.entity_counts["IfcDoor"] == 0


def test_inspect_model_returns_all_expected_entity_types():
    """Inspection should include all configured entity types."""

    model = ifcopenshell.file(schema="IFC4")

    info = inspect_model(model)

    expected_types = {
        "IfcWall",
        "IfcDoor",
        "IfcWindow",
        "IfcSlab",
        "IfcColumn",
        "IfcBeam",
        "IfcSpace",
        "IfcBuildingStorey",
    }

    assert set(info.entity_counts.keys()) == expected_types
