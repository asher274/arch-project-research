from __future__ import annotations

from copy import deepcopy

from arch_project_research.audit import audit_report
from arch_project_research.core import assemble_report


def test_audit_rejects_completeness_rows_backed_by_findings_from_other_domains(
    complete_packet: dict,
) -> None:
    packet = deepcopy(complete_packet)
    zoning_row = next(row for row in packet["completeness"] if row["domain"] == "zoning_land_use")
    zoning_row["finding_ids"] = ["parcel-area"]

    audit = audit_report(assemble_report(packet))

    assert audit.passed is False
    assert (
        "completeness row zoning_land_use references finding parcel-area from domain site_identity"
        in audit.blockers
    )


def test_audit_rejects_duplicate_ids_and_completeness_domains(complete_packet: dict) -> None:
    packet = deepcopy(complete_packet)
    packet["sources"].append(deepcopy(packet["sources"][0]))
    packet["findings"].append(deepcopy(packet["findings"][0]))
    packet["completeness"].append(deepcopy(packet["completeness"][0]))

    audit = audit_report(assemble_report(packet))

    assert audit.passed is False
    assert "duplicate source id: nyc-pluto" in audit.blockers
    assert "duplicate finding id: parcel-area" in audit.blockers
    assert "duplicate completeness domain: site_identity" in audit.blockers


def test_audit_rejects_verified_finding_whose_evidence_is_unreachable(
    complete_packet: dict,
) -> None:
    packet = deepcopy(complete_packet)
    packet["sources"][1]["controlling"] = False
    packet["sources"][1]["reachable"] = False
    packet["sources"][1]["acquisition_request"] = (
        "Request the cited zoning record from NYC Department of City Planning."
    )

    audit = audit_report(assemble_report(packet))

    assert audit.passed is False
    assert "finding zoning-source cites unreachable source: nyc-zr" in audit.blockers


def test_audit_rejects_a_passed_jurisdiction_audit_missing_a_governing_level(
    complete_packet: dict,
) -> None:
    packet = deepcopy(complete_packet)
    packet["jurisdiction_audit"]["checked_levels"] = ["municipal", "state", "federal"]

    audit = audit_report(assemble_report(packet))

    assert audit.passed is False
    assert "jurisdiction level not audited: county" in audit.blockers
