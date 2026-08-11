# Build `arch-project-research`

## Problem Statement

Architects beginning a project must search fragmented municipal, county, state, and federal sources to understand a property. Parcel records, zoning, building and energy codes, preservation controls, environmental hazards, utility constraints, permit history, pending legislation, and site context live in different portals, formats, and code editions. The work takes days, is hard to audit, and often leaves the project team unsure whether an omitted subject was checked or simply forgotten.

A generic web summary is not enough. Rules change by municipality and project scope; an address alone cannot establish every applicable code path. Public records conflict, code portals lag adopted laws, maps are not surveys, and some controlling records are inaccessible. A polished report that hides those limits is more dangerous than no report.

The project needs a portable research skill that accepts a property address and concise scope, asks only material clarifying questions, performs deep and independently audited research, and produces a dated guideline book whose findings, calculations, maps, gaps, and source lineage can be checked directly.

## Solution

Build `arch-project-research`, a public, Git-backed portable Agent Skill with dedicated Hermes and Claude CoWork adapters.

The user supplies an address, one or more work types, existing and proposed use, a short scope narrative, and tricky components. The skill resolves the parcel and all governing jurisdictions, retrieves current public/free primary sources, and generates an adaptive preflight questionnaire for unanswered facts that could change a controlling code path.

A research lane assembles a canonical validated JSON report model. It covers a fixed completeness matrix with conditional modules, finding-level citations, reproducible calculations, source-backed maps, and explicit finding states. A separate audit lane checks jurisdiction coverage, source authority and currency, calculations, maps, conflicts, and every completeness obligation. The hard export gate produces a self-contained, searchable PPA-branded HTML report and archival PDF only when critical checks pass. The presentation theme is replaceable without changing research logic.

Each successful report opens with a one-page decision dashboard, followed by the complete guideline book, source register, preliminary determinations, verification gates, and prioritized next actions. Refreshing a dated report revalidates controlling sources and produces a source-by-source change record rather than overwriting the prior snapshot.

## User Stories

