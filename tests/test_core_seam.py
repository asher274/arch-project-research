from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from arch_project_research.core import assemble_report
from arch_project_research.models import CompletenessStatus, FindingState, SourceRecord


def test_core_generation_produces_auditable_canonical_model(complete_packet: dict) -> None:
    report = assemble_report(complete_packet, generated_at=datetime(2026, 8, 11, tzinfo=UTC))

    assert report.schema_version == "1.0"
    assert report.project.address.normalized == "350 5th Ave, New York, NY 10118"
    assert report.jurisdiction_audit.passed is True
    assert {row.status for row in report.completeness} == {CompletenessStatus.APPLICABLE}

    derived = next(finding for finding in report.findings if finding.state is FindingState.DERIVED)
    assert derived.derivation is not None
    assert derived.derivation.method
    assert derived.derivation.input_source_ids == ["nyc-pluto"]
    assert derived.citations == ["nyc-pluto"]

    serialized = report.model_dump(mode="json")
    assert serialized["findings"][0]["citations"]
    assert serialized["snapshot"]["immutable"] is True


def test_unreachable_source_requires_an_exact_acquisition_request() -> None:
    with pytest.raises(ValidationError, match="acquisition request"):
        SourceRecord.model_validate(
            {
                "id": "blocked-record",
                "title": "Blocked official record",
                "publisher": "Public agency",
                "authority": "primary",
                "url": "https://example.gov/record",
                "retrieved_at": "2026-08-11T12:00:00Z",
                "locator": "Record 123",
                "stable": False,
                "controlling": False,
                "reachable": False,
            }
        )


def test_embedded_report_images_reject_active_or_external_content(complete_packet: dict) -> None:
    packet = deepcopy(complete_packet)
    packet["maps"][0]["embedded_data_uri"] = "data:image/svg+xml,<svg onload='alert(1)'>"

    with pytest.raises(ValidationError, match="base64 PNG, JPEG, or WebP"):
        assemble_report(packet)


def test_analytical_diagrams_require_sources_and_preliminary_label(
    complete_packet: dict,
) -> None:
    packet = deepcopy(complete_packet)
    packet["diagrams"] = [
        {
            "id": "envelope",
            "title": "Zoning envelope",
            "source_ids": ["nyc-zr"],
            "provenance": "Generated from cited zoning controls.",
            "preliminary": False,
            "embedded_data_uri": packet["maps"][0]["embedded_data_uri"],
        }
    ]

    with pytest.raises(ValidationError, match="preliminary"):
        assemble_report(packet)


def test_canonical_report_rejects_unknown_work_types(complete_packet: dict) -> None:
    packet = deepcopy(complete_packet)
    packet["project"]["work_types"] = ["made_up_work_type"]

    with pytest.raises(ValidationError, match="made_up_work_type"):
        assemble_report(packet)
