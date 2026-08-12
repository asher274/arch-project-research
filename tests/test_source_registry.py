from __future__ import annotations

import httpx

from arch_project_research.audit import REQUIRED_DOMAINS
from arch_project_research.source_registry import SourceRegistry


def test_every_launch_region_has_full_research_domain_coverage() -> None:
    registry = SourceRegistry.load_default()

    for region in ["nyc", "westchester", "nassau", "suffolk", "fairfield"]:
        sources = registry.sources_for(region)
        assert {domain for source in sources for domain in source.domains} >= REQUIRED_DOMAINS
        assert all(source.auth == "none" for source in sources)
        assert len({source.id for source in sources}) == len(sources)


def test_source_smoke_reports_reachability_without_hiding_failure() -> None:
    registry = SourceRegistry.load_default()

    def handler(request: httpx.Request) -> httpx.Response:
        if "fema" in request.url.host:
            return httpx.Response(503)
        return httpx.Response(200, headers={"content-type": "application/json"})

    results = registry.smoke(
        "nyc",
        client=httpx.Client(transport=httpx.MockTransport(handler)),
        source_ids=["us-census-geocoder", "fema-nfhl"],
    )

    assert [(result.source_id, result.reachable) for result in results] == [
        ("us-census-geocoder", True),
        ("fema-nfhl", False),
    ]
    assert results[1].status_code == 503


def test_source_smoke_reports_unknown_requested_source_ids() -> None:
    registry = SourceRegistry.load_default()

    results = registry.smoke(
        "nyc",
        client=httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(200))),
        source_ids=["not-a-real-source"],
    )

    assert len(results) == 1
    assert results[0].source_id == "not-a-real-source"
    assert results[0].reachable is False
    assert results[0].error == "source ID is not registered for region nyc"