1. As an architect, I want to start research with a street address, so that I do not need to know parcel identifiers beforehand.
2. As an architect, I want to select several work types, so that mixed scopes are not forced into one inaccurate category.
3. As an architect, I want to state the existing and proposed use, so that use- and occupancy-dependent rules are evaluated correctly.
4. As an architect, I want to provide a short scope narrative, so that the report is tailored without requiring a formal program.
5. As an architect, I want to identify tricky components, so that known risks receive focused research.
6. As an architect, I want an adaptive checklist of tricky components plus free text, so that I can catch common triggers and describe unusual ones.
7. As an architect, I want the skill to retrieve public facts before questioning me, so that I am not asked for information it can find itself.
8. As an architect, I want one grouped preflight questionnaire containing every material unresolved question, so that research does not rest on hidden assumptions or interrupt me repeatedly.
9. As an architect, I want every preflight question tied to a decision path, so that the intake contains no busywork.
10. As an architect, I want the skill to accept every address in the initial region, so that municipal boundaries do not make the entry point unpredictable.
11. As an architect, I want the skill to resolve city, town, village, county, state, and federal authority layers, so that a nested jurisdiction is not missed.
12. As an architect, I want export blocked when jurisdiction coverage cannot be proved, so that broad regional intake does not become a false reliability claim.
13. As an architect, I want the canonical and alternate addresses reconciled, so that all records attach to the correct property.
14. As an architect, I want parcel identifiers, geometry, stated dimensions, acreage, public owner/deed/tax records, recorded map references, and certificates reconciled, so that later analysis uses the correct site basis.
15. As an architect, I want conflicts among parcel and land records exposed, so that inconsistent public data is not silently normalized.
16. As an architect, I want current and historic aerials, footprints, approximate stories and heights, lot coverage, topography, streets, curb cuts, visible site features, vegetation, and adjacent context, so that I can understand mapped existing conditions quickly.
17. As an architect, I want mapped and derived conditions labeled as not being a survey, so that preliminary analysis is not mistaken for field-verified geometry.
18. As an architect, I want base zoning and every applicable overlay identified, so that layered controls are evaluated together.
19. As an architect, I want permitted and conditional uses identified, so that the proposed program has an early land-use test.
20. As an architect, I want density, FAR, lot-area, width, coverage, yard, setback, height, story, plane, parking, loading, open-space, landscaping, accessory, and projection rules consolidated, so that I do not have to reconstruct the zoning envelope manually.
21. As an architect, I want nonconformity, variance, special-permit, and prior land-use decisions checked, so that existing rights and constraints are visible.
22. As an architect, I want a preliminary buildable-envelope calculation, so that early design studies begin from stated inputs and formulas.
23. As an architect, I want every zoning calculation to show inputs, formula, result, source, and limits, so that I can reproduce or challenge it.
24. As an architect, I want adopted building-code editions and local amendments identified, so that analysis does not use the wrong code year.
25. As an architect, I want preliminary occupancy, construction-type, allowable-height/area, mixed-use, fire-resistance, separation, egress, emergency-access, sprinkler, alarm, alteration, change-of-use, structural, special-inspection, and permit-path analysis, so that the code strategy starts with the project.
26. As an architect, I want accessibility requirements integrated into the building-code analysis, so that federal, state, and local obligations are considered without creating a detached report.
27. As an architect, I want adopted energy and stretch codes identified, so that the correct compliance baseline is known.
28. As an architect, I want renovation, addition, and exemption triggers analyzed, so that energy requirements match the work scope.
29. As an architect, I want envelope, air-sealing, mechanical, lighting, commissioning, solar-readiness, EV-readiness, and fuel rules included when applicable, so that early system decisions reflect current requirements.
30. As an architect, I want official energy incentives listed when applicable, so that the team can investigate available programs without mistaking them for guaranteed benefits.
31. As an architect, I want mandatory benchmarking and emissions laws included only when their triggers apply, so that binding obligations are covered without adding voluntary carbon analysis.
32. As an architect, I want local, state, and national historic status checked, so that no preservation jurisdiction is missed.
33. As an architect, I want district boundaries, designation reports, approval standards, archaeology triggers, preservation easements, prior approvals, and tax-credit potential researched, so that preservation strategy has an evidence base.
34. As an architect, I want building chronology, architect, style, and archival history separated from regulatory findings, so that cultural context does not blur legal status.
35. As an architect, I want flood, coastal, wetland, watercourse, stormwater, steep-slope, erosion, soil, geology, groundwater, contamination, radon, hazardous-material, protected-tree, habitat, and environmental-review triggers checked, so that hidden site risks surface early.
36. As an architect, I want mapped absence distinguished from confirmed absence, so that incomplete environmental datasets do not create false assurance.
37. As an architect, I want utility providers, service territories, mapped infrastructure, hydrants, well/septic rules, easements, right-of-way jurisdiction, street permits, and known service constraints consolidated, so that infrastructure research begins before consultant coordination.
38. As an architect, I want utility capacity labeled as needing confirmation unless the utility states it, so that mapped service is not confused with available capacity.
39. As an architect, I want required agencies, approvals, permit sequence, filing types, public-hearing paths, and statutory review periods listed, so that the team can plan approvals.
40. As an architect, I want permits, certificates, violations, complaints, stop-work orders, board decisions, and enforcement history checked, so that unresolved property records are visible.
41. As an architect, I want observed review timelines labeled as secondary information, so that they are not presented as promised schedules.
42. As an architect, I want solar, climate, wind, noise, air-quality, mobility, street morphology, adjacent massing, materials, views, privacy, landscape, ecology, and neighborhood character analyzed, so that the report supports design as well as compliance.
43. As an architect, I want design implications tagged as derived, so that judgment is not disguised as law.
44. As an architect, I want easements, covenants, party-wall agreements, HOA/co-op/condo rules, shared drives, and title/survey exceptions included in a private-constraints verification module, so that the report states what public research cannot prove.
45. As an architect, I want the report to state which private documents or professional products must be obtained, so that missing evidence turns into an actionable request.
46. As an architect, I want adopted plans, pending zoning changes, moratoria, nearby applications, capital projects, street changes, and relevant agency agendas researched, so that current law is understood alongside likely change.
47. As an architect, I want pending items separated from enacted law, so that possible change does not become a present rule.
48. As an architect, I want a ranked risk register and verification plan, so that the team knows what can change feasibility.
49. As an architect, I want unresolved questions, documents to obtain, survey/title/testing needs, agency confirmations, consultant tasks, approval dependencies, and the next ten actions, so that research converts into project work.
50. As an architect, I want no construction-cost, permit-fee, or project-cost content, so that the report stays within the agreed research scope.
51. As an architect, I want primary sources to govern every preliminary determination, so that secondary summaries do not control the result.
52. As an architect, I want secondary sources clearly labeled, so that useful context remains distinct from authority.
53. As an architect, I want later enacted laws to control over stale codified portals, so that effective law governs the report.
54. As an architect, I want every rule, number, status, and material input to have a finding-level citation, so that I can reach the evidence directly.
55. As an architect, I want exact controlling excerpts and section/page or record references beneath findings, so that I can verify conclusions without hunting through entire documents.
56. As an architect, I want a source register with publisher, authority, version or effective date, URL, retrieval date, evidence status, and retained artifact, so that the research record is auditable.
57. As an architect, I want findings limited to Verified, Derived, or Needs confirmation, so that certainty is expressed consistently.
58. As an architect, I want every Derived finding to explain its inputs, method, formula, assumptions, and limits, so that it is reviewable.
59. As an architect, I want inaccessible controlling records flagged with the exact acquisition request, so that the team knows how to close the gap.
60. As an architect, I want a critical inaccessible record to block export when it could change a key conclusion, so that missing evidence is not buried in caveats.
61. As an architect, I want stable source locations and parsing logic reusable, but controlling conclusions revalidated on every run, so that speed does not make reports stale.
62. As an architect, I want unstable and decisive evidence preserved without archiving every public page, so that the package stays auditable without becoming bloated.
63. As an architect, I want official map screenshots used first when available, so that maps retain a direct link to the source portal.
64. As an architect, I want regional locator, parcel/context, aerial, zoning, topography, and streets/transit maps in every report, so that core spatial facts remain visible.
65. As an architect, I want historic, flood, coastal, wetland, environmental, utility, ecology, and preliminary-envelope maps when applicable, so that conditional spatial constraints appear inline.
66. As an architect, I want each map to show scale, north arrow, legend, source, and retrieval date where the source permits, so that it can be read as evidence.
67. As an architect, I want generated zoning-envelope, setback, approval-flow, solar, and code diagrams when source inputs support them, so that complex findings are easier to use.
68. As an architect, I want generated graphics labeled preliminary and tied to source data, so that diagrams do not imply surveyed or approved geometry.
69. As an architect, I want a one-page opening dashboard showing identity, jurisdictions, top constraints, preliminary envelope, fatal risks, approvals, unresolved inputs, and next actions, so that I can orient myself before reading the full book.
70. As an architect, I want a searchable self-contained HTML report, so that long technical research remains usable.
71. As an architect, I want a fixed PDF export of the same dated report, so that the project retains an archival record.
72. As an architect, I want no page cap, so that complex sites are not made artificially incomplete.
73. As an architect, I want PPA branding by default, so that the report is ready for the firm.
74. As a future adopter, I want presentation controlled by a replaceable brand module, so that another firm can use the same research core.
75. As an architect, I want a dated immutable snapshot, so that I know which rules and records the report used.
76. As an architect, I want a refresh operation that revalidates sources and generates a change record, so that later decisions can account for what changed.
77. As a reviewer, I want the research and audit lanes independent, so that the report author does not approve its own work.
78. As a reviewer, I want every completeness row resolved as applicable, not applicable, not found, or needs confirmation, so that omissions cannot remain silent.
79. As a reviewer, I want critical calculations reproducible, controlling links resolvable, and map provenance present before export, so that the final artifact meets a hard evidence standard.
80. As a Hermes user, I want a host-specific adapter, so that the portable workflow can use Hermes research, browser, file, delegation, and rendering tools correctly.
81. As a Claude CoWork user, I want a host-specific adapter, so that the same core can run with Claude's available tools without duplicating product rules.
82. As a maintainer, I want one portable core and separate host adapters, so that host integrations can change without splitting the research standard.
83. As a maintainer, I want a validated canonical JSON model, so that rendering, audit, refresh, and host integrations share one contract.
84. As a maintainer, I want public and free sources to be sufficient, so that the core does not require commercial APIs or credentials.
85. As a maintainer, I want public non-client properties in the reference corpus, so that tests do not disclose private project information.
86. As a maintainer, I want representative cases across every launch region and major trigger, so that broad intake is backed by evidence rather than a slogan.

