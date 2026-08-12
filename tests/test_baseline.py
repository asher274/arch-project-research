from __future__ import annotations

import httpx
import pytest

from arch_project_research.baseline import BaselineCollector


@pytest.mark.parametrize("fema_status", [200, 503])
def test_baseline_collector_combines_current_public_records(fema_status: int) -> None:
    census = {
        "result": {
            "addressMatches": [
                {
                    "matchedAddress": "350 5TH AVE, NEW YORK, NY, 10118",
                    "coordinates": {"x": -73.985077152891, "y": 40.747848600317},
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
        host = request.url.host
        path = request.url.path
        if host == "geocoding.geo.census.gov":
            return httpx.Response(200, json=census)
        if host == "geosearch.planninglabs.nyc":
            return httpx.Response(
                200,
                json={
                    "features": [
                        {
                            "geometry": {"coordinates": [-73.985656, 40.748441]},
                            "properties": {
                                "label": "350 FIFTH AVENUE, New York, NY, USA",
                                "addendum": {"pad": {"bbl": "1008350041", "bin": "1015862"}},
                            },
                        }
                    ]
                },
            )
        if host == "epqs.nationalmap.gov":
            return httpx.Response(200, json={"value": 46.2, "units": "Feet"})
        if host == "hazards.fema.gov":
            if fema_status != 200:
                return httpx.Response(fema_status)
            return httpx.Response(
                200,
                json={"features": [{"attributes": {"FLD_ZONE": "X", "SFHA_TF": "F"}}]},
            )
        if host == "services6.arcgis.com":
            return httpx.Response(
                200,
                json={
                    "features": [
                        {
                            "attributes": {
                                "PARCEL_ADDR": "338 5 AVENUE",
                                "SBL": "1008350041",
                                "SQ_FT": 91351,
                            }
                        }
                    ]
                },
            )
        if host == "data.cityofnewyork.us" and path.endswith("64uk-42ks.json"):
            return httpx.Response(
                200,
                json=[
                    {
                        "address": "338 5 AVENUE",
                        "bbl": "1008350041.00000000",
                        "zonedist1": "C5-3",
                        "lotarea": "91351",
                    }
                ],
            )
        raise AssertionError(f"unexpected request: {request.url}")

    client = httpx.Client(transport=httpx.MockTransport(handler))
    result = BaselineCollector(client=client).collect("350 Fifth Avenue, New York, NY")

    assert result.region.region_id == "nyc"
    assert result.elevation_feet == 46.2
    if fema_status == 200:
        assert result.flood_attributes["FLD_ZONE"] == "X"
    else:
        assert result.flood_attributes == {}
    assert result.parcel_attributes["SBL"] == "1008350041"
    assert result.local_attributes["zonedist1"] == "C5-3"
    assert {source.id for source in result.sources} == {
        "us-census-geocoder",
        "nyc-geosearch",
        "usgs-elevation",
        "fema-nfhl",
        "nys-tax-parcels",
        "nyc-mappluto",
    }
    fema_source = next(source for source in result.sources if source.id == "fema-nfhl")
    assert fema_source.reachable is (fema_status == 200)
    if fema_status != 200:
        assert "FEMA" in (fema_source.acquisition_request or "")
