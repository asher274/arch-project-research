from __future__ import annotations

import shutil
from pathlib import Path

HOSTS = ("portable", "hermes", "claude")


def build_skill_bundles(repo_root: Path, output_root: Path) -> dict[str, Path]:
    """Build drop-in source bundles from one portable source of truth."""
    core = repo_root / "skill" / "core"
    adapters = repo_root / "skill" / "adapters"
    package_source = repo_root / "src" / "arch_project_research"
    if not (core / "SKILL.md").exists() or not package_source.exists():
        raise ValueError("repo root does not contain the skill core and Python runtime")

    results: dict[str, Path] = {}
    for host in HOSTS:
        destination = output_root / host / "arch-project-research"
        if destination.exists():
            shutil.rmtree(destination)
        shutil.copytree(core, destination)

        if host != "portable":
            adapter = (adapters / f"{host}.md").read_text(encoding="utf-8")
            skill_path = destination / "SKILL.md"
            skill_path.write_text(
                skill_path.read_text(encoding="utf-8").rstrip() + "\n\n" + adapter.strip() + "\n",
                encoding="utf-8",
            )

        runtime = destination / "scripts" / "runtime"
        runtime.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repo_root / "pyproject.toml", runtime / "pyproject.toml")
        shutil.copy2(repo_root / "README.md", runtime / "README.md")
        if (repo_root / "uv.lock").exists():
            shutil.copy2(repo_root / "uv.lock", runtime / "uv.lock")
        shutil.copytree(package_source, runtime / "src" / "arch_project_research")

        launcher = destination / "scripts" / "apr"
        launcher.write_text(
            "#!/usr/bin/env bash\n"
            "set -euo pipefail\n"
            "if ! command -v uv >/dev/null 2>&1; then\n"
            '  echo "arch-project-research requires uv: https://docs.astral.sh/uv/" >&2\n'
            "  exit 127\n"
            "fi\n"
            'HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"\n'
            'exec uv run --project "$HERE/runtime" arch-project-research "$@"\n',
            encoding="utf-8",
        )
        launcher.chmod(0o755)
        results[host] = destination
    return results
