from __future__ import annotations

import httpx

from arch_project_research.discovery import CensusGeocoder, resolve_supported_region


def test_census_geocoder_resolves_nyc_and_jurisdiction_stack() -> None:
    payload = {
        "result": {
            "addressMatches": [
                {
                    "matchedAddress": "350 5TH AVE, NEW YORK, NY, 10118",
                    "coordinates": {"x": -73.98566, "y": 40.74844},
                    "geographies": {
                        "States": [{"STATE": "36", "NAME": "New York"}],
                        "Counties": [{"GEOID": "36061", "NAME": "New York County"}],
                        "Incorporated Places": [{"NAME": "New York city"}],
                    },
                }
            ]
        }
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "geocoding.geo.census.gov"
        return httpx.Response(200, json=payload)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    result = CensusGeocoder(client=client).geocode("350 Fifth Avenue, New York, NY")
    region = resolve_supported_region(result)

    assert result.normalized == "350 5TH AVE, NEW YORK, NY, 10118"
    assert result.county_geoid == "36061"
    assert region.region_id == "nyc"
    assert region.supported is True
    assert [item.name for item in region.jurisdictions] == [
        "New York City",
        "New York County",
        "New York",
        "United States",
    ]
