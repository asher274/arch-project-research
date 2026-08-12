from __future__ import annotations

import html
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .audit import AuditResult, audit_report
from .models import CanonicalReport

THEMES: dict[str, dict[str, str]] = {
    "ppa": {
        "ink": "#17202a",
        "paper": "#f7f5f0",
        "accent": "#8c2733",
        "muted": "#667085",
        "font": "Georgia, 'Times New Roman', serif",
        "sans": "Arial, Helvetica, sans-serif",
        "label": "PETER PENNOYER ARCHITECTS",
    },
    "neutral": {
        "ink": "#151515",
        "paper": "#ffffff",
        "accent": "#2457a7",
        "muted": "#666666",
        "font": "Georgia, 'Times New Roman', serif",
        "sans": "Arial, Helvetica, sans-serif",
        "label": "ARCHITECTURE PROJECT RESEARCH",
    },
}


class ExportBlocked(RuntimeError):
    pass


@dataclass(frozen=True)
class ExportResult:
    html_path: Path
    pdf_path: Path
    json_path: Path
    manifest_path: Path


def _escape(value: Any) -> str:
    return html.escape(str(value), quote=True)


def render_html(report: CanonicalReport, audit: AuditResult, brand: str = "ppa") -> str:
    if brand not in THEMES:
        raise ValueError(f"unknown brand: {brand}")
    theme = THEMES[brand]

    def citation_links(source_ids: list[str]) -> str:
        return (
            ", ".join(
                f"<a href='#source-{_escape(source_id)}'>{_escape(source_id)}</a>"
                for source_id in source_ids
            )
            or "Acquisition required"
        )

    findings = "".join(
        f"<article class='finding' id='{_escape(finding.id)}'>"
        f"<div class='status'>{_escape(finding.state.value)}</div>"
        f"<h3>{_escape(finding.title)}</h3><p>{_escape(finding.summary)}</p>"
        f"<p class='citation'>Sources: {citation_links(finding.citations)}</p>"
        + (
            f"<details><summary>Derivation</summary><p>{_escape(finding.derivation.method)}</p>"
            f"<p>Formula: {_escape(finding.derivation.formula or 'Not applicable')}</p>"
            f"<p>Limits: {_escape('; '.join(finding.derivation.limits))}</p></details>"
            if finding.derivation
            else ""
        )
        + "</article>"
        for finding in report.findings
    )
    matrix = "".join(
        f"<tr><td>{_escape(row.domain.replace('_', ' ').title())}</td>"
        f"<td>{_escape(row.status.value.replace('_', ' ').title())}</td>"
        f"<td>{_escape(row.rationale)}</td></tr>"
        for row in report.completeness
    )
    sources = "".join(
        f"<article class='source-record' id='source-{_escape(source.id)}'>"
        f"<div class='status'>{_escape(source.id)} · {_escape(source.authority.value)} · "
        f"{'reachable' if source.reachable else 'acquisition required'}</div>"
        f"<h3>{_escape(source.title)}</h3>"
        f"<p class='source-meta'>{_escape(source.publisher)} · Retrieved "
        f"{_escape(source.retrieved_at.strftime('%Y-%m-%d %H:%M %Z'))}"
        + (f" · Version {_escape(source.version)}" if source.version else "")
        + (f" · Effective {_escape(source.effective_date)}" if source.effective_date else "")
        + "</p>"
        f"<p><a href='{_escape(source.url)}'>{_escape(source.locator)}</a></p>"
        f"<h4>{'Exact controlling excerpt' if source.excerpt else 'Acquisition request'}</h4>"
        f"<blockquote>{_escape(source.excerpt or source.acquisition_request or 'Manifest reference only')}</blockquote>"
        + (
            f"<p class='muted'>Archived evidence: {_escape(source.archived_artifact)}</p>"
            if source.archived_artifact
            else ""
        )
        + "</article>"
        for source in report.sources
    )
    maps = "".join(
        f"<figure><img alt='{_escape(item.title)}' src='{_escape(item.embedded_data_uri or '')}'>"
        f"<figcaption>{_escape(item.title)} — {_escape(item.provenance)}</figcaption></figure>"
        for item in report.maps
        if item.embedded_data_uri
    )
    diagrams = "".join(
        f"<figure><img alt='{_escape(item.title)}' src='{_escape(item.embedded_data_uri)}'>"
        f"<figcaption>{_escape(item.title)} — {_escape(item.provenance)} "
        f"(Preliminary)</figcaption></figure>"
        for item in report.diagrams
    )
    risks = "".join(
        f"<li><strong>{_escape(risk.severity.upper())}</strong> — {_escape(risk.title)}</li>"
        for risk in sorted(report.risks, key=lambda item: item.rank)
    )
    actions = "".join(
        f"<li>{_escape(action.action)} <span class='muted'>({_escape(action.owner_type)})</span></li>"
        for action in sorted(report.actions, key=lambda item: item.rank)
    )
    css = f"""
    :root{{--ink:{theme["ink"]};--paper:{theme["paper"]};--accent:{theme["accent"]};--muted:{theme["muted"]};}}
    *{{box-sizing:border-box}} body{{margin:0;background:var(--paper);color:var(--ink);font-family:{theme["sans"]};line-height:1.45}}
    main{{max-width:1120px;margin:auto;padding:44px}} header{{border-top:7px solid var(--accent);padding-top:18px;margin-bottom:34px}}
    .brand{{font:700 12px/1.3 {theme["sans"]};letter-spacing:.18em;color:var(--accent)}} h1,h2,h3{{font-family:{theme["font"]};font-weight:500}}
    h1{{font-size:38px;margin:.3em 0}} h2{{border-bottom:1px solid #bbb;padding-bottom:8px;margin-top:40px}} .dashboard-section{{min-height:245mm;page-break-after:always}} .dashboard{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
    .card,.finding{{background:#fff;border:1px solid #d8d5ce;padding:16px;break-inside:avoid}} .status{{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}}
    .source-record{{background:#fff;border:1px solid #d8d5ce;padding:18px;margin:0 0 14px;break-inside:avoid}} .source-record h3{{margin:.35em 0}} .source-meta{{font-size:12px;color:var(--muted)}} blockquote{{border-left:3px solid var(--accent);margin:12px 0 0;padding:10px 14px;background:#faf9f6;white-space:pre-wrap}}
    table{{width:100%;border-collapse:collapse;font-size:12px}} th,td{{border-bottom:1px solid #d8d5ce;padding:8px;text-align:left;vertical-align:top}} a{{color:var(--accent)}}
    .maps{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}} figure{{margin:0;break-inside:avoid}} img{{max-width:100%;border:1px solid #ccc}} figcaption,.citation,.muted{{font-size:11px;color:var(--muted)}}
    @media screen and (max-width:760px){{main{{padding:20px}}.dashboard,.maps{{grid-template-columns:1fr}}}} @media print{{main{{max-width:none;padding:18mm}}a{{color:inherit;text-decoration:none}}}}
    """
    return f"""<!doctype html><html lang='en' data-brand=\"{brand}\"><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{_escape(report.project.address.normalized)} — Project Guideline Book</title><style>{css}</style></head><body><main><section class='dashboard-section'><header><div class='brand'>{_escape(theme["label"])}</div><h1>Architecture Project<br>Guideline Book</h1><p>{_escape(report.project.address.normalized)}</p><p class='muted'>Snapshot {_escape(report.snapshot.id)} · {_escape(report.snapshot.generated_at.isoformat())} · Preliminary research, not a survey or stamped determination.</p></header><h2>Decision Dashboard</h2><div class='dashboard'><div class='card'><strong>Address</strong><br>{_escape(report.project.address.normalized)}</div><div class='card'><strong>Jurisdiction audit</strong><br>{"Passed" if report.jurisdiction_audit.passed else "Blocked"}</div><div class='card'><strong>Export audit</strong><br>{"Passed" if audit.passed else "Blocked"}</div><div class='card'><strong>Work types</strong><br>{_escape(", ".join(report.project.work_types))}</div><div class='card'><strong>Findings</strong><br>{len(report.findings)}</div><div class='card'><strong>Sources</strong><br>{len(report.sources)}</div></div><h3>Top risks</h3><ol>{risks}</ol></section><section><h2>Completeness Matrix</h2><table><thead><tr><th>Domain</th><th>Status</th><th>Rationale</th></tr></thead><tbody>{matrix}</tbody></table></section><section><h2>Findings</h2>{findings}</section><section><h2>Maps and Analytical Plates</h2><div class='maps'>{maps}{diagrams}</div></section><section><h2>Prioritized Verification Plan</h2><ol>{actions}</ol></section><section><h2>Source Register and Controlling Excerpts</h2>{sources}</section></main><script>document.documentElement.classList.add('js');</script></body></html>"""