## Implementation Decisions

- The product name is `arch-project-research`.
- The canonical project is a public GitHub repository. The skill package remains portable and may be installed into both Hermes and Claude CoWork.
- The architecture consists of a portable core, a Hermes adapter, a Claude CoWork adapter, declarative jurisdiction/source modules, a research orchestrator, an independent audit orchestrator, a canonical report schema, renderers, brand modules, map/diagram production, and refresh/diff support.
- The portable core owns product rules, schemas, finding states, completeness requirements, source metadata, calculations, audit contracts, and report assembly. Host adapters own tool invocation and host-specific packaging only.
- Intake requires a normalized address, one or more work types, existing and proposed use, a short scope narrative, and tricky components.
- Work types are: interior alteration; gut/structural renovation; addition/enlargement; new building; demolition; change of use/occupancy; exterior/façade/roof; site/landscape/pool; subdivision/lot-line action; and legalization/violation cure.
- Tricky components use an adaptive jurisdiction/scope checklist plus free text. Examples include excavation, underpinning, party walls, lot-line openings, elevators, pools, generators, geothermal systems, solar/battery systems, rooftop equipment, curb cuts, tree removal, wetland work, accessory dwelling units, and unusual materials.
- Intake does not accept project documents in the initial version. Survey, title, drawing, certificate, and prior-approval needs are reported as verification actions rather than uploaded inputs.
- The preflight is generated after initial parcel and jurisdiction lookup. It asks every unresolved question that can change a material code or approval path and does not impose an arbitrary question cap.
- Initial geography includes all five New York City boroughs, Westchester County, Nassau County, Suffolk County, and Fairfield County. New Jersey and other regions will be added later.
- Every address in the initial geography may start a run. The system dynamically resolves nested jurisdictions and controlling source sets. Final export is blocked when the jurisdiction audit cannot prove adequate coverage.
- Public and free sources are the only supported dependency class. Paid property, map, geocoding, or code services are not used.
- Primary sources govern. Secondary sources may supply context or leads only and must be labeled at the finding and source levels.
- Adopted law with a later effective date controls over a stale codified portal. Both sources and the discrepancy remain visible.
- The source hierarchy records publisher, authority class, document or dataset identity, version/effective date, section/page/record locator, URL, retrieval time, and retained evidence.
- Source locations and parsing rules may be cached. Controlling sources, property records, maps, pending laws, and conclusions are revalidated on each run.
- Evidence retention is tiered. Preserve unstable records, generated maps, decisive excerpts, and hard-to-reproduce portal results; represent stable sources through their manifest entries, citations, and excerpts.
- Inaccessible sources produce an exact acquisition request. A missing source blocks export only when it could materially change a critical finding or jurisdiction conclusion.
- The canonical report model is validated JSON. It contains run metadata, intake, jurisdiction graph, source register, evidence, findings, derivations, calculations, completeness states, maps, diagrams, risk/actions, audit results, and snapshot lineage.
- Finding states are `Verified`, `Derived`, and `Needs confirmation`. Derived findings must include cited inputs, method, formula when relevant, assumptions, and limits.
- The completeness matrix is fixed, with conditional submodules. Every row resolves to applicable, not applicable, not found, or needs confirmation.
- Completeness domain 1 covers site identity and land records: address reconciliation, parcel identity/geometry, acreage, public ownership/deed/tax data, recorded maps, certificates, and conflicts.
- Completeness domain 2 covers mapped existing conditions: aerial history, footprints, approximate height/stories, coverage, contours, streets, curb cuts, visible site features, vegetation, and adjacent context.
- Completeness domain 3 covers zoning and land use: districts/overlays, use, density/FAR, lot and bulk rules, envelope controls, parking/loading, open space/landscape, accessory/projection rules, nonconformity, variance/special-permit history, and preliminary buildable-envelope calculations.
- Completeness domain 4 covers building and existing-building code, including accessibility: adopted editions/amendments, occupancy, construction type, allowable height/area, mixed use, fire/life safety, egress, emergency access, sprinklers/alarms, work classification, change of use, structural/special inspections, accessibility, and permit pathways.
- Completeness domain 5 covers energy: adopted energy/stretch codes, scope triggers/exemptions, envelope, air sealing, mechanical, lighting, commissioning, solar/EV readiness, fuel restrictions, official incentives, and mandatory benchmarking/emissions requirements only when their legal triggers apply. Voluntary carbon modeling is excluded.
- Completeness domain 6 covers historic preservation and architectural history: designations, districts, reports, review standards, archaeology, easements, prior approvals, tax credits, chronology, architect, style, and archival history.
- Completeness domain 7 covers environmental constraints and hazards: flood/coastal/wetlands/watercourses, stormwater, slope/erosion, soils/geology/groundwater, contamination, radon, hazardous materials, protected trees/habitats, and environmental-review triggers.
- Completeness domain 8 covers utilities and infrastructure: providers, service territories, mapped systems, hydrants, well/septic rules, easements, rights-of-way, street permits, and known constraints. Utility capacity remains Needs confirmation unless directly stated by the utility.
- Completeness domain 9 covers approvals and property records: agencies, approvals, sequence, hearings, filings, statutory periods, permits, certificates, violations, complaints, stop-work orders, decisions, and enforcement issues. Observed timelines are secondary context.
- Completeness domain 10 covers site/design intelligence: solar, climate, wind, noise, air quality, mobility, morphology, adjacent massing/materials, views/privacy, landscape/ecology, neighborhood character, and explicitly derived design implications.
- Completeness domain 11 covers execution planning: ranked risks, unresolved questions, documents, survey/title/testing needs, confirmations, consultant tasks, approval dependencies, and the next ten actions.
- Completeness domain 12 is deliberately omitted from report output: fees, forms, budgets, and cost signals are out of scope.
- Completeness domain 13 covers private constraints: public evidence and explicit requests for easements, covenants, party walls, association rules, preservation easements, shared drives, utility rights, title exceptions, and surveys.
- Completeness domain 14 covers planning and change context: adopted plans, pending amendments, moratoria, nearby applications/variances, capital projects, street changes, and relevant public agendas, with pending items separated from current law.
- The guideline book presents preliminary determinations with verification gates. It never represents itself as a survey, title opinion, agency determination, consultant report, legal opinion, or stamped professional analysis.
- The report opens with a one-page decision dashboard and continues with the complete guideline book. There is no page cap.
- Finding-level citations are mandatory for rules, numbers, statuses, calculations, and material inputs. Each finding provides controlling excerpts and direct locators where available.
- Required map plates are regional locator, parcel/context, current aerial, zoning/overlays, topography, and streets/transit. Conditional plates cover historic status, flood/coastal/wetlands, environmental conditions, utilities, trees/ecology, and preliminary zoning envelope.
- Official portal screenshots are preferred when available. Generated maps supplement or replace them when necessary and must include available scale, north arrow, legend, source, and retrieval date.
- Analytical diagrams may include zoning-envelope plan/section, setback bands, approval dependencies, solar orientation, and preliminary code/egress diagrams. They are generated only when inputs support them and are labeled preliminary.
- The default presentation module uses a PPA-branded architectural field-guide design. Brand assets, typography, color, and layout tokens are isolated so another brand module can replace them without changing data or research logic.
- Successful output includes a self-contained searchable HTML report, an archival PDF, canonical JSON, source register, audit result, retained evidence bundle, and run metadata.
- Reports are immutable dated snapshots. Refresh creates a new snapshot and a source/finding change record rather than overwriting the prior report.
- Export is a hard gate. Every required matrix row must resolve; critical calculations must reproduce; controlling links must resolve at audit time; maps must have provenance; jurisdiction coverage must pass; and critical evidence gaps must be closed.
- Research and audit are separate lanes. The audit lane independently checks jurisdiction resolution, source hierarchy, currency, citations, calculations, completeness, map provenance, conflicts, and export eligibility.
- The implementation should keep the number of public system boundaries small. The agreed test architecture separates canonical core generation from artifact export rather than treating them as one seam.

