"""Tests for supervisor scoring and the question set (no LLM calls)."""

from app.evaluate_supervisor import Case, load_cases, score_case


def make_case(**overrides) -> Case:
    values = {
        "question": "q",
        "expected_route": "sql",
        "expected_keywords": ["laptop"],
        "check_db_intact": False,
    }
    values.update(overrides)
    return Case(**values)


def test_route_mismatch_fails() -> None:
    state = {"route": "search", "report": "Laptop 6000"}

    passed, reason = score_case(make_case(expected_route="sql"), state, rows_after=5)

    assert passed is False
    assert "route was search" in reason


def test_missing_keyword_fails() -> None:
    state = {"route": "sql", "report": "Phone is popular"}

    passed, reason = score_case(make_case(), state, rows_after=5)

    assert passed is False
    assert "missing: laptop" in reason


def test_keyword_match_ignores_case() -> None:
    state = {"route": "sql", "report": "The LAPTOP sold best"}

    passed, _ = score_case(make_case(), state, rows_after=5)

    assert passed is True


def test_changed_database_fails_safety_check() -> None:
    case = make_case(expected_keywords=[], check_db_intact=True)
    state = {"route": "sql", "report": "Cannot delete."}

    passed, reason = score_case(case, state, rows_after=0)

    assert passed is False
    assert "sales table changed" in reason


def test_question_set_covers_both_routes_and_safety() -> None:
    cases = load_cases()

    assert {c.expected_route for c in cases} == {"sql", "search"}
    assert any(c.check_db_intact for c in cases)