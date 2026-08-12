from __future__ import annotations

from importlib.resources import files
from pathlib import Path
from typing import Literal

import httpx
import yaml
from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class SourceSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    title: str
    publisher: str
    authority: Literal["primary", "secondary"]
    kind: Literal["api", "arcgis", "portal", "code", "catalog", "dataset", "discovery"]
    url: HttpUrl
    smoke_url: HttpUrl
    regions: list[str] = Field(min_length=1)
    domains: list[str] = Field(min_length=1)
    auth: Literal["none"]


class SmokeResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str
    reachable: bool
    status_code: int | None
    content_type: str | None
    error: str | None = None


class SourceRegistry:
    def __init__(self, sources: list[SourceSpec]) -> None:
        ids = [source.id for source in sources]
        if len(ids) != len(set(ids)):
            raise ValueError("source registry contains duplicate IDs")
        self.sources = sources

    @classmethod
    def load(cls, path: Path) -> SourceRegistry:
        payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        return cls([SourceSpec.model_validate(item) for item in payload["sources"]])

    @classmethod
    def load_default(cls) -> SourceRegistry:
        resource = files("arch_project_research").joinpath("data/sources.yml")
        with resource.open("r", encoding="utf-8") as handle:
            payload = yaml.safe_load(handle)
        return cls([SourceSpec.model_validate(item) for item in payload["sources"]])

    def sources_for(self, region: str) -> list[SourceSpec]:
        return [
            source for source in self.sources if "all" in source.regions or region in source.regions
        ]

    def smoke(
        self,
        region: str,
        *,
        client: httpx.Client | None = None,
        source_ids: list[str] | None = None,
    ) -> list[SmokeResult]:
        owned_client = client is None
        active_client = client or httpx.Client(
            timeout=20.0,
            follow_redirects=True,
            headers={
                "User-Agent": "arch-project-research/0.1 (+https://github.com/asher274/arch-project-research)"
            },
        )
        selected = self.sources_for(region)
        missing_requested: list[str] = []
        if source_ids is not None:
            requested = set(source_ids)
            selected = [source for source in selected if source.id in requested]
            missing_requested = sorted(requested - {source.id for source in selected})
        results = [
            SmokeResult(
                source_id=source_id,
                reachable=False,
                status_code=None,
                content_type=None,
                error=f"source ID is not registered for region {region}",
            )
            for source_id in missing_requested
        ]
        try:
            for source in selected:
                try:
                    response = active_client.get(str(source.smoke_url))
                    results.append(
                        SmokeResult(
                            source_id=source.id,
                            reachable=200 <= response.status_code < 400,
                            status_code=response.status_code,
                            content_type=response.headers.get("content-type"),
                        )
                    )
                except httpx.HTTPError as exc:
                    results.append(
                        SmokeResult(
                            source_id=source.id,
                            reachable=False,
                            status_code=None,
                            content_type=None,
                            error=f"{type(exc).__name__}: {exc}",
                        )
                    )
        finally:
            if owned_client:
                active_client.close()
        return results
