from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path

import pytest

from arch_project_research.audit import audit_report
from arch_project_research.core import assemble_report
from arch_project_research.export import ExportBlocked, export_report, render_html


def test_export_seam_writes_self_contained_html_and_pdf(
    complete_packet: dict, tmp_path: Path
) -> None:
    report = assemble_report(complete_packet, generated_at=datetime(2026, 8, 11, tzinfo=UTC))
    audit = audit_report(report)

    result = export_report(report, audit, tmp_path, brand="ppa")

    assert result.html_path.exists()
    assert result.pdf_path.exists()
    assert result.json_path.exists()
    assert result.manifest_path.exists()
    html = result.html_path.read_text()
    assert "350 5th Ave" in html
    assert "Decision Dashboard" in html
    assert "Source Register" in html
    assert "Fixture controlling zoning excerpt." in html
    assert "href='#source-nyc-zr'" in html
    assert "page-break-after:always" in html
    assert 'data-brand="ppa"' in html
    assert "http" not in html.split("<script", 1)[-1]
    assert result.pdf_path.read_bytes().startswith(b"%PDF")


def test_export_gate_requires_embedded_required_maps(complete_packet: dict) -> None:
    packet = deepcopy(complete_packet)
    packet["maps"][0]["embedded_data_uri"] = None
    packet["maps"][0]["artifact_path"] = "archive/locator.png"
    report = assemble_report(packet)

    audit = audit_report(report)

    assert audit.passed is False
    assert "required map is not embedded: map-regional_locator" in audit.blockers


def test_neutral_theme_swaps_the_visual_brand_without_changing_data(
    complete_packet: dict,
) -> None:
    report = assemble_report(complete_packet)
    audit = audit_report(report)

    html = render_html(report, audit, brand="neutral")

    assert 'data-brand="neutral"' in html
    assert "ARCHITECTURE PROJECT RESEARCH" in html
    assert "PETER PENNOYER ARCHITECTS" not in html


def test_export_seam_blocks_incomplete_research(incomplete_packet: dict, tmp_path: Path) -> None:
    report = assemble_report(incomplete_packet)
    audit = audit_report(report)

    with pytest.raises(ExportBlocked, match="jurisdiction audit"):
        export_report(report, audit, tmp_path)

    assert list(tmp_path.iterdir()) == []


def test_export_recomputes_the_gate_instead_of_trusting_a_supplied_pass(
    incomplete_packet: dict, tmp_path: Path
) -> None:
    report = assemble_report(incomplete_packet)
    forged_pass = type(audit_report(report))(passed=True, checks=[])

    with pytest.raises(ExportBlocked, match="jurisdiction audit"):
        export_report(report, forged_pass, tmp_path)

    assert list(tmp_path.iterdir()) == []


def test_export_rejects_an_existing_nonempty_output_directory(
    complete_packet: dict, tmp_path: Path
) -> None:
    report = assemble_report(complete_packet)
    audit = audit_report(report)
    sentinel = tmp_path / "report.html"
    sentinel.write_text("prior immutable snapshot", encoding="utf-8")

    with pytest.raises(FileExistsError, match="not empty"):
        export_report(report, audit, tmp_path)

    assert sentinel.read_text(encoding="utf-8") == "prior immutable snapshot"
