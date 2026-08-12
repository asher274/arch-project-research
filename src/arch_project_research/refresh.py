from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict

from .models import CanonicalReport, Finding, SourceRecord


class RefreshDiff(BaseModel):
    model_config = ConfigDict(extra="forbid")
    previous_snapshot_id: str
    current_snapshot_id: str
    added_source_ids: list[str]
    removed_source_ids: list[str]
    changed_source_ids: list[str]
    added_finding_ids: list[str]
    removed_finding_ids: list[str]
    changed_finding_ids: list[str]


def _source_signature(source: SourceRecord) -> dict[str, Any]:
    return source.model_dump(mode="json", exclude={"retrieved_at"})


def _finding_signature(finding: Finding) -> dict[str, Any]:
    return finding.model_dump(mode="json")


def diff_reports(previous: CanonicalReport, current: CanonicalReport) -> RefreshDiff:
    if current.snapshot.previous_snapshot_id != previous.snapshot.id:
        raise ValueError("current report does not descend from previous snapshot")

    old_sources = {source.id: source for source in previous.sources}
    new_sources = {source.id: source for source in current.sources}
    old_findings = {finding.id: finding for finding in previous.findings}
    new_findings = {finding.id: finding for finding in current.findings}

    return RefreshDiff(
        previous_snapshot_id=previous.snapshot.id,
        current_snapshot_id=current.snapshot.id,
        added_source_ids=sorted(new_sources.keys() - old_sources.keys()),
        removed_source_ids=sorted(old_sources.keys() - new_sources.keys()),
        changed_source_ids=sorted(
            source_id
            for source_id in old_sources.keys() & new_sources.keys()
            if _source_signature(old_sources[source_id])
            != _source_signature(new_sources[source_id])
        ),
        added_finding_ids=sorted(new_findings.keys() - old_findings.keys()),
        removed_finding_ids=sorted(old_findings.keys() - new_findings.keys()),
        changed_finding_ids=sorted(
            finding_id
            for finding_id in old_findings.keys() & new_findings.keys()
            if _finding_signature(old_findings[finding_id])
            != _finding_signature(new_findings[finding_id])
        ),
    )
