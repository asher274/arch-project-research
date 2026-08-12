from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class WorkType(StrEnum):
    INTERIOR_ALTERATION = "interior_alteration"
    GUT_STRUCTURAL_RENOVATION = "gut_structural_renovation"
    ADDITION_ENLARGEMENT = "addition_enlargement"
    NEW_BUILDING = "new_building"
    DEMOLITION = "demolition"
    CHANGE_OF_USE_OCCUPANCY = "change_of_use_occupancy"
    EXTERIOR_FACADE_ROOF = "exterior_facade_roof"
    SITE_LANDSCAPE_POOL = "site_landscape_pool"
    SUBDIVISION_LOT_LINE = "subdivision_lot_line"
    LEGALIZATION_VIOLATION_CURE = "legalization_violation_cure"


class IntakeInput(BaseModel):
    model_config = ConfigDict(extra="forbid", use_enum_values=True)
    address: str
    work_types: list[WorkType] = Field(min_length=1)
    existing_use: str
    proposed_use: str
    scope_narrative: str
    tricky_components: list[str] = Field(default_factory=list)


class PreflightQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    prompt: str
    why: str
    affects_domains: list[str] = Field(min_length=1)
    required: bool = True


def _question(
    question_id: str, prompt: str, why: str, *domains: str, required: bool = True
) -> PreflightQuestion:
    return PreflightQuestion(
        id=question_id,
        prompt=prompt,
        why=why,
        affects_domains=list(domains),
        required=required,
    )


BASE_QUESTIONS = [
    _question(
        "existing-building-size",
        "What are the known existing gross floor area, story count, cellar/basement condition, and approximate height? State 'unknown' where necessary.",
        "These inputs control alteration classification, allowable-area checks, energy scope, and preliminary zoning calculations.",
        "zoning_land_use",
        "building_code_accessibility",
        "energy",
    ),
    _question(
        "occupancy-program",
        "What occupant, dwelling-unit, bedroom, seat, or staff counts are currently expected?",
        "Program counts can change occupancy, egress, accessibility, parking, septic, and environmental-health requirements.",
        "building_code_accessibility",
        "zoning_land_use",
        "utilities_infrastructure",
    ),
    _question(
        "schedule-phasing",
        "Will the building remain occupied, and is the work phased?",
        "Occupancy during construction and phasing can change alteration, egress, fire-safety, and approval requirements.",
        "building_code_accessibility",
        "approvals_property_records",
    ),
]

WORK_TYPE_QUESTIONS: dict[WorkType, list[PreflightQuestion]] = {
    WorkType.INTERIOR_ALTERATION: [
        _question(
            "interior-scope-percentage",
            "What portions of each floor, building systems, exits, and public/common areas will be altered?",
            "Scope extent controls existing-building, accessibility, energy, and fire-protection triggers.",
            "building_code_accessibility",
            "energy",
        )
    ],
    WorkType.GUT_STRUCTURAL_RENOVATION: [
        _question(
            "structural-work",
            "Which bearing walls, columns, beams, slabs, foundations, or lateral systems are expected to change?",
            "Structural scope controls code classification, special inspections, temporary works, and adjoining-property review.",
            "building_code_accessibility",
            "approvals_property_records",
            "private_constraints",
        ),
        _question(
            "system-replacement",
            "Will HVAC, electrical service, plumbing, envelope, or fire-protection systems be replaced in whole or part?",
            "System replacement changes energy, utility, fire-protection, and commissioning paths.",
            "energy",
            "utilities_infrastructure",
            "building_code_accessibility",
        ),
    ],
    WorkType.ADDITION_ENLARGEMENT: [
        _question(
            "addition-area",
            "What is the approximate addition area by floor and total gross floor area?",
            "Addition size controls zoning bulk, code area, energy compliance, and environmental thresholds.",
            "zoning_land_use",
            "building_code_accessibility",
            "energy",
        ),
        _question(
            "addition-height",
            "What are the proposed story count, roof/eave height, and highest projection?",
            "Height controls zoning envelope, fire access, code height, and preservation review.",
            "zoning_land_use",
            "building_code_accessibility",
            "historic_preservation",
        ),
        _question(
            "addition-location",
            "Where will the addition sit relative to each lot line and the existing building?",
            "Location controls yards, setbacks, lot coverage, fire separation, excavation, and private constraints.",
            "zoning_land_use",
            "building_code_accessibility",
            "private_constraints",
        ),
    ],
    WorkType.NEW_BUILDING: [
        _question(
            "new-building-program",
            "What are the proposed gross area, footprint, stories, height, basement/cellar levels, uses, and unit/occupant counts?",
            "These are the minimum inputs for zoning, allowable-area, occupancy, egress, energy, and parking analysis.",
            "zoning_land_use",
            "building_code_accessibility",
            "energy",
        ),
        _question(
            "new-building-systems",
            "What structural system, construction materials, heating fuel, fire protection, and vertical transportation are contemplated?",
            "System choices affect construction type, height/area, energy, emissions, utility, and special-inspection paths.",
            "building_code_accessibility",
            "energy",
            "utilities_infrastructure",
        ),
    ],
    WorkType.DEMOLITION: [
        _question(
            "demolition-extent",
            "Is demolition full or partial, and which structures or site features will remain?",
            "Demolition extent changes preservation, hazardous-material, structural, utility, and approval requirements.",
            "historic_preservation",
            "environmental_hazards",
            "approvals_property_records",
        )
    ],
    WorkType.CHANGE_OF_USE_OCCUPANCY: [
        _question(
            "change-of-use-occupant-load",
            "Describe the current and proposed occupancy/use groups, occupant loads, hours, and unit counts.",
            "A use or occupancy change can trigger zoning permission, egress, fire protection, accessibility, energy, and parking requirements.",
            "zoning_land_use",
            "building_code_accessibility",
            "energy",
        )
    ],
    WorkType.EXTERIOR_FACADE_ROOF: [
        _question(
            "exterior-components",
            "Which façades, windows, doors, roof areas, terraces, projections, equipment, and materials will change?",
            "Exterior scope controls preservation, zoning projection, lot-line, envelope, energy, and façade-safety requirements.",
            "historic_preservation",
            "zoning_land_use",
            "building_code_accessibility",
            "energy",
        )
    ],
    WorkType.SITE_LANDSCAPE_POOL: [
        _question(
            "site-disturbance",
            "Estimate disturbed area, new impervious area, grading depth, retaining walls, and drainage changes.",
            "Site disturbance controls stormwater, wetlands, slope, tree, zoning, and environmental permits.",
            "environmental_hazards",
            "zoning_land_use",
            "approvals_property_records",
        )
    ],
    WorkType.SUBDIVISION_LOT_LINE: [
        _question(
            "lot-line-action",
            "Describe the proposed subdivision, merger, reapportionment, or lot-line change and intended resulting lots.",
            "Resulting lot geometry controls zoning compliance, access, utilities, private rights, and land-use approvals.",
            "site_identity",
            "zoning_land_use",
            "private_constraints",
        )
    ],
    WorkType.LEGALIZATION_VIOLATION_CURE: [
        _question(
            "legalization-records",
            "What work, occupancy, open permit, violation, complaint, or order must be legalized or cured?",
            "The exact enforcement record determines the filing, evidence, code edition, and agency path.",
            "approvals_property_records",
            "building_code_accessibility",
        )
    ],
}

