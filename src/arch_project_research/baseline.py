from __future__ import annotations

import re
from dataclasses import replace
from datetime import UTC, datetime
from difflib import SequenceMatcher
from typing import Any

import httpx
from pydantic import BaseModel, ConfigDict

from .discovery import CensusGeocoder, GeocodeResult, RegionResolution, resolve_supported_region

USGS_ELEVATION_URL = "https://epqs.nationalmap.gov/v1/json"
FEMA_FLOOD_QUERY_URL = (
    "https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer/28/query"
)
NYS_PARCEL_QUERY_URL = (
    "https://services6.arcgis.com/EbVsqZ18sv1kVJ3k/arcgis/rest/services/"
    "NYS_Tax_Parcels_Public/FeatureServer/1/query"
)
CT_PARCEL_QUERY_URL = (
    "https://services3.arcgis.com/3FL1kr7L4LvwA2Kb/arcgis/rest/services/"
    "Connecticut_CAMA_and_Parcel_Layer/FeatureServer/0/query"
)
SUFFOLK_PARCEL_QUERY_URL = (
    "https://gis.suffolkcountyny.gov/server/rest/services/LocalGovernmentSQLData/"
    "TaxParcelPolygon/FeatureServer/0/query"
)
NYC_MAPPLUTO_URL = "https://data.cityofnewyork.us/resource/64uk-42ks.json"
NYC_GEOSEARCH_URL = "https://geosearch.planninglabs.nyc/v2/search"


class BaselineSource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    url: str
    retrieved_at: datetime
    reachable: bool = True
    error: str | None = None
    acquisition_request: str | None = None


class BaselineResult(BaseModel):
    model_config = ConfigDict(extra="forbid", arbitrary_types_allowed=True)
    geocode: GeocodeResult
    region: RegionResolution
    elevation_feet: float | None
    flood_attributes: dict[str, Any]
    parcel_attributes: dict[str, Any]
    local_attributes: dict[str, Any]
    sources: list[BaselineSource]


