# Report Contract

The portable runtime owns the canonical JSON schema. Generate it with:

```bash
scripts/apr schema --output report.schema.json
```

## Research packet

Before assembly, the host produces one JSON object with:

- `project` — normalized address, coordinates, work types, existing/proposed use, scope, tricky components
- `jurisdictions` and `jurisdiction_audit`
- `sources` — source register entries
- `findings` — finding-level conclusions and citations
- `completeness` — exactly one row per included matrix domain
- `maps` and optional `diagrams`
- `risks`
- `actions` — ten or more ranked verification actions

Run `scripts/apr assemble` rather than hand-authoring snapshot metadata.

Every controlling source must include the exact excerpt, table row, record payload, or other decisive official evidence used by the finding. Every unreachable source must include a specific acquisition request naming the document, record, agency, and retrieval action needed; a vague “confirm later” note is invalid.

## Maps

Each map records a unique ID, required kind, title, source IDs, retrieval time, required/conditional status, provenance, and an embedded data URI. A retained artifact may supplement but never replace the embedded image for a required plate because the HTML must remain self-contained. Official portal screenshots take priority. Generated graphics must be labeled preliminary.

Required kinds:

- `regional_locator`
- `parcel_context`
- `current_aerial`
- `zoning_overlays`
- `topography`
- `streets_transit`

## Audit roles

The research lane produces the packet. A separate audit lane reads the frozen packet and evidence and returns objections. The deterministic audit is the final mechanical gate, not a substitute for the independent evidence review.

## Outputs

Successful export writes:

- `report.html` — self-contained and searchable
- `report.pdf` — archival rendering of the same model
- `report.json` — canonical report model
- `source-manifest.json` — source and artifact register

Blocked export writes none of these files.
