import ifcopenshell
import ifcopenshell.geom

from compliance_checker.core.findings import (
    Finding,
    FindingStatus,
    Severity,
)


def validate_geometry(
    elements: list,
    tolerance: float = 1e-6,
) -> list[Finding]:
    """Validate the geometry of IFC elements."""

    findings = []
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)

    for element in elements:
        representation = getattr(element, "Representation", None)

        if representation is None:
            findings.append(
                Finding(
                    element_type=element.is_a(),
                    global_id=element.GlobalId,
                    element_name=element.Name,
                    property_set="Geometry",
                    property_name="Representation",
                    status=FindingStatus.MISSING,
                    severity=Severity.ERROR,
                    message="Element has no geometric representation.",
                )
            )
            continue

        try:
            shape = ifcopenshell.geom.create_shape(
                settings,
                element,
            )
            vertices = shape.geometry.verts

            if not vertices:
                raise ValueError("Geometry contains no vertices.")

            x_values = vertices[0::3]
            y_values = vertices[1::3]
            z_values = vertices[2::3]

            dimensions = (
                max(x_values) - min(x_values),
                max(y_values) - min(y_values),
                max(z_values) - min(z_values),
            )

            if any(dimension <= tolerance for dimension in dimensions):
                findings.append(
                    Finding(
                        element_type=element.is_a(),
                        global_id=element.GlobalId,
                        element_name=element.Name,
                        property_set="Geometry",
                        property_name="Dimensions",
                        status=FindingStatus.INVALID,
                        severity=Severity.ERROR,
                        message=(
                            "Element has zero or near-zero geometric "
                            f"dimensions: {dimensions}."
                        ),
                        actual_value=dimensions,
                    )
                )

        except Exception as error:
            findings.append(
                Finding(
                    element_type=element.is_a(),
                    global_id=element.GlobalId,
                    element_name=element.Name,
                    property_set="Geometry",
                    property_name="Representation",
                    status=FindingStatus.INVALID,
                    severity=Severity.ERROR,
                    message=f"Failed to create element geometry: {error}",
                )
            )

    return findings
