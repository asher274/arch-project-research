from __future__ import annotations

from arch_project_research.models import SourceRecord
from arch_project_research.policy import select_controlling_source


def test_later_adopted_primary_law_controls_stale_codification() -> None:
    codified = SourceRecord.model_validate(
        {
            "id": "portal",
            "title": "Municipal code portal",
            "publisher": "Municipality",
            "authority": "primary",
            "url": "https://example.gov/code",
            "retrieved_at": "2026-08-11T12:00:00Z",
            "locator": "Chapter 10",
            "stable": True,
            "controlling": True,
            "reachable": True,
            "effective_date": "2025-01-01",
        }
    )
    enacted = SourceRecord.model_validate(
        {
            "id": "law-2026-4",
            "title": "Local Law 4 of 2026",
            "publisher": "Municipality",
            "authority": "primary",
            "url": "https://example.gov/laws/2026-4.pdf",
            "retrieved_at": "2026-08-11T12:00:00Z",
            "locator": "Section 2",
            "stable": False,
            "controlling": True,
            "reachable": True,
            "effective_date": "2026-05-01",
        }
    )

    decision = select_controlling_source([codified, enacted])

    assert decision.selected.id == "law-2026-4"
    assert decision.conflicts == ["portal"]
    assert "later effective date" in decision.rationale


def test_unreachable_primary_remains_controlling_over_reachable_secondary() -> None:
    primary = SourceRecord.model_validate(
        {
            "id": "adopted-law",
            "title": "Adopted local law",
            "publisher": "Municipality",
            "authority": "primary",
            "url": "https://example.gov/adopted-law.pdf",
            "retrieved_at": "2026-08-11T12:00:00Z",
            "locator": "Local Law 7",
            "stable": False,
            "controlling": True,
            "reachable": False,
            "effective_date": "2026-07-01",
            "acquisition_request": "Request Local Law 7 from the municipal clerk.",
        }
    )
    secondary = SourceRecord.model_validate(
        {
            "id": "news-summary",
            "title": "Planning newsletter summary",
            "publisher": "Planning association",
            "authority": "secondary",
            "url": "https://example.org/news-summary",
            "retrieved_at": "2026-08-11T12:00:00Z",
            "locator": "July bulletin",
            "stable": True,
            "controlling": False,
            "reachable": True,
        }
    )

    decision = select_controlling_source([secondary, primary])

    assert decision.selected.id == "adopted-law"
    assert decision.selected.reachable is False
    assert decision.conflicts == ["news-summary"]
    assert "unreachable" in decision.rationale
