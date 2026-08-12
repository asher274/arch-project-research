from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime

import pytest

from arch_project_research.core import assemble_report
from arch_project_research.refresh import diff_reports


def test_refresh_diff_reports_changed_sources_and_findings(complete_packet: dict) -> None:
    old = assemble_report(complete_packet, generated_at=datetime(2026, 8, 1, tzinfo=UTC))
    changed_packet = deepcopy(complete_packet)
    changed_packet["sources"][1]["effective_date"] = "2026-08-05"
    changed_packet["findings"][1]["summary"] = "The official zoning source changed after adoption."
    new = assemble_report(
        changed_packet,
        generated_at=datetime(2026, 8, 11, tzinfo=UTC),
        previous_snapshot_id=old.snapshot.id,
    )

    result = diff_reports(old, new)

    assert result.previous_snapshot_id == old.snapshot.id
    assert result.current_snapshot_id == new.snapshot.id
    assert result.changed_source_ids == ["nyc-zr"]
    assert result.changed_finding_ids == ["zoning-source"]
    assert result.added_source_ids == []
    assert result.removed_source_ids == []


def test_refresh_diff_requires_explicit_snapshot_lineage(complete_packet: dict) -> None:
    old = assemble_report(complete_packet, generated_at=datetime(2026, 8, 1, tzinfo=UTC))
    new = assemble_report(complete_packet, generated_at=datetime(2026, 8, 11, tzinfo=UTC))

    with pytest.raises(ValueError, match="does not descend"):
        diff_reports(old, new)