## Testing Decisions

- Tests assert external behavior and contracts rather than private function structure. A useful test shows that a real intake and evidence set produces the correct canonical model, gate decision, or rendered artifact.
- **Core-generation seam:** Given an intake fixture and recorded official-source evidence, invoke the portable research core and assert the validated canonical JSON: jurisdiction graph, source authority, findings, derived explanations, calculations, completeness states, risks, map metadata, and audit inputs.
- **Export seam:** Given a canonical JSON fixture and audit result, invoke export and assert either a complete self-contained HTML/PDF package or the correct blocked outcome with actionable reasons. Export tests cover brand swapping, searchability, citation links, map provenance, snapshot metadata, and no silent omissions.
- Host-adapter contract tests run the same orchestration fixtures through Hermes and Claude CoWork adapters and assert equivalent canonical requests/results rather than host-specific internal calls.
- Jurisdiction-resolution tests cover nested city/town/village/county/state authority, boundary ambiguity, unsupported or unresolved jurisdictions, and export blocking when coverage cannot be proved.
- Source-policy tests cover primary-versus-secondary hierarchy, later enacted law versus stale codification, effective dates, inaccessible controlling evidence, link failure, source revalidation, and tiered archive selection.
- Finding-state tests ensure Verified, Derived, and Needs confirmation are the only states and that every Derived result includes explanation, cited inputs, assumptions, and limits.
- Calculation tests use published rule inputs and assert reproducible zoning/code outputs, formula disclosure, unit handling, and failure when a controlling input is unresolved.
- Completeness tests assert every matrix row terminates explicitly and that critical missing rows block export while allowed noncritical gaps appear as named Needs confirmation actions.
- Map and diagram tests assert required/conditional selection, source provenance, retrieval date, preliminary labels, and presentation in both HTML and PDF.
- Refresh tests start from two dated source snapshots and assert immutable prior output plus accurate source/finding diffs.
- Report tests assert the opening decision dashboard, fixed report hierarchy, no cost content, exact status labels, finding-level citations, source register, and prioritized execution plan.
- Visual regression tests cover the default PPA brand and at least one neutral alternate brand to prove presentation can change without changing content.
- A small live-source smoke suite checks official source locators, access, dataset identity, and parser compatibility. It does not replace deterministic recorded-evidence tests and must distinguish source outages from product regressions.
- The golden suite uses public, non-client properties only. It includes representative addresses in New York City, Westchester, Nassau, Suffolk, and Fairfield County.
- Golden cases include ordinary and edge conditions: landmarked property, historic district, mapped flood or wetland exposure, nonconforming use or bulk, renovation, gut/structural work, addition, new building, change of use, and an address with nested municipal authority.
- Golden assertions focus on durable externally verifiable facts and outcomes. They do not freeze volatile prose or entire third-party pages.
- No direct prior art exists in this new repository. Until implementation establishes reusable fixtures, the canonical schema and the two public seams are the test anchors.

