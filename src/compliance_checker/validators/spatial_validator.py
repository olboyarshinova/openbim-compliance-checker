from compliance_checker.core.findings import (
    Finding,
    FindingStatus,
    Severity,
)


def validate_spatial_structure(
    model,
    require_spaces: bool = False,
) -> list[Finding]:
    """Validate the basic spatial structure of an IFC model."""

    findings = []

    required_entities = [
        ("IfcProject", "Project"),
        ("IfcBuilding", "Building"),
        ("IfcBuildingStorey", "Building storey"),
    ]

    if require_spaces:
        required_entities.append(("IfcSpace", "Space"))

    for entity_type, label in required_entities:
        entities = model.by_type(entity_type)

        if not entities:
            findings.append(
                Finding(
                    element_type=entity_type,
                    global_id="MODEL",
                    element_name=None,
                    property_set="Spatial Structure",
                    property_name=label,
                    status=FindingStatus.MISSING,
                    severity=Severity.ERROR,
                    message=f"IFC model does not contain any {label.lower()} entities.",
                )
            )

    contained_elements = set()

    for relationship in model.by_type("IfcRelContainedInSpatialStructure"):
        for element in relationship.RelatedElements:
            contained_elements.add(element.id())

    for entity_type in (
        "IfcWall",
        "IfcDoor",
        "IfcWindow",
        "IfcSlab",
    ):
        for element in model.by_type(entity_type):
            if element.id() not in contained_elements:
                findings.append(
                    Finding(
                        element_type=element.is_a(),
                        global_id=element.GlobalId,
                        element_name=element.Name,
                        property_set="Spatial Structure",
                        property_name="Spatial Containment",
                        status=FindingStatus.MISSING,
                        severity=Severity.WARNING,
                        message=(
                            "Element is not assigned to a spatial structure "
                            "through IfcRelContainedInSpatialStructure."
                        ),
                    )
                )

    # Build a map of spatial decomposition relationships.
    parents = {}

    for relationship in model.by_type("IfcRelAggregates"):
        parent = relationship.RelatingObject

        for child in relationship.RelatedObjects:
            parents.setdefault(child.id(), []).append(parent)

    def has_parent(element, allowed_parent_types):
        return any(
            parent.is_a() in allowed_parent_types
            for parent in parents.get(element.id(), [])
        )

    def add_hierarchy_finding(element, expected_parent):
        findings.append(
            Finding(
                element_type=element.is_a(),
                global_id=element.GlobalId,
                element_name=element.Name,
                property_set="Spatial Hierarchy",
                property_name="Parent Relationship",
                status=FindingStatus.MISSING,
                severity=Severity.WARNING,
                message=(
                    f"Element is not connected to an expected parent: "
                    f"{expected_parent} through IfcRelAggregates."
                ),
            )
        )

    # IfcSite must be aggregated by IfcProject.
    for site in model.by_type("IfcSite"):
        if not has_parent(site, ("IfcProject",)):
            add_hierarchy_finding(site, "IfcProject")

    # IfcBuilding can belong to IfcSite or directly to IfcProject.
    for building in model.by_type("IfcBuilding"):
        if not has_parent(building, ("IfcSite", "IfcProject")):
            add_hierarchy_finding(building, "IfcSite or IfcProject")

    # IfcBuildingStorey must belong to IfcBuilding.
    for storey in model.by_type("IfcBuildingStorey"):
        if not has_parent(storey, ("IfcBuilding",)):
            add_hierarchy_finding(storey, "IfcBuilding")

    # IfcSpace must belong to a storey.
    # Accept both aggregation and spatial containment relationships.
    for space in model.by_type("IfcSpace"):
        has_storey_parent = has_parent(space, ("IfcBuildingStorey",))

        has_storey_containment = any(
            relationship.RelatingStructure.is_a() == "IfcBuildingStorey"
            and space in relationship.RelatedElements
            for relationship in model.by_type(
                "IfcRelContainedInSpatialStructure"
            )
        )

        if not has_storey_parent and not has_storey_containment:
            add_hierarchy_finding(space, "IfcBuildingStorey")

    return findings
