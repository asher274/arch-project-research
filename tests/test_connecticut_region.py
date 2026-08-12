from __future__ import annotations

from arch_project_research.discovery import GeocodeResult, resolve_supported_region


def test_former_fairfield_county_municipality_maps_from_planning_region() -> None:
    geocode = GeocodeResult(
        input_address="888 Washington Boulevard, Stamford, CT 06901",
        normalized="888 WASHINGTON BLVD, STAMFORD, CT, 06901",
        latitude=41.05166,
        longitude=-73.54243,
        county_geoid="09190",
        county_name="Western Connecticut Planning Region",
        state_fips="09",
        state_name="Connecticut",
        incorporated_place="Stamford city",
        county_subdivision="Stamford town",
        raw={},
    )

    region = resolve_supported_region(geocode)

    assert region.supported is True
    assert region.region_id == "fairfield"
    assert [item.name for item in region.jurisdictions] == [
        "Stamford",
        "Fairfield County (historical region)",
        "Connecticut",
        "United States",
    ]
    assert region.municipality_requires_audit is False
