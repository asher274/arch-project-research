from __future__ import annotations

from copy import deepcopy

import pytest

from arch_project_research.audit import audit_report
from arch_project_research.core import assemble_report


@pytest.mark.parametrize(
    ("address", "source_id", "source_title", "source_url", "jurisdictions"),
    [
        (
            "148 Martine Avenue, White Plains, NY 10601",
            "westchester-gis",
            "Westchester County GIS",
            "https://giswww.westchestergov.com/",
            [
                {"level": "municipal", "name": "White Plains", "authority": "New York"},
                {"level": "county", "name": "Westchester County", "authority": "New York"},
                {"level": "state", "name": "New York", "authority": "NY"},
                {"level": "federal", "name": "United States", "authority": "US"},
            ],
        ),
        (
            "1550 Franklin Avenue, Mineola, NY 11501",
            "nassau-assessment-gis",
            "Nassau County Land Record Viewer",
            "https://lrv.nassaucountyny.gov/",
            [
                {"level": "municipal", "name": "Mineola", "authority": "New York"},
                {"level": "county", "name": "Nassau County", "authority": "New York"},
                {"level": "state", "name": "New York", "authority": "NY"},
                {"level": "federal", "name": "United States", "authority": "US"},
            ],
        ),
        (
            "227 West Main Street, Riverhead, NY 11901",
            "suffolk-tax-parcel-gis",
            "Suffolk County Tax Parcel Polygon Service",
            "https://gis.suffolkcountyny.gov/server/rest/services/LocalGovernmentSQLData/TaxParcelPolygon/FeatureServer/0",
            [
                {"level": "municipal", "name": "Riverhead", "authority": "New York"},
                {"level": "county", "name": "Suffolk County", "authority": "New York"},
                {"level": "state", "name": "New York", "authority": "NY"},
                {"level": "federal", "name": "United States", "authority": "US"},
            ],
        ),
        (
            "888 Washington Boulevard, Stamford, CT 06901",
            "ct-state-parcels",
            "Connecticut CAMA and Parcel Layer",
            "https://portal.ct.gov/gis",
            [
                {"level": "municipal", "name": "Stamford", "authority": "Connecticut"},
                {
                    "level": "county",
                    "name": "Fairfield County (historical region)",
                    "authority": "Connecticut",
                },
                {"level": "state", "name": "Connecticut", "authority": "CT"},
                {"level": "federal", "name": "United States", "authority": "US"},
            ],
        ),
    ],
)
def test_regional_public_golden_packets_pass_the_canonical_gate(
    complete_packet: dict,
    address: str,
    source_id: str,
    source_title: str,
    source_url: str,
    jurisdictions: list[dict[str, str]],
) -> None:
    packet = deepcopy(complete_packet)
    packet["project"]["address"] = {"input": address, "normalized": address}
    packet["jurisdictions"] = jurisdictions
    packet["sources"] = [
        {
            "id": source_id,
            "title": source_title,
            "publisher": source_title.split(" GIS")[0],
            "authority": "primary",
            "url": source_url,
            "retrieved_at": "2026-08-11T12:00:00Z",
            "locator": "Public non-client golden record",
            "stable": True,
            "controlling": True,
            "reachable": True,
            "excerpt": "Golden record excerpt used to verify the portable contract.",
        }
    ]
    for finding in packet["findings"]:
        finding["citations"] = [source_id]
        if finding.get("derivation"):
            finding["derivation"]["input_source_ids"] = [source_id]
    for map_plate in packet["maps"]:
        map_plate["source_ids"] = [source_id]

    report = assemble_report(packet)
    audit = audit_report(report)

    assert report.project.address.normalized == address
    assert report.jurisdictions == [
        type(report.jurisdictions[0]).model_validate(item) for item in jurisdictions
    ]
    assert audit.passed is True
