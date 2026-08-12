from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from .models import Jurisdiction

CENSUS_GEOCODER_URL = "https://geocoding.geo.census.gov/geocoder/geographies/onelineaddress"

SUPPORTED_COUNTIES: dict[str, tuple[str, str]] = {
    "36005": ("nyc", "Bronx County"),
    "36047": ("nyc", "Kings County"),
    "36061": ("nyc", "New York County"),
    "36081": ("nyc", "Queens County"),
    "36085": ("nyc", "Richmond County"),
    "36119": ("westchester", "Westchester County"),
    "36059": ("nassau", "Nassau County"),
    "36103": ("suffolk", "Suffolk County"),
    "09001": ("fairfield", "Fairfield County"),
}

FAIRFIELD_MUNICIPALITIES = {
    "Bethel",
    "Bridgeport",
    "Brookfield",
    "Danbury",
    "Darien",
    "Easton",
    "Fairfield",
    "Greenwich",
    "Monroe",
    "New Canaan",
    "New Fairfield",
    "Newtown",
    "Norwalk",
    "Redding",
    "Ridgefield",
    "Shelton",
    "Sherman",
    "Stamford",
    "Stratford",
    "Trumbull",
    "Weston",
    "Westport",
    "Wilton",
}


@dataclass(frozen=True)
class GeocodeResult:
    input_address: str
    normalized: str
    latitude: float
    longitude: float
    county_geoid: str
    county_name: str
    state_fips: str
    state_name: str
    incorporated_place: str | None
    county_subdivision: str | None
    raw: dict[str, Any]


@dataclass(frozen=True)
class RegionResolution:
    region_id: str
    supported: bool
    jurisdictions: list[Jurisdiction]
    municipality_requires_audit: bool


class CensusGeocoder:
    def __init__(self, client: httpx.Client | None = None, timeout: float = 30.0) -> None:
        self.client = client or httpx.Client(timeout=timeout, follow_redirects=True)

    def geocode(self, address: str) -> GeocodeResult:
        response = self.client.get(
            CENSUS_GEOCODER_URL,
            params={
                "address": address,
                "benchmark": "Public_AR_Current",
                "vintage": "Current_Current",
                "format": "json",
            },
        )
        response.raise_for_status()
        payload = response.json()
        matches = payload.get("result", {}).get("addressMatches", [])
        if not matches:
            raise ValueError(f"Census geocoder found no match for: {address}")
        match = matches[0]
        geographies = match.get("geographies", {})
        county = _first_geography(geographies, "Counties")
        state = _first_geography(geographies, "States")
        place = _optional_geography_name(geographies, "Incorporated Places")
        subdivision = _optional_geography_name(geographies, "County Subdivisions")
        coordinates = match["coordinates"]
        return GeocodeResult(
            input_address=address,
            normalized=match["matchedAddress"],
            latitude=float(coordinates["y"]),
            longitude=float(coordinates["x"]),
            county_geoid=str(county.get("GEOID") or f"{state['STATE']}{county['COUNTY']}"),
            county_name=str(county["NAME"]),
            state_fips=str(state["STATE"]),
            state_name=str(state["NAME"]),
            incorporated_place=place,
            county_subdivision=subdivision,
            raw=match,
        )


def _first_geography(geographies: dict[str, Any], key: str) -> dict[str, Any]:
    values = geographies.get(key, [])
    if not values:
        raise ValueError(f"Census response omitted required geography: {key}")
    return dict(values[0])


def _optional_geography_name(geographies: dict[str, Any], key: str) -> str | None:
    values = geographies.get(key, [])
    return str(values[0]["NAME"]) if values else None


def _clean_place(name: str) -> str:
    for suffix in (" city", " village", " town", " borough", " CDP"):
        if name.lower().endswith(suffix.lower()):
            return name[: -len(suffix)]
    return name


def resolve_supported_region(result: GeocodeResult) -> RegionResolution:
    raw_place = result.incorporated_place or result.county_subdivision
    municipal_name = _clean_place(raw_place) if raw_place else "Unresolved municipality"
    region: tuple[str, str] | None
    if result.state_fips == "09" and municipal_name in FAIRFIELD_MUNICIPALITIES:
        region = ("fairfield", "Fairfield County (historical region)")
    else:
        region = SUPPORTED_COUNTIES.get(result.county_geoid)
    if region is None:
        return RegionResolution(
            region_id="unsupported",
            supported=False,
            jurisdictions=[
                Jurisdiction(level="county", name=result.county_name, authority=result.state_name),
                Jurisdiction(level="state", name=result.state_name, authority=result.state_fips),
                Jurisdiction(level="federal", name="United States", authority="US"),
            ],
            municipality_requires_audit=True,
        )

    region_id, county_name = region
    if region_id == "nyc":
        municipal = Jurisdiction(level="municipal", name="New York City", authority="NYC")
        municipality_requires_audit = False
    else:
        municipal = Jurisdiction(
            level="municipal", name=municipal_name, authority=result.state_name
        )
        municipality_requires_audit = raw_place is None

    return RegionResolution(
        region_id=region_id,
        supported=True,
        jurisdictions=[
            municipal,
            Jurisdiction(level="county", name=county_name, authority=result.state_name),
            Jurisdiction(level="state", name=result.state_name, authority=result.state_fips),
            Jurisdiction(level="federal", name="United States", authority="US"),
        ],
        municipality_requires_audit=municipality_requires_audit,
    )
