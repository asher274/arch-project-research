from __future__ import annotations

import os

import pytest

from arch_project_research.baseline import BaselineCollector
from arch_project_research.discovery import CensusGeocoder, resolve_supported_region


@pytest.mark.live
@pytest.mark.skipif(os.getenv("APR_RUN_LIVE") != "1", reason="set APR_RUN_LIVE=1")
def test_live_baseline_for_public_nyc_landmark() -> None:
    result = BaselineCollector().collect("350 Fifth Avenue, New York, NY 10118")

    assert result.region.region_id == "nyc"
    assert result.geocode.county_geoid == "36061"
    assert result.parcel_attributes
    assert result.local_attributes
    assert result.flood_attributes
    assert result.elevation_feet is not None


@pytest.mark.live
@pytest.mark.skipif(os.getenv("APR_RUN_LIVE") != "1", reason="set APR_RUN_LIVE=1")
@pytest.mark.parametrize(
    ("address", "expected_region"),
    [
        ("148 Martine Avenue, White Plains, NY 10601", "westchester"),
        ("1550 Franklin Avenue, Mineola, NY 11501", "nassau"),
        ("300 Center Drive, Riverhead, NY 11901", "suffolk"),
        ("30 West Broad Street, Stamford, CT 06902", "fairfield"),
    ],
)
def test_live_launch_region_discovery(address: str, expected_region: str) -> None:
    resolution = resolve_supported_region(CensusGeocoder().geocode(address))

    assert resolution.supported is True
    assert resolution.region_id == expected_region
    assert resolution.jurisdictions[0].name != "Unresolved municipality"


@pytest.mark.live
@pytest.mark.skipif(os.getenv("APR_RUN_LIVE") != "1", reason="set APR_RUN_LIVE=1")
@pytest.mark.parametrize(
    ("address", "expected_region", "address_field"),
    [
        ("148 Martine Avenue, White Plains, NY 10601", "westchester", "PARCEL_ADDR"),
        ("30 West Broad Street, Stamford, CT 06902", "fairfield", "Location_1"),
    ],
)
def test_live_official_suburban_parcel_lookup(
    address: str, expected_region: str, address_field: str
) -> None:
    result = BaselineCollector().collect(address)

    assert result.region.region_id == expected_region
    assert result.parcel_attributes[address_field]
