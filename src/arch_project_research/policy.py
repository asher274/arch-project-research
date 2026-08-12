from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .models import SourceAuthority, SourceRecord


@dataclass(frozen=True)
class SourceDecision:
    selected: SourceRecord
    conflicts: list[str]
    rationale: str


def _effective_date(source: SourceRecord) -> date:
    if source.effective_date:
        return date.fromisoformat(source.effective_date)
    return date.min


def select_controlling_source(candidates: list[SourceRecord]) -> SourceDecision:
    """Apply the source hierarchy without hiding competing official records."""
    if not candidates:
        raise ValueError("at least one source is required")
    primary = [source for source in candidates if source.authority is SourceAuthority.PRIMARY]
    authoritative = primary or candidates
    selected = max(
        authoritative,
        key=lambda source: (_effective_date(source), source.retrieved_at, source.id),
    )
    conflicts = sorted(source.id for source in candidates if source.id != selected.id)
    if not selected.reachable:
        rationale = (
            "Selected the highest-authority source despite it being unreachable; "
            "its acquisition request remains an export-gate issue."
        )
    elif len(authoritative) == 1:
        rationale = "Selected the only source at the highest available authority level."
    else:
        rationale = "Selected the primary source with the later effective date; competing official records remain disclosed."
    return SourceDecision(selected=selected, conflicts=conflicts, rationale=rationale)
