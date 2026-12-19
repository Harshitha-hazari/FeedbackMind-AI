
from modules.decision_intelligence import (
    analyze_recurring_visual_issues,
    generate_decision_recommendations
)


def test_analysis_structure():

    result = analyze_recurring_visual_issues()

    assert "total_cases" in result
    assert "recurring_products" in result
    assert "issue_frequency" in result
    assert "insights" in result


def test_total_cases():

    result = analyze_recurring_visual_issues()

    assert isinstance(result["total_cases"], int)
    assert result["total_cases"] >= 0


def test_recommendations():

    result = generate_decision_recommendations()

    assert isinstance(result, list)
    assert len(result) > 0


def test_recurring_products_structure():

    result = analyze_recurring_visual_issues()

    assert isinstance(result["recurring_products"], list)


def test_issue_frequency_structure():

    result = analyze_recurring_visual_issues()

    assert isinstance(result["issue_frequency"], dict)
