from __future__ import annotations

import base64
import binascii
import re
from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

from .preflight import WorkType

EMBEDDED_IMAGE_RE = re.compile(r"^data:image/(?:png|jpeg|webp);base64,([A-Za-z0-9+/]+={0,2})$")


def _validate_embedded_image(value: str | None) -> str | None:
    if value is None:
        return None
    match = EMBEDDED_IMAGE_RE.fullmatch(value)
    if match is None:
        raise ValueError("embedded images must be base64 PNG, JPEG, or WebP data URIs")
    try:
        base64.b64decode(match.group(1), validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("embedded image contains invalid base64 data") from exc
    return value


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", use_enum_values=False)


class FindingState(StrEnum):
    VERIFIED = "Verified"
    DERIVED = "Derived"
    NEEDS_CONFIRMATION = "Needs confirmation"


class CompletenessStatus(StrEnum):
    APPLICABLE = "applicable"
    NOT_APPLICABLE = "not_applicable"
    NOT_FOUND = "not_found"
    NEEDS_CONFIRMATION = "needs_confirmation"


class SourceAuthority(StrEnum):
    PRIMARY = "primary"
    SECONDARY = "secondary"


class Address(StrictModel):
    input: str
    normalized: str
    latitude: float | None = None
    longitude: float | None = None


class Project(StrictModel):
    address: Address
    work_types: list[WorkType] = Field(min_length=1)
    existing_use: str
    proposed_use: str
    scope_narrative: str
    tricky_components: list[str] = Field(default_factory=list)


class Jurisdiction(StrictModel):
    level: Literal["municipal", "village", "town", "city", "county", "state", "federal"]
    name: str
    authority: str


class JurisdictionAudit(StrictModel):
    passed: bool
    checked_levels: list[str]
    unresolved: list[str]


class SourceRecord(StrictModel):
    id: str
    title: str
    publisher: str
    authority: SourceAuthority
    url: HttpUrl
    retrieved_at: datetime
    locator: str
    stable: bool
    controlling: bool
    reachable: bool
    version: str | None = None
    effective_date: str | None = None
    archived_artifact: str | None = None
    excerpt: str | None = None
    acquisition_request: str | None = None

    @model_validator(mode="after")
    def unreachable_sources_request_exact_evidence(self) -> SourceRecord:
        if not self.reachable and not self.acquisition_request:
            raise ValueError("Unreachable sources require an exact acquisition request")
        return self


class Derivation(StrictModel):
    method: str = Field(min_length=1)
    formula: str | None = None
    input_source_ids: list[str] = Field(min_length=1)
    assumptions: list[str] = Field(default_factory=list)
    limits: list[str] = Field(min_length=1)


class Finding(StrictModel):
    id: str
    domain: str
    title: str
    state: FindingState
    summary: str
    citations: list[str]
    derivation: Derivation | None = None
    critical: bool = False

    @model_validator(mode="after")
    def derived_findings_explain_themselves(self) -> Finding:
        if self.state is FindingState.DERIVED and self.derivation is None:
            raise ValueError("Derived findings require a derivation")
        if self.state is not FindingState.NEEDS_CONFIRMATION and not self.citations:
            raise ValueError("Verified and Derived findings require citations")
        return self


class CompletenessRow(StrictModel):
    domain: str
    status: CompletenessStatus
    finding_ids: list[str]
    rationale: str
    critical: bool = False


class MapPlate(StrictModel):
    id: str
    kind: str
    title: str
    source_ids: list[str] = Field(min_length=1)
    retrieved_at: datetime
    required: bool
    provenance: str = Field(min_length=1)
    embedded_data_uri: str | None = None
    artifact_path: str | None = None

    @field_validator("embedded_data_uri")
    @classmethod
    def validate_embedded_data_uri(cls, value: str | None) -> str | None:
        return _validate_embedded_image(value)


class DiagramPlate(StrictModel):
    id: str
    title: str
    source_ids: list[str] = Field(min_length=1)
    provenance: str = Field(min_length=1)
    preliminary: Literal[True]
    embedded_data_uri: str

    @field_validator("embedded_data_uri")
    @classmethod
    def validate_embedded_data_uri(cls, value: str) -> str:
        validated = _validate_embedded_image(value)
        if validated is None:  # pragma: no cover - the field is required
            raise ValueError("analytical diagrams must be embedded")
        return validated


class Risk(StrictModel):
    rank: int = Field(ge=1)
    title: str
    severity: Literal["low", "medium", "high", "critical"]
    finding_ids: list[str] = Field(default_factory=list)


class Action(StrictModel):
    rank: int = Field(ge=1)
    action: str
    owner_type: str


class Snapshot(StrictModel):
    id: str
    generated_at: datetime
    immutable: bool = True
    previous_snapshot_id: str | None = None


class CanonicalReport(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    project: Project
    jurisdictions: list[Jurisdiction]
    jurisdiction_audit: JurisdictionAudit
    sources: list[SourceRecord]
    findings: list[Finding]
    completeness: list[CompletenessRow]
    maps: list[MapPlate]
    diagrams: list[DiagramPlate] = Field(default_factory=list)
    risks: list[Risk]
    actions: list[Action]
    snapshot: Snapshot