class BaselineCollector:
    """Collect reproducible baseline facts before the host agent begins deep research."""

    def __init__(self, client: httpx.Client | None = None, timeout: float = 30.0) -> None:
        self._owned_client = client is None
        self.client = client or httpx.Client(
            timeout=timeout,
            follow_redirects=True,
            headers={
                "User-Agent": (
                    "arch-project-research/0.1 (+https://github.com/asher274/arch-project-research)"
                )
            },
        )

    def collect(self, address: str) -> BaselineResult:
        timestamp = datetime.now(UTC)
        census_geocode = CensusGeocoder(client=self.client).geocode(address)
        region = resolve_supported_region(census_geocode)
        if not region.supported:
            raise ValueError(f"address is outside the launch region: {census_geocode.county_name}")

        sources = [
            BaselineSource(
                id="us-census-geocoder",
                url="https://geocoding.geo.census.gov/geocoder/",
                retrieved_at=timestamp,
            )
        ]
        geocode = census_geocode
        nyc_bbl: str | None = None
        if region.region_id == "nyc":
            try:
                geosearch = self._get_json(NYC_GEOSEARCH_URL, params={"text": address, "size": 5})
                features = geosearch.get("features", []) if isinstance(geosearch, dict) else []
                if features:
                    feature = features[0]
                    longitude, latitude = feature["geometry"]["coordinates"]
                    geocode = replace(
                        census_geocode,
                        longitude=float(longitude),
                        latitude=float(latitude),
                    )
                    nyc_bbl = (
                        feature.get("properties", {}).get("addendum", {}).get("pad", {}).get("bbl")
                    )
                sources.append(
                    BaselineSource(
                        id="nyc-geosearch", url=NYC_GEOSEARCH_URL, retrieved_at=timestamp
                    )
                )
            except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
                sources.append(
                    BaselineSource(
                        id="nyc-geosearch",
                        url=NYC_GEOSEARCH_URL,
                        retrieved_at=timestamp,
                        reachable=False,
                        error=f"{type(exc).__name__}: {exc}",
                        acquisition_request=(
                            "Open NYC Planning GeoSearch, search the normalized address, and "
                            "capture the official PAD BBL, BIN, coordinates, and parcel marker."
                        ),
                    )
                )

        try:
            elevation_payload = self._get_json(
                USGS_ELEVATION_URL,
                params={
                    "x": geocode.longitude,
                    "y": geocode.latitude,
                    "units": "Feet",
                    "wkid": 4326,
                    "includeDate": "false",
                },
            )
            raw_elevation = elevation_payload.get("value")
            elevation = float(raw_elevation) if raw_elevation not in {None, -1000000} else None
            sources.append(
                BaselineSource(id="usgs-elevation", url=USGS_ELEVATION_URL, retrieved_at=timestamp)
            )
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            elevation = None
            sources.append(
                BaselineSource(
                    id="usgs-elevation",
                    url=USGS_ELEVATION_URL,
                    retrieved_at=timestamp,
                    reachable=False,
                    error=f"{type(exc).__name__}: {exc}",
                    acquisition_request=(
                        "Request the current USGS EPQS point elevation in feet for "
                        f"{geocode.latitude}, {geocode.longitude}, including retrieval date."
                    ),
                )
            )

        try:
            flood_payload = self._arcgis_point_query(
                FEMA_FLOOD_QUERY_URL,
                geocode,
                out_fields="FLD_ZONE,ZONE_SUBTY,SFHA_TF,STATIC_BFE",
            )
            flood_attributes = _first_feature_attributes(flood_payload)
            sources.append(
                BaselineSource(id="fema-nfhl", url=FEMA_FLOOD_QUERY_URL, retrieved_at=timestamp)
            )
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            flood_attributes = {}
            sources.append(
                BaselineSource(
                    id="fema-nfhl",
                    url=FEMA_FLOOD_QUERY_URL,
                    retrieved_at=timestamp,
                    reachable=False,
                    error=f"{type(exc).__name__}: {exc}",
                    acquisition_request=(
                        "Open the FEMA National Flood Hazard Layer and retrieve the current "
                        "FLD_ZONE, ZONE_SUBTY, SFHA_TF, and STATIC_BFE attributes for "
                        f"{geocode.latitude}, {geocode.longitude}."
                    ),
                )
            )

        if region.region_id == "fairfield":
            parcel_url = CT_PARCEL_QUERY_URL
            parcel_source_id = "ct-state-parcels"
            parcel_address_field = "Location_1"
            parcel_municipality_field = "Town_Name"
        elif region.region_id == "suffolk":
            parcel_url = SUFFOLK_PARCEL_QUERY_URL
            parcel_source_id = "suffolk-tax-parcel-gis"
            parcel_address_field = "FULLADDRESS"
            parcel_municipality_field = "MUNICIPALITY"
        else:
            parcel_url = NYS_PARCEL_QUERY_URL
            parcel_source_id = "nys-tax-parcels"
            parcel_address_field = "PARCEL_ADDR"
            parcel_municipality_field = "MUNI_NAME"
        parcel_attributes: dict[str, Any] = {}
        parcel_errors: list[str] = []
        try:
            parcel_payload = self._arcgis_point_query(parcel_url, geocode, out_fields="*")
            parcel_attributes = _first_feature_attributes(parcel_payload)
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            parcel_errors.append(f"point query: {type(exc).__name__}: {exc}")
        if not parcel_attributes:
            try:
                parcel_payload = self._arcgis_address_query(
                    parcel_url,
                    geocode,
                    municipality=region.jurisdictions[0].name,
                    address_field=parcel_address_field,
                    municipality_field=parcel_municipality_field,
                )
                parcel_attributes = _best_feature_attributes(
                    parcel_payload,
                    target_address=geocode.normalized,
                    address_field=parcel_address_field,
                )
            except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
                parcel_errors.append(f"address query: {type(exc).__name__}: {exc}")
        if parcel_errors and not parcel_attributes:
            sources.append(
                BaselineSource(
                    id=parcel_source_id,
                    url=parcel_url,
                    retrieved_at=timestamp,
                    reachable=False,
                    error="; ".join(parcel_errors),
                    acquisition_request=(
                        f"Open the official {parcel_source_id} viewer and retrieve the current "
                        f"parcel record for {geocode.normalized}; confirm parcel identifier, "
                        "municipality, address match, lot geometry, and record date."
                    ),
                )
            )
        else:
            sources.append(
                BaselineSource(id=parcel_source_id, url=parcel_url, retrieved_at=timestamp)
            )

        local_attributes: dict[str, Any] = {}
        if region.region_id == "nyc":
            if nyc_bbl:
                where = f"bbl={int(nyc_bbl)}"
            else:
                delta = 0.001
                where = (
                    f"latitude between '{geocode.latitude - delta:.7f}' and "
                    f"'{geocode.latitude + delta:.7f}' AND longitude between "
                    f"'{geocode.longitude - delta:.7f}' and "
                    f"'{geocode.longitude + delta:.7f}'"
                )
            try:
                rows = self._get_json(NYC_MAPPLUTO_URL, params={"$limit": 20, "$where": where})
                if rows:
                    local_attributes = min(
                        rows,
                        key=lambda row: (
                            (float(row.get("latitude", geocode.latitude)) - geocode.latitude) ** 2
                            + (float(row.get("longitude", geocode.longitude)) - geocode.longitude)
                            ** 2
                        ),
                    )
                sources.append(
                    BaselineSource(id="nyc-mappluto", url=NYC_MAPPLUTO_URL, retrieved_at=timestamp)
                )
            except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
                sources.append(
                    BaselineSource(
                        id="nyc-mappluto",
                        url=NYC_MAPPLUTO_URL,
                        retrieved_at=timestamp,
                        reachable=False,
                        error=f"{type(exc).__name__}: {exc}",
                        acquisition_request=(
                            "Retrieve the current NYC MapPLUTO record for "
                            f"{geocode.normalized}; confirm BBL, zoning districts, lot area, "
                            "building dimensions, and data release date."
                        ),
                    )
                )

        return BaselineResult(
            geocode=geocode,
            region=region,
            elevation_feet=elevation,
            flood_attributes=flood_attributes,
            parcel_attributes=parcel_attributes,
            local_attributes=local_attributes,
            sources=sources,
        )

    def _get_json(self, url: str, params: dict[str, Any]) -> Any:
        response = self.client.get(url, params=params)
        response.raise_for_status()
        payload = response.json()
        if isinstance(payload, dict) and payload.get("error"):
            raise ValueError(f"public source returned an error: {payload['error']}")
        return payload

    def _arcgis_point_query(
        self, url: str, geocode: GeocodeResult, *, out_fields: str
    ) -> dict[str, Any]:
        payload = self._get_json(
            url,
            params={
                "geometry": f"{geocode.longitude},{geocode.latitude}",
                "geometryType": "esriGeometryPoint",
                "inSR": 4326,
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": out_fields,
                "returnGeometry": "false",
                "f": "json",
            },
        )
        if not isinstance(payload, dict):
            raise ValueError("ArcGIS source returned a non-object response")
        return payload

    def _arcgis_address_query(
        self,
        url: str,
        geocode: GeocodeResult,
        *,
        municipality: str,
        address_field: str,
        municipality_field: str,
    ) -> dict[str, Any]:
        address_prefix = _address_prefix(geocode.normalized).replace("'", "''")
        safe_municipality = municipality.replace("'", "''")
        where = (
            f"{address_field} LIKE '{address_prefix}' "
            f"AND {municipality_field}='{safe_municipality}'"
        )
        payload = self._get_json(
            url,
            params={
                "where": where,
                "outFields": "*",
                "returnGeometry": "false",
                "resultRecordCount": 20,
                "f": "json",
            },
        )
        if not isinstance(payload, dict):
            raise ValueError("ArcGIS source returned a non-object response")
        return payload

    def close(self) -> None:
        if self._owned_client:
            self.client.close()