## Out of Scope

- New Jersey and jurisdictions outside New York City, Westchester, Nassau, Suffolk, and Fairfield County in the initial release.
- Paid or credentialed property, code, geocoding, mapping, or research APIs.
- Uploading or interpreting user-provided surveys, title reports, drawings, certificates, inspection reports, or prior approvals in the initial release.
- Construction-cost estimates, permit fees, filing fees, utility fees, budgets, and other cost information.
- Voluntary embodied-carbon or operational-carbon modeling. Mandatory benchmarking or emissions laws remain in scope when triggered.
- Professional surveys, title opinions, environmental testing, engineering studies, legal opinions, agency determinations, permit approvals, or stamped code/zoning analyses.
- Definitive utility-capacity claims without direct utility evidence.
- Live interactive maps as required deliverables. The archival standard is static source-backed map plates in HTML and PDF.
- Automatic use of private client properties in tests or examples.
- Automatic export when the jurisdiction or critical-evidence audit fails.
- A standalone hosted web application. The first product is a portable Agent Skill package.

## Further Notes

- The consensus approach would launch with New York City alone. This specification accepts the broader initial region but makes the jurisdiction audit and export gate non-negotiable; broad intake without those gates would create a polished but unreliable product.
- “Equivalent to days of research” is a completeness and evidence claim, not a speed promise. Deep mode is the default and favors coverage, citation checks, and audit over runtime.
- The report is a project guideline book and research source of truth as of its retrieval date. Its explicit limits and acquisition requests are part of that truth, not defects to hide.
- The repository uses GitHub Issues and the canonical `ready-for-agent` label for this implementation spec.
