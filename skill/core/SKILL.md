---
name: arch-project-research
description: Use when researching an architecture project from an address. Produces a cited site guideline book with zoning, code, environmental, approval, and design intelligence.
---

# Architecture Project Research

Build a dated project guideline book from public, free, source-grounded evidence. Treat the report as preliminary professional research: expose limits and verification gates rather than impersonating a survey, title opinion, agency determination, or stamped analysis.

The packaged `scripts/apr` launcher requires `uv` on the host and prints the official installation URL if it is missing.

## Required intake

Collect these fields in one intake record:

- full street address
- one or more work types
- existing use
- proposed use
- short scope narrative
- tricky components from the adaptive checklist plus free text

Supported work types are `interior_alteration`, `gut_structural_renovation`, `addition_enlargement`, `new_building`, `demolition`, `change_of_use_occupancy`, `exterior_facade_roof`, `site_landscape_pool`, `subdivision_lot_line`, and `legalization_violation_cure`.

## Workflow

1. **Start the run.** Create a dated immutable run folder. Save the intake as `intake.json`. Completion criterion: all required fields validate.
2. **Resolve the property.** Run `scripts/apr baseline ADDRESS --output baseline.json`. Confirm the normalized address, parcel, county, launch region, and every governing municipal/town/village/county/state/federal layer. Completion criterion: the correct parcel and authority stack are proved or the run is blocked.
3. **Run preflight.** Run `scripts/apr preflight intake.json --output preflight.json`. Ask every question in one grouped form, then save `preflight-answers.json`. Do not ask for facts already present in public records. Completion criterion: every question that can change a controlling path has an answer or an explicit unknown.
4. **Freeze the research plan.** Load `references/research-matrix.md` and `references/source-policy.md`. Select sources from the baseline registry, then add municipality-specific official sources. Completion criterion: every matrix domain has named source targets and all current/adopted-law checks are assigned.
5. **Research independently by domain.** Gather exact excerpts, sections/pages/record IDs, effective dates, direct URLs, retrieval times, maps, conflicts, and acquisition requests. Primary sources govern; secondary sources remain labeled. Completion criterion: every material assertion can become a finding-level citation.
6. **Build maps and diagrams.** Use official portal screenshots first. Required plates are locator, parcel/context, aerial, zoning/overlays, topography, and streets/transit. Add historic, flood/coastal/wetland, environmental, utility, ecology, and preliminary-envelope plates when applicable. Label every generated plate preliminary and record provenance.
7. **Assemble the research packet.** Follow `references/report-contract.md`. Every finding is `Verified`, `Derived`, or `Needs confirmation`; every Derived finding states inputs, method, formula, assumptions, and limits. Every completeness row resolves to `applicable`, `not_applicable`, `not_found`, or `needs_confirmation`.
8. **Run an independent audit.** Freeze the packet and give it to an audit lane that did not author the findings. Audit jurisdiction coverage, source hierarchy/currency, citations, derivations, calculations, conflicts, maps, completeness, and critical gaps. Completion criterion: the audit returns a pass or exact blockers; the research lane never approves itself.
9. **Apply deterministic gates.** Run `scripts/apr assemble research-packet.json --output report.json`, then `scripts/apr audit report.json --output audit.json`. Fix every blocker and rerun both commands after the final edit.
10. **Export.** Run `scripts/apr export report.json --output-dir deliverable --brand ppa`. The command writes self-contained HTML, archival PDF, canonical JSON, and source manifest only after the hard gate passes.
11. **Refresh later.** Re-research controlling sources, assemble a new immutable snapshot with the previous snapshot ID, and run `scripts/apr refresh-diff OLD NEW --output changes.json`. Never overwrite the prior report.

## Hard rules

- Public and free sources only.
- Revalidate controlling sources on every run; cache locators and parsers, not conclusions.
- Later enacted law controls over stale codification, with both records disclosed.
- Preserve unstable, decisive, generated, or hard-to-reproduce evidence; manifest stable sources without archiving everything.
- If a controlling record is inaccessible, give the exact acquisition request. Block export only when the gap can change a critical conclusion.
- Cost, fee, and budget information is outside this skill.
- Report mapped absence as mapped absence, never proof of actual absence.
- Utility capacity remains `Needs confirmation` unless the utility states it directly.
- Pending law and observed timelines never masquerade as current law or promised schedules.

## Completion gate

The task is complete only when:

- the jurisdiction audit passes;
- all thirteen included completeness domains have explicit terminal states;
- each Verified or Derived finding cites known evidence;
- every Derived finding explains its derivation;
- all controlling sources resolve at audit time;
- required maps have source provenance and are embedded in the self-contained report;
- the verification plan contains ten ranked actions;
- an independent audit passes; and
- the deterministic exporter produces HTML and PDF from the same canonical JSON snapshot.

If any condition fails, return the blocked research package and exact next acquisition or correction steps. Do not call it a final guideline book.