TRICKY_COMPONENT_QUESTIONS: dict[str, list[PreflightQuestion]] = {
    "pool_spa": [
        _question(
            "pool-type",
            "Is the pool/spa indoor or outdoor, in-ground or above-ground, heated or unheated, and what are its size and equipment location?",
            "Pool type changes setbacks, barriers, energy, drainage, environmental-health, and equipment requirements.",
            "zoning_land_use",
            "building_code_accessibility",
            "energy",
            "environmental_hazards",
        )
    ],
    "tree_removal": [
        _question(
            "tree-count",
            "How many trees may be removed or disturbed, and are any known street, protected, landmark, or specimen trees?",
            "Tree count, location, and status can trigger permits, replacement, environmental, and preservation controls.",
            "environmental_hazards",
            "approvals_property_records",
            "historic_preservation",
        )
    ],
    "excavation_underpinning": [
        _question(
            "excavation-depth",
            "What excavation depth and distance to lot lines, adjacent foundations, utilities, and groundwater are anticipated?",
            "Excavation geometry controls underpinning, monitoring, temporary works, environmental, and adjoining-property obligations.",
            "building_code_accessibility",
            "environmental_hazards",
            "private_constraints",
        )
    ],
    "elevator": [
        _question(
            "elevator-scope",
            "Is the elevator new or altered, and what stops, capacity, machine arrangement, and emergency operation are contemplated?",
            "Elevator scope affects accessibility, egress, fire service, structural, and filing requirements.",
            "building_code_accessibility",
            "approvals_property_records",
        )
    ],
    "generator": [
        _question(
            "generator-scope",
            "State generator fuel, output, location, enclosure, exhaust route, tank size, and emergency loads.",
            "Generator characteristics control zoning, fire, fuel, emissions, noise, and utility requirements.",
            "building_code_accessibility",
            "environmental_hazards",
            "utilities_infrastructure",
        )
    ],
    "solar_battery": [
        _question(
            "solar-battery-scope",
            "State proposed solar capacity, battery chemistry/capacity, mounting locations, and equipment rooms or yards.",
            "Capacity and location control structural, fire, zoning, energy, utility-interconnection, and preservation paths.",
            "energy",
            "building_code_accessibility",
            "utilities_infrastructure",
            "historic_preservation",
        )
    ],
}


def generate_preflight(intake: IntakeInput) -> list[PreflightQuestion]:
    questions = list(BASE_QUESTIONS)
    for raw_work_type in intake.work_types:
        work_type = WorkType(raw_work_type)
        questions.extend(WORK_TYPE_QUESTIONS[work_type])
    for component in intake.tricky_components:
        questions.extend(TRICKY_COMPONENT_QUESTIONS.get(component, []))
    unique: dict[str, PreflightQuestion] = {}
    for question in questions:
        unique.setdefault(question.id, question)
    return list(unique.values())
