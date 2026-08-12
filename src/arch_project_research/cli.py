from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .audit import audit_report
from .baseline import BaselineCollector
from .bundle import build_skill_bundles
from .core import assemble_report
from .discovery import CensusGeocoder, resolve_supported_region
from .export import ExportBlocked, export_report
from .models import CanonicalReport
from .preflight import IntakeInput, generate_preflight
from .refresh import diff_reports
from .source_registry import SourceRegistry


def _write_json(payload: Any, output: Path | None) -> None:
    text = json.dumps(payload, indent=2, default=str)
    if output is None:
        print(text)
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + "\n", encoding="utf-8")


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="arch-project-research",
        description="Validate, audit, refresh, and render source-grounded project research.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    schema = subparsers.add_parser("schema", help="Write the canonical report JSON Schema.")
    schema.add_argument("--output", type=Path)

    preflight = subparsers.add_parser(
        "preflight", help="Generate the adaptive intake questionnaire."
    )
    preflight.add_argument("intake", type=Path)
    preflight.add_argument("--output", type=Path)

    discover = subparsers.add_parser("discover", help="Resolve an address and its launch region.")
    discover.add_argument("address")
    discover.add_argument("--output", type=Path)

    baseline = subparsers.add_parser(
        "baseline", help="Collect current geocoder, parcel, elevation, flood, and local records."
    )
    baseline.add_argument("address")
    baseline.add_argument("--output", type=Path)

    assemble = subparsers.add_parser(
        "assemble", help="Validate a research packet as canonical JSON."
    )
    assemble.add_argument("packet", type=Path)
    assemble.add_argument("--output", type=Path, required=True)
    assemble.add_argument("--previous-snapshot-id")

    audit = subparsers.add_parser("audit", help="Run the independent deterministic export audit.")
    audit.add_argument("report", type=Path)
    audit.add_argument("--output", type=Path)

    export = subparsers.add_parser(
        "export", help="Apply the hard gate and write HTML/PDF artifacts."
    )
    export.add_argument("report", type=Path)
    export.add_argument("--output-dir", type=Path, required=True)
    export.add_argument("--brand", choices=["ppa", "neutral"], default="ppa")

    refresh = subparsers.add_parser("refresh-diff", help="Compare immutable report snapshots.")
    refresh.add_argument("previous", type=Path)
    refresh.add_argument("current", type=Path)
    refresh.add_argument("--output", type=Path)

    smoke = subparsers.add_parser("source-smoke", help="Probe current public source entry points.")
    smoke.add_argument("region", choices=["nyc", "westchester", "nassau", "suffolk", "fairfield"])
    smoke.add_argument("--source", action="append", dest="sources")
    smoke.add_argument("--output", type=Path)

    bundle = subparsers.add_parser(
        "bundle", help="Build portable, Hermes, and Claude skill bundles."
    )
    bundle.add_argument("--repo-root", type=Path, default=Path.cwd())
    bundle.add_argument("--output-root", type=Path, required=True)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "schema":
        _write_json(CanonicalReport.model_json_schema(), args.output)
        return 0

    if args.command == "preflight":
        intake = IntakeInput.model_validate(_load_json(args.intake))
        _write_json(
            [item.model_dump(mode="json") for item in generate_preflight(intake)], args.output
        )
        return 0

    if args.command == "discover":
        geocode = CensusGeocoder().geocode(args.address)
        region = resolve_supported_region(geocode)
        registry = SourceRegistry.load_default()
        _write_json(
            {
                "input_address": geocode.input_address,
                "normalized_address": geocode.normalized,
                "latitude": geocode.latitude,
                "longitude": geocode.longitude,
                "county_geoid": geocode.county_geoid,
                "region_id": region.region_id,
                "supported": region.supported,
                "municipality_requires_audit": region.municipality_requires_audit,
                "jurisdictions": [item.model_dump(mode="json") for item in region.jurisdictions],
                "source_registry_ids": [item.id for item in registry.sources_for(region.region_id)]
                if region.supported
                else [],
            },
            args.output,
        )
        return 0 if region.supported else 2

    if args.command == "baseline":
        collector = BaselineCollector()
        try:
            baseline_result = collector.collect(args.address)
        finally:
            collector.close()
        _write_json(baseline_result.model_dump(mode="json"), args.output)
        return 0

    if args.command == "assemble":
        report = assemble_report(
            _load_json(args.packet),
            generated_at=datetime.now(UTC),
            previous_snapshot_id=args.previous_snapshot_id,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
        return 0

    if args.command == "audit":
        report = CanonicalReport.model_validate(_load_json(args.report))
        audit_result = audit_report(report)
        _write_json(audit_result.model_dump(mode="json"), args.output)
        return 0 if audit_result.passed else 2

    if args.command == "export":
        report = CanonicalReport.model_validate(_load_json(args.report))
        audit_result = audit_report(report)
        try:
            artifacts = export_report(report, audit_result, args.output_dir, brand=args.brand)
        except ExportBlocked as exc:
            print(str(exc), file=sys.stderr)
            return 2
        _write_json(
            {
                "html": str(artifacts.html_path),
                "pdf": str(artifacts.pdf_path),
                "json": str(artifacts.json_path),
                "manifest": str(artifacts.manifest_path),
            },
            None,
        )
        return 0

    if args.command == "refresh-diff":
        previous = CanonicalReport.model_validate(_load_json(args.previous))
        current = CanonicalReport.model_validate(_load_json(args.current))
        refresh_result = diff_reports(previous, current)
        _write_json(refresh_result.model_dump(mode="json"), args.output)
        return 0

    if args.command == "source-smoke":
        registry = SourceRegistry.load_default()
        smoke_results = registry.smoke(args.region, source_ids=args.sources)
        _write_json([item.model_dump(mode="json") for item in smoke_results], args.output)
        return 0 if all(item.reachable for item in smoke_results) else 2

    if args.command == "bundle":
        bundles = build_skill_bundles(args.repo_root.resolve(), args.output_root.resolve())
        _write_json({host: str(path) for host, path in bundles.items()}, None)
        return 0

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
