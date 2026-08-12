from __future__ import annotations

import json
from pathlib import Path

from arch_project_research.cli import main


def test_cli_generates_schema_and_preflight(tmp_path: Path) -> None:
    schema_path = tmp_path / "report.schema.json"
    assert main(["schema", "--output", str(schema_path)]) == 0
    schema = json.loads(schema_path.read_text())
    assert schema["title"] == "CanonicalReport"

    intake_path = tmp_path / "intake.json"
    intake_path.write_text(
        json.dumps(
            {
                "address": "350 Fifth Avenue, New York, NY",
                "work_types": ["interior_alteration"],
                "existing_use": "office",
                "proposed_use": "office",
                "scope_narrative": "Interior alteration.",
                "tricky_components": [],
            }
        )
    )
    preflight_path = tmp_path / "preflight.json"
    assert main(["preflight", str(intake_path), "--output", str(preflight_path)]) == 0
    questions = json.loads(preflight_path.read_text())
    assert {item["id"] for item in questions} >= {
        "existing-building-size",
        "interior-scope-percentage",
    }
