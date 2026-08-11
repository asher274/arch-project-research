# Product Context

## Purpose

`arch-project-research` turns an address and project scope into a deeply sourced, searchable architecture-project guideline book. It consolidates public records and controlling rules without pretending to replace a survey, title report, consultant study, agency determination, or stamped professional analysis.

## Actors

- **Project user** — an architect or designer starting due diligence.
- **Research lane** — acquires and interprets evidence.
- **Audit lane** — independently checks jurisdiction, evidence, calculations, completeness, and export eligibility.
- **Host adapter** — maps Hermes or Claude CoWork capabilities onto the portable workflow.

## Shared vocabulary

- **Canonical report model** — validated JSON containing intake, evidence, findings, calculations, maps, audit state, and report metadata.
- **Completeness matrix** — fixed list of research obligations. Every row resolves to applicable, not applicable, not found, or needs confirmation.
- **Finding state** — `Verified`, `Derived`, or `Needs confirmation`.
- **Derived finding** — a conclusion produced from cited inputs; it must expose method, formula, assumptions, and limits.
- **Controlling source** — primary authority that governs a conclusion, including adopted laws, official maps, and agency records.
- **Source register** — manifest of every consulted source, its authority, version or effective date, locator, retrieval date, and retained evidence.
- **Jurisdiction audit** — proof that every governing municipal, county, state, and federal layer relevant to the property and scope was resolved.
- **Export gate** — hard check that permits HTML/PDF output only when critical coverage, evidence, calculations, and map provenance pass.
- **Guideline book** — the human-facing HTML/PDF report. It contains preliminary determinations and explicit verification gates, not stamped conclusions.
- **Tiered archive** — preservation of unstable, controlling, or hard-to-reproduce evidence while stable sources remain represented by their manifest entries and cited excerpts.
- **Work type** — one or more selected project categories that drive applicability.
- **Tricky component** — a scope element likely to trigger special research or clarifying questions.

## Invariants

1. Primary sources govern; secondary sources are labeled and may not silently replace missing controlling evidence.
2. Later enacted law controls over a stale codified portal, with the conflict shown.
3. Controlling sources are revalidated on every run; conclusions are never trusted from cache.
4. Every material factual or numeric finding has a finding-level citation.
5. Every derived finding explains its derivation.
6. Every completeness-matrix row has an explicit terminal state.
7. Critical jurisdiction or evidence gaps block export.
8. The research lane never grades its own work.
9. Public and free sources are the only required data sources.
10. PPA branding is a replaceable presentation module, not core research logic.

## Initial geography

- New York City: all five boroughs
- Westchester County, New York
- Nassau County, New York
- Suffolk County, New York
- Fairfield County, Connecticut

Every address in the initial geography is accepted for research. Final export is blocked when the jurisdiction audit cannot prove adequate coverage.
