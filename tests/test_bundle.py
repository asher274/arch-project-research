from __future__ import annotations

from pathlib import Path

from arch_project_research.bundle import build_skill_bundles


def test_portable_and_host_skill_bundles_are_drop_in_packages(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]

    results = build_skill_bundles(repo_root, tmp_path)

    assert set(results) == {"portable", "hermes", "claude"}
    for host, bundle in results.items():
        skill = (bundle / "SKILL.md").read_text()
        assert skill.startswith("---\nname: arch-project-research\n")
        assert "Completion gate" in skill
        assert (bundle / "references" / "research-matrix.md").exists()
        assert (bundle / "references" / "source-policy.md").exists()
        assert (bundle / "scripts" / "apr").exists()
        launcher = (bundle / "scripts" / "apr").read_text()
        assert "command -v uv" in launcher
        assert "requires uv" in launcher
        assert (bundle / "scripts" / "runtime" / "pyproject.toml").exists()
        assert (bundle / "scripts" / "runtime" / "src" / "arch_project_research").is_dir()
        assert host in bundle.parts

    assert "delegate_task" not in (results["portable"] / "SKILL.md").read_text()
    assert "delegate_task" in (results["hermes"] / "SKILL.md").read_text()
    assert "Claude CoWork" in (results["claude"] / "SKILL.md").read_text()
