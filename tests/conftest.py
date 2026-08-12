from __future__ import annotations

from copy import deepcopy

import pytest


@pytest.fixture
def complete_packet() -> dict:
    matrix_domains = [
        "site_identity",
        "existing_conditions",
        "zoning_land_use",
        "building_code_accessibility",
        "energy",
        "historic_preservation",
        "environmental_hazards",
        "utilities_infrastructure",
        "approvals_property_records",
        "site_design_intelligence",
        "execution_plan",
        "private_constraints",
        "planning_change_context",
    ]
    findings = [
        {
            "id": "parcel-area",
            "domain": "site_identity",
            "title": "Mapped lot area",
            "state": "Derived",
            "summary": "The fixture lot area is derived from MapPLUTO geometry.",
            "citations": ["nyc-pluto"],
            "derivation": {
                "method": "Read the published lot-area attribute.",
                "formula": "lot_area = published_lot_area",
                "input_source_ids": ["nyc-pluto"],
                "assumptions": ["Public fixture only; not a survey."],
                "limits": ["Confirm against a current survey."],
            },
            "critical": False,
        },
        {
            "id": "zoning-source",
            "domain": "zoning_land_use",
            "title": "Controlling zoning source",
            "state": "Verified",
            "summary": "The zoning analysis cites the current official resolution.",
            "citations": ["nyc-zr"],
            "critical": True,
        },
    ]
    findings.extend(
        {
            "id": f"{domain}-finding",
            "domain": domain,
            "title": domain.replace("_", " ").title(),
            "state": "Verified",
            "summary": f"The public fixture explicitly covers {domain.replace('_', ' ')}.",
            "citations": ["nyc-zr"],
            "critical": domain == "building_code_accessibility",
        }
        for domain in matrix_domains
        if domain not in {"site_identity", "zoning_land_use"}
    )
    return {
        "project": {
            "address": {
                "input": "350 Fifth Avenue, New York, NY",
                "normalized": "350 5th Ave, New York, NY 10118",
                "latitude": 40.74844,
                "longitude": -73.98566,
            },
            "work_types": ["interior_alteration"],
            "existing_use": "office and observation",
            "proposed_use": "office and observation",
            "scope_narrative": "Public golden fixture for a research-system test.",
            "tricky_components": ["historic_materials"],
        },
        "jurisdictions": [
            {"level": "municipal", "name": "New York City", "authority": "NYC"},
            {"level": "county", "name": "New York County", "authority": "New York"},
            {"level": "state", "name": "New York", "authority": "NY"},
            {"level": "federal", "name": "United States", "authority": "US"},
        ],
        "jurisdiction_audit": {
            "passed": True,
            "checked_levels": ["municipal", "county", "state", "federal"],
            "unresolved": [],
        },
        "sources": [
            {
                "id": "nyc-pluto",
                "title": "MapPLUTO",
                "publisher": "NYC Department of City Planning",
                "authority": "primary",
                "url": "https://data.cityofnewyork.us/City-Government/Primary-Land-Use-Tax-Lot-Output-Map-PLUTO-/64uk-42ks",
                "retrieved_at": "2026-08-11T12:00:00Z",
                "locator": "BBL fixture",
                "stable": True,
                "controlling": True,
                "reachable": True,
                "excerpt": "Published lot area: 91,351 square feet.",
            },
            {
                "id": "nyc-zr",
                "title": "NYC Zoning Resolution",
                "publisher": "NYC Department of City Planning",
                "authority": "primary",
                "url": "https://zr.planning.nyc.gov/",
                "retrieved_at": "2026-08-11T12:00:00Z",
                "locator": "fixture section",
                "stable": True,
                "controlling": True,
                "reachable": True,
                "excerpt": "Fixture controlling zoning excerpt.",
            },
        ],
        "findings": findings,
        "completeness": [
            {
                "domain": domain,
                "status": "applicable",
                "finding_ids": [
                    "parcel-area"
                    if domain == "site_identity"
                    else "zoning-source"
                    if domain == "zoning_land_use"
                    else f"{domain}-finding"
                ],
                "rationale": "Covered by the golden fixture.",
                "critical": domain
                in {"site_identity", "zoning_land_use", "building_code_accessibility"},
            }
            for domain in matrix_domains
        ],
        "maps": [
            {
                "id": f"map-{kind}",
                "kind": kind,
                "title": kind.replace("_", " ").title(),
                "source_ids": ["nyc-pluto"],
                "retrieved_at": "2026-08-11T12:00:00Z",
                "required": True,
                "provenance": "Golden PNG fixture generated from cited public data.",
                "embedded_data_uri": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
            }
            for kind in [
                "regional_locator",
                "parcel_context",
                "current_aerial",
                "zoning_overlays",
                "topography",
                "streets_transit",
            ]
        ],
        "risks": [{"rank": 1, "title": "Verify all public fixture facts", "severity": "high"}],
        "actions": [
            {"rank": rank, "action": f"Golden next action {rank}", "owner_type": "architect"}
            for rank in range(1, 11)
        ],
    }


@pytest.fixture
def incomplete_packet(complete_packet: dict) -> dict:
    packet = deepcopy(complete_packet)
    packet["jurisdiction_audit"] = {
        "passed": False,
        "checked_levels": ["state", "federal"],
        "unresolved": ["municipal jurisdiction"],
    }
    return packet
