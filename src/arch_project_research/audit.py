from __future__ import annotations

from collections import Counter

from pydantic import BaseModel, ConfigDict

from .models import CanonicalReport, CompletenessStatus, FindingState

REQUIRED_DOMAINS = {
    "site_identity",
    "existing_conditions",
    "zoning_land_use",
    "building_code_accessibility",
    "energy",
    "historic_preservation",
    "environmental_hazards",
    "utilities_infrastructure",
    "approvals_property_records",
    "site_design_intelligence",
    "execution_plan",
    "private_constraints",
    "planning_change_context",
}

REQUIRED_MAPS = {
    "regional_locator",
    "parcel_context",
    "current_aerial",
    "zoning_overlays",
    "topography",
    "streets_transit",
}


class AuditCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    passed: bool
    blockers: list[str]


class AuditResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    passed: bool
    checks: list[AuditCheck]

    @property
    def blockers(self) -> list[str]:
        return [blocker for check in self.checks for blocker in check.blockers]


def audit_report(report: CanonicalReport) -> AuditResult:
    source_counts = Counter(source.id for source in report.sources)
    finding_counts = Counter(finding.id for finding in report.findings)
    completeness_counts = Counter(row.domain for row in report.completeness)
    map_counts = Counter(item.id for item in report.maps)
    diagram_counts = Counter(item.id for item in report.diagrams)
    source_ids = set(source_counts)
    finding_ids = set(finding_counts)
    sources_by_id = {source.id: source for source in report.sources}
    findings_by_id = {finding.id: finding for finding in report.findings}

    jurisdiction_blockers = list(report.jurisdiction_audit.unresolved)
    if not report.jurisdiction_audit.passed and not jurisdiction_blockers:
        jurisdiction_blockers.append("jurisdiction audit did not pass")
    audited_levels = set(report.jurisdiction_audit.checked_levels)
    jurisdiction_blockers.extend(
        f"jurisdiction level not audited: {level}"
        for level in sorted({item.level for item in report.jurisdictions} - audited_levels)
    )
    if not report.jurisdictions:
        jurisdiction_blockers.append("jurisdiction stack is empty")

    missing_domains = sorted(REQUIRED_DOMAINS - {row.domain for row in report.completeness})
    completeness_blockers = [f"missing completeness domain: {domain}" for domain in missing_domains]
    completeness_blockers.extend(
        f"duplicate completeness domain: {domain}"
        for domain, count in sorted(completeness_counts.items())
        if count > 1
    )
    for row in report.completeness:
        if row.critical and row.status in {
            CompletenessStatus.NOT_FOUND,
            CompletenessStatus.NEEDS_CONFIRMATION,
        }:
            completeness_blockers.append(f"critical completeness gap: {row.domain}")
        unknown = sorted(set(row.finding_ids) - finding_ids)
        completeness_blockers.extend(
            f"completeness row {row.domain} references unknown finding: {item}" for item in unknown
        )
        if row.status is CompletenessStatus.APPLICABLE and not row.finding_ids:
            completeness_blockers.append(
                f"applicable completeness row has no findings: {row.domain}"
            )
        for finding_id in sorted(set(row.finding_ids) & finding_ids):
            finding = findings_by_id[finding_id]
            if finding.domain != row.domain:
                completeness_blockers.append(
                    f"completeness row {row.domain} references finding {finding_id} "
                    f"from domain {finding.domain}"
                )

    finding_blockers = [
        f"duplicate finding id: {finding_id}"
        for finding_id, count in sorted(finding_counts.items())
        if count > 1
    ]
    for finding in report.findings:
        unknown = sorted(set(finding.citations) - source_ids)
        finding_blockers.extend(
            f"finding {finding.id} cites unknown source: {source_id}" for source_id in unknown
        )
        finding_blockers.extend(
            f"finding {finding.id} cites unreachable source: {source_id}"
            for source_id in sorted(set(finding.citations) & source_ids)
            if not sources_by_id[source_id].reachable
            and finding.state is not FindingState.NEEDS_CONFIRMATION
        )
        if finding.state is FindingState.DERIVED and finding.derivation is not None:
            derivation_unknown = sorted(set(finding.derivation.input_source_ids) - source_ids)
            finding_blockers.extend(
                f"derived finding {finding.id} uses unknown source: {source_id}"
                for source_id in derivation_unknown
            )

    source_blockers = [
        f"duplicate source id: {source_id}"
        for source_id, count in sorted(source_counts.items())
        if count > 1
    ]
    source_blockers.extend(
        f"controlling source unreachable: {source.id}"
        for source in report.sources
        if source.controlling and not source.reachable
    )
    source_blockers.extend(
        f"controlling source missing exact excerpt: {source.id}"
        for source in report.sources
        if source.controlling and not source.excerpt
    )

    present_maps = {item.kind for item in report.maps}
    map_blockers = [
        f"missing required map: {kind}" for kind in sorted(REQUIRED_MAPS - present_maps)
    ]
    map_blockers.extend(
        f"duplicate map id: {map_id}" for map_id, count in sorted(map_counts.items()) if count > 1
    )
    for item in report.maps:
        unknown = sorted(set(item.source_ids) - source_ids)
        map_blockers.extend(
            f"map {item.id} cites unknown source: {source_id}" for source_id in unknown
        )
        if item.required and not item.embedded_data_uri:
            map_blockers.append(f"required map is not embedded: {item.id}")
    map_blockers.extend(
        f"duplicate diagram id: {diagram_id}"
        for diagram_id, count in sorted(diagram_counts.items())
        if count > 1
    )
    for diagram in report.diagrams:
        unknown = sorted(set(diagram.source_ids) - source_ids)
        map_blockers.extend(
            f"diagram {diagram.id} cites unknown source: {source_id}" for source_id in unknown
        )

    action_blockers = (
        [] if len(report.actions) >= 10 else ["execution plan must contain ten actions"]
    )

    checks = [
        AuditCheck(
            name="jurisdiction audit",
            passed=report.jurisdiction_audit.passed and not jurisdiction_blockers,
            blockers=jurisdiction_blockers,
        ),
        AuditCheck(
            name="completeness matrix",
            passed=not completeness_blockers,
            blockers=completeness_blockers,
        ),
        AuditCheck(
            name="finding citations", passed=not finding_blockers, blockers=finding_blockers
        ),
        AuditCheck(
            name="controlling sources", passed=not source_blockers, blockers=source_blockers
        ),
        AuditCheck(name="map provenance", passed=not map_blockers, blockers=map_blockers),
        AuditCheck(name="execution plan", passed=not action_blockers, blockers=action_blockers),
    ]
    return AuditResult(passed=all(check.passed for check in checks), checks=checks)
