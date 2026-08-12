from __future__ import annotations

from arch_project_research.preflight import IntakeInput, generate_preflight


def test_preflight_questions_are_adaptive_and_explain_decision_path() -> None:
    intake = IntakeInput.model_validate(
        {
            "address": "12 Public Example Road, Bedford, NY",
            "work_types": ["addition_enlargement", "site_landscape_pool"],
            "existing_use": "single-family residence",
            "proposed_use": "single-family residence",
            "scope_narrative": "Kitchen wing addition and new pool.",
            "tricky_components": ["pool_spa", "tree_removal"],
        }
    )

    questions = generate_preflight(intake)
    ids = {question.id for question in questions}

    assert {"addition-area", "addition-height", "pool-type", "tree-count"} <= ids
    assert "change-of-use-occupant-load" not in ids
    assert all(question.affects_domains for question in questions)
    assert all(question.why for question in questions)
    assert len(ids) == len(questions)