def _first_feature_attributes(payload: dict[str, Any]) -> dict[str, Any]:
    features = payload.get("features", [])
    if not features:
        return {}
    return dict(features[0].get("attributes", {}))


def _best_feature_attributes(
    payload: dict[str, Any], *, target_address: str, address_field: str
) -> dict[str, Any]:
    features = payload.get("features", [])
    if not features:
        return {}
    target = _normalized_street(target_address)
    target_number = target.split(" ", 1)[0]

    def score(feature: dict[str, Any]) -> tuple[int, float]:
        attributes = feature.get("attributes", {})
        candidate = _normalized_street(str(attributes.get(address_field, "")))
        candidate_number = candidate.split(" ", 1)[0]
        number_match = 1 if candidate_number == target_number else 0
        return number_match, SequenceMatcher(None, target, candidate).ratio()

    exact_number_features = [
        feature
        for feature in features
        if _normalized_street(str(feature.get("attributes", {}).get(address_field, ""))).split(
            " ", 1
        )[0]
        == target_number
    ]
    if not exact_number_features:
        return {}
    selected = max(exact_number_features, key=score)
    return dict(selected.get("attributes", {}))


def _normalized_street(address: str) -> str:
    street = address.split(",", 1)[0].upper()
    aliases: dict[str, str] = {
        "AVENUE": "AVE",
        "BOULEVARD": "BLVD",
        "COURT": "CT",
        "DRIVE": "DR",
        "EAST": "E",
        "HIGHWAY": "HWY",
        "LANE": "LN",
        "NORTH": "N",
        "PLACE": "PL",
        "ROAD": "RD",
        "SOUTH": "S",
        "STREET": "ST",
        "TERRACE": "TER",
        "WEST": "W",
    }
    tokens = re.findall(r"[A-Z0-9]+", street)
    return " ".join(aliases.get(token, token) for token in tokens)


def _address_prefix(normalized_address: str) -> str:
    street = normalized_address.split(",", 1)[0].strip()
    parts = street.split()
    suffixes = {
        "AVE",
        "AVENUE",
        "BLVD",
        "BOULEVARD",
        "CT",
        "COURT",
        "DR",
        "DRIVE",
        "HWY",
        "HIGHWAY",
        "LN",
        "LANE",
        "PL",
        "PLACE",
        "RD",
        "ROAD",
        "ST",
        "STREET",
        "TER",
        "TERRACE",
        "WAY",
    }
    if parts and parts[-1].upper() in suffixes:
        parts.pop()
    return "%".join(parts) + "%"
