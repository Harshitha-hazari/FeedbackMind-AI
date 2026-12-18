
from modules.analysis import analyze_feedback
from modules.explainability import explain_feedback


def test_explanation_contains_overall_sentiment():

    result = analyze_feedback(
        "The product quality is excellent."
    )

    explanation = explain_feedback(result)

    assert explanation["overall_sentiment"] == "POSITIVE"


def test_explanation_contains_aspect_evidence():

    result = analyze_feedback(
        "The product quality is excellent, but delivery was late."
    )

    explanation = explain_feedback(result)

    aspects = explanation["aspect_explanations"]

    assert len(aspects) > 0

    assert any(
        item["aspect"] == "Product Quality"
        and item["positive_evidence"]
        for item in aspects
    )


def test_explanation_contains_negative_evidence():

    result = analyze_feedback(
        "The delivery was late."
    )

    explanation = explain_feedback(result)

    assert any(
        item["negative_evidence"]
        for item in explanation["aspect_explanations"]
    )


def test_explanation_contains_emotions_and_intents():

    result = analyze_feedback(
        "I am frustrated because my refund has not arrived."
    )

    explanation = explain_feedback(result)

    assert explanation["emotions"]
    assert explanation["intents"]


def test_explanation_contains_urgency():

    result = analyze_feedback(
        "The payment was deducted twice. Please resolve this immediately."
    )

    explanation = explain_feedback(result)

    assert "priority" in explanation["urgency"]
    assert "score" in explanation["urgency"]


def test_empty_result_raises_error():

    try:
        explain_feedback({})
        assert False, "Expected ValueError"
    except ValueError:
        pass
