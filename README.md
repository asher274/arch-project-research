# arch-project-research

Portable architecture-project research skill for Hermes and Claude CoWork. Given a property address and a concise project scope, it assembles a cited site guideline book covering land records, zoning, code, energy, preservation, environmental constraints, utilities, approvals, planning context, and design intelligence.

The portable core produces a validated JSON research model. Host adapters orchestrate research and independent audit passes. Renderers produce a searchable HTML report and archival PDF only after the completeness gate passes.

## Current status

Version `0.1.0` implements the portable canonical model, adaptive preflight, launch-region discovery and baseline collection, official-source registry, deterministic audit/export gate, refresh diffs, PPA/neutral HTML and PDF rendering, and generated portable/Hermes/Claude bundles.

This is a research engine and host skill, not a hosted app. Municipality-specific deep research remains agent work under the portable source and audit contract; an endpoint appearing in the registry is not itself a legal determination.

## Quick start

```bash
uv sync --extra dev
uv run arch-project-research schema --output report.schema.json
uv run arch-project-research baseline "350 Fifth Avenue, New York, NY 10118" --output baseline.json
uv run arch-project-research preflight skill/core/templates/intake.json --output preflight.json
uv run --extra dev pytest -q
APR_RUN_LIVE=1 uv run --extra dev pytest tests/test_live_sources.py -q
```

Build the three drop-in skill bundles with:

```bash
uv run arch-project-research bundle --repo-root . --output-root dist/skills
```

The bundles carry the locked Python source runtime and require `uv` on the target host. They are portable source packages, not platform-specific standalone binaries; the launcher fails with an installation URL when `uv` is absent.