def export_report(
    report: CanonicalReport, audit: AuditResult, output_dir: Path, brand: str = "ppa"
) -> ExportResult:
    fresh_audit = audit_report(report)
    if audit.model_dump(mode="json") != fresh_audit.model_dump(mode="json"):
        audit = fresh_audit
    if not audit.passed:
        failed_checks = [
            f"{check.name}: {', '.join(check.blockers) or 'failed'}"
            for check in audit.checks
            if not check.passed
        ]
        reason = "; ".join(failed_checks) or "audit failed"
        raise ExportBlocked(f"export blocked: {reason}")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"export directory is not empty: {output_dir}")

    html_text = render_html(report, audit, brand=brand)
    canonical_json = report.model_dump_json(indent=2)
    manifest = {
        "snapshot_id": report.snapshot.id,
        "schema_version": report.schema_version,
        "brand": brand,
        "audit_passed": audit.passed,
        "sources": [source.model_dump(mode="json") for source in report.sources],
        "artifacts": ["report.html", "report.pdf", "report.json", "source-manifest.json"],
    }

    from weasyprint import HTML

    pdf_bytes = HTML(string=html_text).write_pdf()
    output_dir.mkdir(parents=True, exist_ok=True)
    html_path = output_dir / "report.html"
    pdf_path = output_dir / "report.pdf"
    json_path = output_dir / "report.json"
    manifest_path = output_dir / "source-manifest.json"
    html_path.write_text(html_text, encoding="utf-8")
    pdf_path.write_bytes(pdf_bytes)
    json_path.write_text(canonical_json, encoding="utf-8")
    manifest_path.write_text(json.dumps(manifest, indent=2, default=str), encoding="utf-8")
    return ExportResult(html_path, pdf_path, json_path, manifest_path)
