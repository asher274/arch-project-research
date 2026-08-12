from __future__ import annotations

import httpx

from arch_project_research.baseline import BaselineCollector


def test_baseline_falls_back_to_official_parcel_address_lookup() -> None:
    census = {
        "result": {
            "addressMatches": [
                {
                    "matchedAddress": "30 W BROAD ST, STAMFORD, CT, 06902",
                    "coordinates": {"x": -73.54663, "y": 41.05564},
                    "geographies": {
                        "States": [{"STATE": "09", "NAME": "Connecticut"}],
                        "Counties": [
                            {
                                "GEOID": "09190",
                                "NAME": "Western Connecticut Planning Region",
                            }
                        ],
                        "Incorporated Places": [{"NAME": "Stamford city"}],
                    },
                }
            ]
        }
    }

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "geocoding.geo.census.gov":
            return httpx.Response(200, json=census)
        if request.url.host == "epqs.nationalmap.gov":
            return httpx.Response(200, json={"value": 25.0})
        if request.url.host == "hazards.fema.gov":
            return httpx.Response(200, json={"features": []})
        if request.url.host == "services3.arcgis.com":
            if "geometry" in request.url.params:
                return httpx.Response(200, json={"features": []})
            assert "Location_1 LIKE '30%W%BROAD%'" in request.url.params["where"]
            assert "Town_Name='Stamford'" in request.url.params["where"]
            return httpx.Response(
                200,
                json={
                    "features": [
                        {
                            "attributes": {
                                "Location_1": "307 WEST BROAD STREET",
                                "Town_Name": "Stamford",
                                "Link": "WRONG",
                            }
                        },
                        {
                            "attributes": {
                                "Location_1": "30 WEST BROAD STREET",
                                "Town_Name": "Stamford",
                                "Link": "S 001 9322",
                            }
                        },
                    ]
                },
            )
        raise AssertionError(f"unexpected request: {request.url}")

    result = BaselineCollector(client=httpx.Client(transport=httpx.MockTransport(handler))).collect(
        "30 West Broad Street, Stamford, CT 06902"
    )

    assert result.region.region_id == "fairfield"
    assert result.parcel_attributes["Link"] == "S 001 9322"


def test_parcel_fallback_refuses_candidates_with_a_different_house_number() -> None:
    census = {
        "result": {
            "addressMatches": [
                {
                    "matchedAddress": "30 W BROAD ST, STAMFORD, CT, 06902",
                    "coordinates": {"x": -73.54663, "y": 41.05564},
                    "geographies": {
                        "States": [{"STATE": "09", "NAME": "Connecticut"}],
                        "Counties": [
                            {
                                "GEOID": "09190",
                                "NAME": "Western Connecticut Planning Region",
                            }
                        ],
                        "Incorporated Places": [{"NAME": "Stamford city"}],
                    },
                }
            ]
        }
    }

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "geocoding.geo.census.gov":
            return httpx.Response(200, json=census)
        if request.url.host == "epqs.nationalmap.gov":
            return httpx.Response(200, json={"value": 25.0})
        if request.url.host == "hazards.fema.gov":
            return httpx.Response(200, json={"features": []})
        if request.url.host == "services3.arcgis.com":
            if "geometry" in request.url.params:
                return httpx.Response(200, json={"features": []})
            return httpx.Response(
                200,
                json={
                    "features": [
                        {
                            "attributes": {
                                "Location_1": "307 WEST BROAD STREET",
                                "Town_Name": "Stamford",
                                "Link": "WRONG",
                            }
                        }
                    ]
                },
            )
        raise AssertionError(f"unexpected request: {request.url}")

    result = BaselineCollector(client=httpx.Client(transport=httpx.MockTransport(handler))).collect(
        "30 West Broad Street, Stamford, CT 06902"
    )

    assert result.parcel_attributes == {}
